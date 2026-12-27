#!/usr/bin/env python3
"""Step A1: MadGraph execution harness for the iterative native baseline.

run_artifact(task_id, artifact_text, out_dir) runs one artifact through MadGraph5_aMC@NLO in a fresh temporary
directory (on <DATA_VOLUME>/htb_iterative_mg) with a 45 min wall-clock timeout and returns a result dict.
  - mg_basic_001/002/003, mg_workflow_005: the artifact is written unchanged to a file and run as
    `mg5_aMC <file>` (non-interactive: stdin is /dev/null; no line is added, removed or reordered).
  - mg_runcard_004: a fixed DY process directory (import model sm / define p = g u c d s u~ c~ d~ s~ /
    generate p p > e+ e- / output DY_rc) is generated once. Per attempt it is copied, its default run card is
    taken, every `value = name` line of the artifact replaces the card line for `name` (matched on the name,
    case-insensitively) or, if the card has none, is appended unchanged; then `launch DY_rc -f` is run with
    shower, detector and MadSpin off (their cards are removed from the copy, so the launch switches default off).
Success = exit code 0, no log line matching ERROR_PATTERNS, and, if the executed input contains `launch`, an
events file (Events/*/unweighted_events.lhe[.gz]) exists. For mg_runcard_004 the harness always launches, so
the events file is always required (see RULES.md).
After each execution the combined log, the list of produced files with sizes and result.json are kept in
out_dir; the MadGraph output directory is deleted. Resumable: if out_dir/result.json exists it is returned.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import signal
import subprocess
import tempfile
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

MG_ROOT = Path("/opt/MG5_aMC")
MG = MG_ROOT / "bin/mg5_aMC"
RUN_ROOT = Path("<DATA_VOLUME>/htb_iterative_mg")
DY_TEMPLATE = RUN_ROOT / "DY_rc_template"
MG_STATE = RUN_ROOT / "mg_state"
TIMEOUT_S = 45 * 60
MIN_FREE_BYTES = 10 * 10**9
FEEDBACK_LINES, FEEDBACK_CHARS = 60, 4000

# The brief's list: Error, InvalidCmd, Command ".*" interrupted, No amplitudes generated, failed.
# Applied line by line to the ANSI-stripped combined stdout+stderr.
ERROR_PATTERNS = [
    ("Error", re.compile(r"Error")),
    ("InvalidCmd", re.compile(r"InvalidCmd")),
    ("Command interrupted", re.compile(r'Command ".*" interrupted')),
    ("No amplitudes generated", re.compile(r"No amplitudes generated")),
    ("failed", re.compile(r"failed")),
]
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
EVENTS_GLOBS = ("**/Events/*/unweighted_events.lhe.gz", "**/Events/*/unweighted_events.lhe")
DY_TEMPLATE_SCRIPT = ("import model sm\ndefine p = g u c d s u~ c~ d~ s~\ngenerate p p > e+ e-\noutput DY_rc\n")
_MG_SLOTS = threading.BoundedSemaphore(2)  # at most two MadGraph runs at once


def utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def strip_ansi(text: str) -> str:
    return ANSI.sub("", text)


def mg_env() -> dict:
    env = dict(os.environ)
    env.pop("DISPLAY", None)  # MG must not open a browser or viewer
    env.pop("WAYLAND_DISPLAY", None)
    env["PATH"] = "/opt/Mad_env/bin:" + env.get("PATH", "/usr/bin:/bin")
    # MG reads $XDG_STATE_HOME/mg5_configuration.txt (when ~/.mg5 is absent) before its own input file. Ours sets
    # only automatic_html_opening = False, so MG does not start a web browser after a run (A1 fix, DECISIONS D2).
    env["XDG_STATE_HOME"] = str(MG_STATE)
    return env


def _run_mg(script: Path, cwd: Path, log: Path, timeout: int) -> tuple[int | None, bool, float]:
    t0 = time.monotonic()
    with open(log, "wb") as fh:
        p = subprocess.Popen([str(MG), str(script)], cwd=cwd, stdin=subprocess.DEVNULL, stdout=fh,
                             stderr=subprocess.STDOUT, env=mg_env(), start_new_session=True)
        try:
            rc = p.wait(timeout=timeout)
            timed_out = False
        except subprocess.TimeoutExpired:
            timed_out = True
            for sig in (signal.SIGTERM, signal.SIGKILL):
                try:
                    os.killpg(p.pid, sig)
                except ProcessLookupError:
                    break
                try:
                    p.wait(timeout=30)
                    break
                except subprocess.TimeoutExpired:
                    continue
            rc = None
    return rc, timed_out, round(time.monotonic() - t0, 1)


def wait_for_disk() -> None:
    while shutil.disk_usage(RUN_ROOT).free < MIN_FREE_BYTES:
        cleanup_stale()
        if shutil.disk_usage(RUN_ROOT).free >= MIN_FREE_BYTES:
            break
        print(f"[harness] {utc()} less than 10 GB free on {RUN_ROOT}: pausing new MG runs", flush=True)
        time.sleep(300)


def cleanup_stale() -> None:
    """Delete MG output directories whose execution is already logged (marker .logged)."""
    for d in RUN_ROOT.glob("run_*"):
        if (d / ".logged").exists():
            shutil.rmtree(d, ignore_errors=True)


def prepare_dy_template() -> Path:
    done = DY_TEMPLATE / ".complete"
    if done.exists():
        return DY_TEMPLATE / "DY_rc"
    shutil.rmtree(DY_TEMPLATE, ignore_errors=True)
    DY_TEMPLATE.mkdir(parents=True)
    s = DY_TEMPLATE / "make_DY_rc.mg5"
    s.write_text(DY_TEMPLATE_SCRIPT)
    rc, to, rt = _run_mg(s, DY_TEMPLATE, DY_TEMPLATE / "make_DY_rc.log", TIMEOUT_S)
    card = DY_TEMPLATE / "DY_rc/Cards/run_card.dat"
    if rc != 0 or to or not card.exists():
        raise RuntimeError(f"DY_rc template generation failed (rc={rc}, timeout={to}); see {DY_TEMPLATE}")
    shutil.copy2(card, DY_TEMPLATE / "default_run_card.dat")
    done.write_text(json.dumps({"created_utc": utc(), "runtime_s": rt}) + "\n")
    return DY_TEMPLATE / "DY_rc"


RC_LINE = re.compile(r"^\s*(?P<value>[^=!#]*?)\s*=\s*(?P<name>[^=!#\s]+)\s*(?:[!#].*)?$")


def card_name(line: str) -> str | None:
    if line.lstrip().startswith("#"):
        return None
    m = RC_LINE.match(line.rstrip("\n"))
    return m.group("name").lower() if m else None


def merge_run_card(default_card: str, artifact: str) -> tuple[str, list[dict]]:
    """Apply the model's `value = name` lines to the default card (replace by name, else append unchanged)."""
    lines = default_card.splitlines()
    actions = []
    for raw in artifact.splitlines():
        m = RC_LINE.match(raw)
        if not m or not m.group("value").strip():
            if raw.strip():
                actions.append({"line": raw, "action": "ignored_not_value_eq_name"})
            continue
        name = m.group("name").lower()
        idx = [i for i, ln in enumerate(lines) if card_name(ln) == name]
        if idx:
            lines[idx[0]] = raw
            actions.append({"line": raw, "action": "replaced", "card_line_index": idx[0]})
        else:
            lines.append(raw)
            actions.append({"line": raw, "action": "appended"})
    return "\n".join(lines) + "\n", actions


