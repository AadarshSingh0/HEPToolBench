#!/usr/bin/env python3
"""Descriptive diagnostics for the symmetric rescoring (frozen with the rule).

Nothing here changes what is scored. These functions only label responses:

  classify_line(line)       blank | comment | command | card | markup | prose
  prose_lines(text)         lines of ``text`` classified as prose
  unfenced_prose_lines(text)
                            prose lines of the response outside complete fenced
                            blocks, after step (a) (think removal) of extract_native
  strict_failure_kind(failure_modes)
                            why a structured scorer's strict_json_only flag is False:
                            fence | surrounding_text | other

Line grammar (one grammar for all eight native tasks; it errs towards NOT calling a
line prose):
  blank    empty after stripping spaces/tabs
  markup   a backtick or tilde fence line (```lang, ```, ~~~), a lone <think> or
           </think> tag, or a lone chat-template token such as <|im_start|>
  comment  starts with '#', '!' or '//'  (MadGraph cards treat '#' as a comment, so
           a Markdown heading '### ...' is a comment too)
  command  first token (split on whitespace or '=') is an MG5_aMC / launch-menu
           command word (MG5_WORDS below); or a bare menu choice (digits only); or a
           bare path to a card/script file; or process syntax with '>' or '->'
           between particle-like tokens (e.g. 'p p > t t~', counted as a malformed
           command, not prose)
  card     a run-card style assignment 'X = Y' (either order, optional '!'/'#'
           comment); a param-card 'BLOCK'/'DECAY' line; or a line of numbers with an
           optional trailing '#' comment
  prose    any other non-blank line (sentences, Markdown list items, headers such
           as 'proc_card.dat:', numbered steps such as '1. import model sm')
"""
from __future__ import annotations

import re

from extract_native import first_fenced_block, is_fence_open, remove_think, split_lines

MG5_WORDS = {
    # MG5_aMC command interface
    "import", "define", "generate", "add", "output", "launch", "set", "display", "check",
    "help", "history", "exit", "quit", "install", "open", "shell", "save", "tutorial",
    "generate_events", "multi_run", "survey", "refine", "combine_events", "store_events",
    "compute_widths", "calculate_decay_widths", "decay_events", "systematics", "update",
    "edit_cards", "print_results", "plot", "pythia8", "delphes", "madanalysis5",
    # launch-menu switches and answers
    "shower", "detector", "analysis", "madspin", "reweight", "done", "auto", "order",
    "fixed_order",
}
_NUM = r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eEdD][-+]?\d+)?"
FENCE_LINE_RE = re.compile(r"^(`{3,}|~{3,})")
TAG_LINE_RE = re.compile(r"^(</?think>|<\|[^|<>]*\|>)$", re.IGNORECASE)
ASSIGN_RE = re.compile(r"^[^\s=]+\s*=\s*[^\s=]")
PARAM_BLOCK_RE = re.compile(r"^(block|decay)\s+\S", re.IGNORECASE)
NUMERIC_LINE_RE = re.compile(rf"^{_NUM}(?:\s+{_NUM})*\s*(?:#.*)?$")
PATH_RE = re.compile(r"^(?:\.{0,2}/|~/)?[\w.+-]+(?:/[\w.+-]+)*\.(?:dat|txt|cmnd|cmd|tcl|lhe|gz|hepmc|py)$")
PROCESS_RE = re.compile(r"^[A-Za-z0-9][\w~+\-]*(?:\s+[\w~+\-]+)*\s*-?>\s*[\w~+\-]")


def classify_line(line: str) -> str:
    s = line.strip()
    if not s:
        return "blank"
    if FENCE_LINE_RE.match(s) or TAG_LINE_RE.match(s):
        return "markup"
    if s.startswith(("#", "!", "//")):
        return "comment"
    first = re.split(r"[\s=]+", s, maxsplit=1)[0].lower()
    if first in MG5_WORDS or s.isdigit() or PATH_RE.match(s) or PROCESS_RE.match(s):
        return "command"
    if ASSIGN_RE.match(s) or PARAM_BLOCK_RE.match(s) or NUMERIC_LINE_RE.match(s):
        return "card"
    return "prose"


def prose_lines(text: str) -> list[str]:
    return [ln for ln in split_lines(text) if classify_line(ln) == "prose"]


def unfenced_prose_lines(text: str) -> list[str]:
    """Prose lines outside complete fenced blocks, after think removal (step (a))."""
    after_a = remove_think(text)[0]
    lines = split_lines(after_a)
    inside: set[int] = set()
    rest_start = 0
    while True:
        block = first_fenced_block("\n".join(lines[rest_start:]))
        if block is None:
            break
        i, j = block
        inside.update(range(rest_start + i, rest_start + j + 1))
        rest_start += j + 1
    return [ln for k, ln in enumerate(lines) if k not in inside and classify_line(ln) == "prose"]


def strict_failure_kind(failure_modes: list[str] | None) -> str:
    """For the structured scorers whose extract_json() records why recovery was needed."""
    modes = set(failure_modes or [])
    if "includes_markdown_fence" in modes:
        return "fence"
    if "includes_explanation_not_json_only" in modes:
        return "surrounding_text"
    return "other"


def has_think_tag(text: str) -> bool:
    return re.search(r"</?think>", text, re.IGNORECASE) is not None


def has_backticks_without_fence_line(text: str) -> bool:
    return "```" in text and not any(is_fence_open(ln) for ln in split_lines(text))
