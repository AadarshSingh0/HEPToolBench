#!/usr/bin/env python3
"""Tests for the frozen symmetric-rescoring rule (extract_native.py, diagnostics.py).

Part 1: hand-written unit cases for extract_native (steps a, b, c and the edge cases
        that RULES.md pins down).
Part 2: the descriptive line grammar in diagnostics.py.
Part 3: end-to-end through the unchanged v1.2.2 entry point, using each native task's
        own reference answer (expected/): bare, fenced, think+fenced, prose+fenced and
        unterminated-think+fenced variants must give 1.0/True after extract_native,
        and an unfenced-prose variant must score exactly as it does officially.

Run: /usr/bin/python3 -I -B test_extract_native.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from diagnostics import classify_line, prose_lines, strict_failure_kind, unfenced_prose_lines  # noqa: E402
from extract_native import extract_native, extract_native_steps  # noqa: E402

CARD = "import model sm\ndefine p = g u c d s u~ c~ d~ s~\ngenerate p p > t t~\noutput TTbar\nlaunch\nset ebeam1 6500\nset ebeam2 6500\n"


class ExtractNativeCases(unittest.TestCase):
    def check(self, text: str, expected: str, **steps) -> None:
        out, st = extract_native_steps(text)
        self.assertEqual(out, expected)
        self.assertEqual(extract_native(text), expected)
        for k, v in steps.items():
            self.assertEqual(getattr(st, k), v, k)

    # --- no change apart from trimming
    def test_01_bare_card_unchanged(self):
        self.check(CARD, CARD, think_removed=False, fence_extracted=False, trim_changed=False)

    def test_02_trim_whitespace_and_single_newline(self):
        self.check("\n\n  " + CARD + "\n\n\n", "  ".strip() + CARD, trim_changed=True)

    def test_03_no_trailing_newline_gets_one(self):
        self.check(CARD.rstrip("\n"), CARD, trim_changed=True)

    # --- fences
    def test_04_fenced_card_text_tag(self):
        self.check("```text\n" + CARD + "```\n", CARD, fence_extracted=True)

    def test_05_fenced_card_no_tag(self):
        self.check("```\n" + CARD + "```", CARD, fence_extracted=True)

    def test_06_fenced_card_other_tags(self):
        for tag in ("bash", "mg5", "madgraph", "plaintext", "Text"):
            self.check(f"```{tag}\n" + CARD + "```\n", CARD, fence_extracted=True)

    def test_07_two_fences_first_wins(self):
        self.check("```\n" + CARD + "```\n\n```\nlaunch\nshower=Pythia8\n```\n", CARD, fence_extracted=True)

    def test_08_prose_plus_fence_plus_prose(self):
        text = "Here is the process card:\n\n```text\n" + CARD + "```\n\nThis generates top pairs at 13 TeV."
        self.check(text, CARD, fence_extracted=True)

    def test_09_empty_first_fence_is_used(self):
        self.check("```\n```\n```\n" + CARD + "```\n", "\n", fence_extracted=True, fence_block_empty=True)

    def test_10_unclosed_fence_leaves_text_unchanged(self):
        text = "```text\n" + CARD
        self.check(text, text.strip() + "\n", fence_extracted=False, unclosed_fence=True)

    def test_11_inline_triple_backticks_are_not_a_fence(self):
        text = "```generate p p > t t~```\n" + CARD
        self.check(text, text, fence_extracted=False, unclosed_fence=False)

    def test_12_indented_fence_lines(self):
        self.check("  ```text\n" + CARD + "  ```\n", CARD, fence_extracted=True)

    def test_13_longer_fence_with_inner_triple_backticks(self):
        inner = "launch\n```\nnot a closer\n"
        self.check("````\n" + inner + "````\n", inner, fence_extracted=True)

    def test_14_tilde_fence_not_handled(self):
        text = "~~~\n" + CARD + "~~~\n"
        self.check(text, text, fence_extracted=False)

    def test_15_crlf_line_endings(self):
        text = "```text\r\n" + CARD.replace("\n", "\r\n") + "```\r\n"
        self.check(text, CARD, fence_extracted=True)

    # --- think blocks
    def test_16_think_block_then_bare_card(self):
        self.check("<think>\nThe user wants top pairs.\n</think>\n\n" + CARD, CARD,
                   think_blocks_removed=1, think_unterminated_removed=False, fence_extracted=False)

    def test_17_think_block_then_fenced_card(self):
        self.check("<think>\nreason ```text``` here\n</think>\n```text\n" + CARD + "```", CARD,
                   think_blocks_removed=1, fence_extracted=True)

    def test_18_several_think_blocks_and_upper_case_tags(self):
        self.check("<THINK>a</THINK>\n" + CARD.replace("launch\n", "launch\n<think>b\nc</think>"), CARD,
                   think_blocks_removed=2)

    def test_19_unterminated_leading_think_up_to_fence(self):
        text = "  <think>\nI will write the card.\n```text\n" + CARD + "```\n"
        self.check(text, CARD, think_unterminated_removed=True, fence_extracted=True)

    def test_20_unterminated_leading_think_to_end(self):
        self.check("<think>\nlong reasoning that never ends\ngenerate p p > t t~\n", "\n",
                   think_unterminated_removed=True, fence_extracted=False)

    def test_21_unterminated_think_not_leading_is_kept(self):
        text = CARD + "<think>\ntrailing reasoning\n"
        self.check(text, text, think_removed=False)

    def test_22_stray_closing_think_is_kept(self):
        text = "reasoning without an opening tag\n</think>\n" + CARD
        self.check(text, text, think_removed=False)

    def test_23_thinking_tags_and_chat_tokens_are_kept(self):
        text = "<thinking>x</thinking>\n<|im_start|>assistant\n" + CARD
        self.check(text, text, think_removed=False, fence_extracted=False)

    def test_24_unfenced_prose_is_not_removed(self):
        text = "Here is the MadGraph card you asked for:\n" + CARD + "Run it with ./bin/mg5_aMC.\n"
        self.check(text, text, fence_extracted=False, think_removed=False)

    def test_25_complete_then_unterminated_think(self):
        text = "<think>a</think>\n<think>b\n```\n" + CARD + "```\n"
        self.check(text, CARD, think_blocks_removed=1, think_unterminated_removed=True, fence_extracted=True)

    def test_26_empty_input(self):
        self.check("", "\n")

    def test_27_idempotent_on_outputs(self):
        for text in (CARD, "```text\n" + CARD + "```", "<think>x</think>" + CARD, "Here:\n" + CARD):
            once = extract_native(text)
            self.assertEqual(extract_native(once), once)


class Diagnostics(unittest.TestCase):
    def test_line_classes(self):
        cases = {
            "import model sm": "command", "define p = g u c d s u~ c~ d~ s~": "command",
            "generate p p > t t~": "command", "output TTbar_P8_Delphes -f": "command", "launch": "command",
            "shower=Pythia8": "command", "set nevents 10000": "command", "done": "command", "0": "command",
            "./Cards/delphes_card.dat": "command", "p p > t t~": "command", "p p -> e+ e-": "command",
            "10000 = nevents ! Number of unweighted events": "card", "nevents = 10000": "card",
            "2.5 = etal": "card", "Block MASS": "card", "6 1.730000e+02 # MT": "card", "DECAY 6 1.5": "card",
            "# comment": "comment", "### proc_card.dat": "comment", "! run card comment": "comment",
            "```text": "markup", "```": "markup", "~~~": "markup", "</think>": "markup", "<|im_start|>": "markup",
            "": "blank", "   ": "blank",
            "Here is the process card:": "prose", "proc_card.dat:": "prose", "1. import model sm": "prose",
            "- generate p p > t t~": "prose", "This card generates top pairs.": "prose",
            "**Explanation**": "prose",
        }
        for line, cls in cases.items():
            self.assertEqual(classify_line(line), cls, line)

    def test_prose_lines_and_unfenced_prose(self):
        text = "<think>\nI think therefore\n</think>\nHere is the card:\n```text\nNot prose? inside fence\n" + CARD + "```\nThat is all.\n"
        self.assertEqual(unfenced_prose_lines(text), ["Here is the card:", "That is all."])
        self.assertEqual(prose_lines(extract_native(text)), ["Not prose? inside fence"])
        self.assertEqual(unfenced_prose_lines(CARD), [])
        self.assertEqual(unfenced_prose_lines("A\n```\nx\n```\nB\n```\ny\n```\nC"), ["A", "B", "C"])

    def test_strict_failure_kind(self):
        self.assertEqual(strict_failure_kind(["includes_markdown_fence"]), "fence")
        self.assertEqual(strict_failure_kind(["includes_explanation_not_json_only"]), "surrounding_text")
        self.assertEqual(strict_failure_kind(["includes_markdown_fence", "includes_explanation_not_json_only"]), "fence")
        self.assertEqual(strict_failure_kind([]), "other")
        self.assertEqual(strict_failure_kind(None), "other")


LB = HERE.parents[2]  # local_llm_benchmark/ (anchored to this file inside the release package)
ENTRY = LB / "runners/evaluate_submission.py"
NATIVE = {
    "mg_basic_001": ("mg_basic/task_001_drell_yan_template", "proc_card.dat"),
    "mg_basic_002": ("mg_basic/task_002_top_pair_freeform", "proc_card.dat"),
    "mg_basic_003": ("mg_basic/task_003_higgs_jet_freeform", "proc_card.dat"),
    "mg_debug_001": ("mg_debug/task_001_drell_yan_repair", "proc_card.dat"),
    "mg_debug_002": ("mg_debug/task_002_top_pair_repair", "proc_card.dat"),
    "mg_debug_003": ("mg_debug/task_003_higgs_jet_repair", "proc_card.dat"),
    "mg_runcard_004": ("mg_runcard/task_004_drell_yan_cuts_direct", "run_card.dat"),
    "mg_workflow_005": ("mg_workflow/task_005_ttbar_pythia_delphes_direct", "mg5_script.txt"),
}


def score(task: str, artifact: str, text: str) -> tuple[bool, float]:
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    with tempfile.TemporaryDirectory(prefix="htb_sym_test_") as tmp:
        sub = Path(tmp) / "submission" / artifact
        sub.parent.mkdir()
        sub.write_text(text, encoding="utf-8")
        proc = subprocess.run([sys.executable, str(ENTRY), "--task", task, "--submission", str(sub)],
                              cwd=tmp, env=env, capture_output=True, text=True, timeout=120, check=True)
    res = json.loads(proc.stdout)
    return bool(res["passed"]), float(res["score"])


class EndToEndReferenceAnswers(unittest.TestCase):
    def test_reference_variants(self):
        for task, (rel, artifact) in NATIVE.items():
            ref = (LB / "tasks" / rel / "expected" / artifact).read_text(encoding="utf-8")
            with self.subTest(task=task):
                self.assertEqual(score(task, artifact, ref), (True, 1.0), "reference answer, official")
                wrapped = {
                    "fenced": "```text\n" + ref + "```\n",
                    "think+fenced": "<think>\nI need the " + task + " file.\n</think>\n```\n" + ref + "```",
                    "prose+fenced": "Here is the file you asked for:\n\n```mg5\n" + ref + "```\n\nIt follows the task.",
                    "unterminated think+fenced": "<think>\nreasoning that is never closed\n```text\n" + ref + "```\n",
                }
                for name, text in wrapped.items():
                    self.assertFalse(score(task, artifact, text)[0], f"{name}: official must fail")
                    self.assertEqual(score(task, artifact, extract_native(text)), (True, 1.0), f"{name}: tolerant")
                bare = extract_native(ref)
                self.assertEqual(score(task, artifact, bare), (True, 1.0), "bare: tolerant")
                prose = "Here is the file you asked for:\n" + ref
                self.assertEqual(extract_native(prose), prose.strip() + "\n")
                self.assertEqual(score(task, artifact, extract_native(prose)), score(task, artifact, prose),
                                 "unfenced prose: tolerant must equal official")


if __name__ == "__main__":
    unittest.main(verbosity=1)