def has_launch(text: str) -> bool:
    return any(ln.strip().split()[:1] == ["launch"] for ln in text.splitlines() if ln.strip())


def classify(log_lines: list[str], hits: list[dict], rc, timed_out: bool, need_events: bool, events: bool) -> str:
    if timed_out:
        return "timeout"
    text = "\n".join(log_lines)
    if "No amplitudes generated" in text:
        return "no_amplitudes"
    if re.search(r"is not a valid model|InvalidCmd : No model|ModuleNotFoundError|Model .* not found|"
                 r"not a valid UFO model|No such file or directory: .*models|Path .* is not a valid pathname", text):
        return "invalid_model"
    if re.search(r"No particle|No multiparticle|not a valid particle|Wrong format for process|"
                 r"particle .* not found|invalid process|is not a particle|Particle .* not defined|"
                 r"No valid process", text, re.IGNORECASE):
        return "invalid_process"
    if re.search(r"is not a valid parameter|not a valid option|InvalidRunCard|Invalid value|unknown parameter|"
                 r"is not a valid value|not a valid name|can not be set|could not be converted|"
                 r"Wrong argument|invalid literal|Not valid argument", text, re.IGNORECASE):
        return "bad_parameter"
    if re.search(r"InvalidCmd|is not a valid command|Unknown command|not a valid command", text):
        return "invalid_command"
    if re.search(r"compilation issue|make: \*\*\* .*Error", text):
        return "compilation_error"
    if hits:
        return "other_error"
    if rc not in (0, None):
        return "nonzero_exit"
    if need_events and not events:
        return "no_events"
    return "none"


def feedback_body(result: dict, log_text: str) -> str:
    """The text placed in the frozen feedback template: last 60 lines (ANSI-stripped), at most 4000 chars."""
    lines = strip_ansi(log_text).splitlines()
    tail = "\n".join(lines[-FEEDBACK_LINES:])
    if result.get("timed_out"):
        head = "MadGraph did not finish within 45 minutes.\n"
        tail = tail[-(FEEDBACK_CHARS - len(head)):]
        return head + tail
    return tail[-FEEDBACK_CHARS:]


def _atomic_json(path: Path, obj: dict) -> None:
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, indent=1, sort_keys=True) + "\n")
    os.replace(tmp, path)


