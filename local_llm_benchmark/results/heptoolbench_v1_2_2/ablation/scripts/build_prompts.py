#!/usr/bin/env python3
"""Step 1: build the five "native + field list" prompts (no model calls).

For each native task: read prompt.md byte for byte from HEPToolBench_v122, insert the block from
fieldlist_blocks.py (plus one blank line) before the first line starting with "Return only",
write ablation/prompts/<task>_fieldlist.md and a unified diff against the original, and check
that removing the inserted bytes restores the original exactly.

Also writes ablation/prompts/<task>_fieldlist_sent_prompt.txt: the exact text the benchmark's
own prompt builder (runners/run_ollama_task.build_prompt, used by every local and API runner)
produces when TASKS[task]["prompt"] points at the field-list prompt.md. Input files (the
mg_basic_001 template) are taken unchanged from the native task.
"""
from __future__ import annotations

import difflib
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ABL = HERE.parent
V122 = HERE.parents[3]  # local_llm_benchmark/ (anchored to this file inside the release package)
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(V122))

from fieldlist_blocks import BLOCKS, TASK_PROMPT_DIRS, insert_block  # noqa: E402
from runners import run_ollama_task as rot  # noqa: E402


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def main() -> None:
    out = ABL / "prompts"
    out.mkdir(exist_ok=True)
    summary = {}
    for task, rel in TASK_PROMPT_DIRS.items():
        orig_path = V122 / "tasks" / rel / "prompt.md"
        assert rot.TASKS[task]["prompt"].resolve() == orig_path.resolve(), task
        orig_bytes = orig_path.read_bytes()
        orig = orig_bytes.decode("utf-8")
        new, offset = insert_block(orig, BLOCKS[task])
        inserted = BLOCKS[task] + "\n"
        # removing the inserted bytes must restore the original exactly
        assert new[:offset] + new[offset + len(inserted):] == orig, task
        assert new.count("Return only") == orig.count("Return only"), task
        new_bytes = new.encode("utf-8")
        md = out / f"{task}_fieldlist.md"
        md.write_bytes(new_bytes)
        diff = "".join(difflib.unified_diff(
            orig.splitlines(keepends=True), new.splitlines(keepends=True),
            fromfile=f"HEPToolBench_v122/local_llm_benchmark/tasks/{rel}/prompt.md",
            tofile=f"ablation/prompts/{task}_fieldlist.md"))
        (out / f"{task}_fieldlist.diff").write_text(diff, encoding="utf-8")

        # exact prompt the benchmark's builder sends, with only the prompt path swapped (in memory)
        native_sent = rot.build_prompt(task)
        saved = rot.TASKS[task]
        rot.TASKS[task] = dict(saved, prompt=md)
        try:
            sent = rot.build_prompt(task)
        finally:
            rot.TASKS[task] = saved
        assert rot.build_prompt(task) == native_sent
        (out / f"{task}_fieldlist_sent_prompt.txt").write_bytes(sent.encode("utf-8"))
        summary[task] = {
            "original_prompt_md": str(orig_path),
            "original_sha256": sha(orig_bytes),
            "fieldlist_md_sha256": sha(new_bytes),
            "inserted_at_char": offset,
            "inserted_bytes": len(inserted.encode("utf-8")),
            "native_sent_prompt_sha256": sha(native_sent.encode("utf-8")),
            "fieldlist_sent_prompt_sha256": sha(sent.encode("utf-8")),
            "fieldlist_sent_prompt_bytes": len(sent.encode("utf-8")),
            "input_files": [str(p) for p in saved["inputs"]],
            "input_sha256": [sha(Path(p).read_bytes()) for p in saved["inputs"]],
        }
    (out / "build_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    for t, s in summary.items():
        print(t, s["fieldlist_md_sha256"], "sent", s["fieldlist_sent_prompt_sha256"][:16],
              "native_sent", s["native_sent_prompt_sha256"][:16])


if __name__ == "__main__":
    main()