def outside_output_paths(artifact: str, work: Path) -> list[Path]:
    """Paths named on `output` lines that resolve outside the run directory (absolute, ~ or ../ paths).
    MG writes those directories outside RUN_ROOT; the harness logs them like the run directory and deletes the
    ones this run created, and looks for the events file there too."""
    out = []
    for ln in artifact.splitlines():
        toks = ln.split("#")[0].split()
        if not toks or toks[0] != "output":
            continue
        for tok in toks[1:]:
            if tok.startswith("-") or ("/" not in tok and not tok.startswith("~")):
                continue
            p = Path(tok).expanduser()
            p = (p if p.is_absolute() else work / p).resolve()
            if not p.is_relative_to(work.resolve()) and p not in out:
                out.append(p)
    return out


def run_artifact(task_id: str, artifact: str, out_dir: Path, timeout: int = TIMEOUT_S) -> dict:
    out_dir = Path(out_dir)
    res_p = out_dir / "result.json"
    if res_p.exists():
        return json.loads(res_p.read_text())
    out_dir.mkdir(parents=True, exist_ok=True)
    with _MG_SLOTS:
        wait_for_disk()
        work = Path(tempfile.mkdtemp(prefix=f"run_{task_id}_", dir=RUN_ROOT))
        res: dict = {"task_id": task_id, "started_utc": utc(), "mg_version": (MG_ROOT / "VERSION").read_text().split()[2],
                     "timeout_s": timeout, "workdir": str(work)}
        if task_id == "mg_runcard_004":
            tpl = prepare_dy_template()
            shutil.copytree(tpl, work / "DY_rc", symlinks=True)
            for c in ("pythia8_card.dat", "delphes_card.dat", "madspin_card.dat", "madanalysis5_parton_card.dat",
                      "madanalysis5_hadron_card.dat", "shower_card.dat"):
                (work / "DY_rc/Cards" / c).unlink(missing_ok=True)
            default = (DY_TEMPLATE / "default_run_card.dat").read_text()
            card, actions = merge_run_card(default, artifact)
            (work / "DY_rc/Cards/run_card.dat").write_text(card)
            (out_dir / "run_card_used.dat").write_text(card)
            res["run_card_actions"] = actions
            script = work / "harness_launch.mg5"
            script.write_text("launch DY_rc -f\n")
            need_events = True
        else:
            script = work / "artifact.mg5"
            script.write_text(artifact)
            need_events = has_launch(artifact)
        outside = [] if task_id == "mg_runcard_004" else outside_output_paths(artifact, work)
        pre_existing = {str(p): p.exists() for p in outside}
        log = out_dir / "mg_log.txt"
        rc, timed_out, rt = _run_mg(script, work, log, timeout)
        raw = log.read_bytes().decode("utf-8", "replace")
        lines = strip_ansi(raw).splitlines()
        hits = [{"pattern": n, "line_no": i + 1, "line": ln[:300]}
                for i, ln in enumerate(lines) for n, rx in ERROR_PATTERNS if rx.search(ln)]
        events = sorted({str(p.relative_to(work)) for g in EVENTS_GLOBS for p in work.glob(g)})
        outside_log = []
        for p in outside:
            ev = sorted({str(q) for g in EVENTS_GLOBS for q in p.glob(g)}) if p.is_dir() else []
            events += ev
            created = p.exists() and not pre_existing[str(p)]
            entry = {"path": str(p), "existed_before": pre_existing[str(p)], "exists_after": p.exists(),
                     "events_files": ev, "removed": False}
            if created and p.is_dir():
                fl = [f"{q.stat().st_size}\t{q}" for q in sorted(p.rglob("*")) if q.is_file() and not q.is_symlink()]
                entry.update(n_files=len(fl), bytes=sum(int(f.split("\t")[0]) for f in fl))
                (out_dir / "produced_files_outside.tsv").open("a").write("size_bytes\tpath\n" + "\n".join(fl) + "\n")
                shutil.rmtree(p, ignore_errors=True)
                entry["removed"] = not p.exists()
            outside_log.append(entry)
        files = []
        for p in sorted(work.rglob("*")):
            if p.is_file() and not p.is_symlink():
                files.append(f"{p.stat().st_size}\t{p.relative_to(work)}")
        (out_dir / "produced_files.tsv").write_text("size_bytes\tpath\n" + "\n".join(files) + "\n")
        success = (rc == 0) and not timed_out and not hits and (bool(events) or not need_events)
        res.update(exit_code=rc, timed_out=timed_out, runtime_s=rt, error_hits=hits[:50], n_error_hits=len(hits),
                   events_required=need_events, events_files=events, events_file_exists=bool(events),
                   n_produced_files=len(files), produced_bytes=sum(int(f.split("\t")[0]) for f in files),
                   outside_outputs=outside_log, mg_success=success,
                   mg_error_category="none" if success else classify(lines, hits, rc, timed_out, need_events,
                                                                      bool(events)),
                   completed_utc=utc())
        if not success and res["mg_error_category"] == "none":
            res["mg_error_category"] = "other_error"
        (out_dir / "feedback_body.txt").write_text(feedback_body(res, raw))
        _atomic_json(res_p, res)
        (work / ".logged").write_text("")
        shutil.rmtree(work, ignore_errors=True)
        return res


if __name__ == "__main__":
    import sys
    t, f, o = sys.argv[1:4]
    print(json.dumps(run_artifact(t, Path(f).read_text(), Path(o)), indent=1))
