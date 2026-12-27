#!/usr/bin/env python3
"""Tolerant cleanup for native-syntax HEPToolBench responses.

Frozen rule of the symmetric rescoring (see RULES.md and FREEZE.txt). The text
returned by extract_native() is written to the task's artifact file and scored
by the UNCHANGED native scorer.

extract_native(text) applies exactly three steps, in this order:

  (a) THINK.   Remove every complete <think>...</think> block (tags matched
               case-insensitively, shortest match, across lines). Then, if the
               remaining text begins (after optional whitespace) with a <think>
               tag that has no </think> after it, remove from that tag up to the
               start of the first fence-opening line that follows it, or to the
               end of the text if no such line exists.
  (b) FENCE.   If the remaining text contains a fenced block, keep only the
               content of the FIRST fenced block (any language tag). Otherwise
               keep the text unchanged.
  (c) TRIM.    Strip leading and trailing whitespace and end with exactly one
               newline.

Nothing else is changed: unfenced prose lines are kept, commands are not
rewritten, a stray </think> without an opening tag, <thinking> tags, chat-template
tokens (<|im_start|> ...) and tilde (~~~) fences are left as they are.

Fence definitions used by (a) and (b), following CommonMark for backtick fences:
  * fence-opening line: optional spaces/tabs, then three or more backticks, then
    an info string (language tag) that contains no backtick. The info string is
    discarded. So a one-line ```...``` is inline code, not a fence.
  * fence-closing line: a later line made of optional spaces/tabs, at least as many
    backticks as the opener, and optional trailing spaces/tabs only.
  * fenced block: an opening line together with its first closing line. Its
    content is the lines strictly between them (possibly none). An opening line
    with no closing line does not form a fenced block, so an unclosed fence leaves
    the text unchanged in (b).
Lines are split on \\r\\n, \\r or \\n; the output always uses \\n.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

THINK_BLOCK_RE = re.compile(r"<think>.*?</think>", re.IGNORECASE | re.DOTALL)
THINK_OPEN_LEADING_RE = re.compile(r"\s*<think>", re.IGNORECASE)
THINK_CLOSE_RE = re.compile(r"</think>", re.IGNORECASE)
FENCE_OPEN_RE = re.compile(r"^[ \t]*(`{3,})([^`]*)$")
LINE_SPLIT_RE = re.compile(r"\r\n|\r|\n")


def split_lines(text: str) -> list[str]:
    return LINE_SPLIT_RE.split(text)


def is_fence_open(line: str) -> int:
    """Number of backticks if ``line`` is a fence-opening line, else 0."""
    m = FENCE_OPEN_RE.match(line)
    return len(m.group(1)) if m else 0


def is_fence_close(line: str, n_ticks: int) -> bool:
    s = line.strip(" \t")
    return len(s) >= n_ticks and set(s) == {"`"}


def first_fenced_block(text: str) -> tuple[int, int] | None:
    """(opening line index, closing line index) of the first fenced block, or None.

    The first opening line that has a closing line wins. An opening line without a
    closing line cannot be followed by a complete block (any later backtick-only
    line would have closed it), so None is returned in that case.
    """
    lines = split_lines(text)
    for i, line in enumerate(lines):
        n = is_fence_open(line)
        if not n:
            continue
        for j in range(i + 1, len(lines)):
            if is_fence_close(lines[j], n):
                return i, j
        return None
    return None


def has_fence_opening_line(text: str) -> bool:
    return any(is_fence_open(line) for line in split_lines(text))


@dataclass(frozen=True)
class Steps:
    think_blocks_removed: int        # complete <think>...</think> blocks removed in (a)
    think_unterminated_removed: bool  # an unterminated leading <think> block removed in (a)
    fence_extracted: bool            # (b) kept the content of the first fenced block
    fence_block_empty: bool          # that content was empty or whitespace only
    unclosed_fence: bool             # a fence-opening line with no closing line (text left as is in (b))
    trim_changed: bool               # (c) changed the text

    @property
    def think_removed(self) -> bool:
        return self.think_blocks_removed > 0 or self.think_unterminated_removed


def remove_think(text: str) -> tuple[str, int, bool]:
    """Step (a). Returns (text, complete blocks removed, unterminated leading block removed)."""
    text, n_blocks = THINK_BLOCK_RE.subn("", text)
    m = THINK_OPEN_LEADING_RE.match(text)
    if m and not THINK_CLOSE_RE.search(text, m.end()):
        rest = text[m.end():]
        pos = 0
        cut = len(rest)
        for line in re.split(r"(?<=\n)|(?<=\r)(?!\n)", rest):
            # ``line`` keeps its terminator; test the line content only
            if is_fence_open(line.rstrip("\r\n")):
                cut = pos
                break
            pos += len(line)
        return text[: m.start()] + rest[cut:], n_blocks, True
    return text, n_blocks, False


def extract_fence(text: str) -> tuple[str, bool, bool]:
    """Step (b). Returns (text, fence extracted, extracted content empty)."""
    block = first_fenced_block(text)
    if block is None:
        return text, False, False
    i, j = block
    content = "\n".join(split_lines(text)[i + 1 : j])
    return content, True, not content.strip()


def trim(text: str) -> str:
    """Step (c)."""
    return text.strip() + "\n"


def extract_native_steps(text: str) -> tuple[str, Steps]:
    after_a, n_blocks, unterminated = remove_think(text)
    after_b, extracted, empty = extract_fence(after_a)
    out = trim(after_b)
    unclosed = (not extracted) and has_fence_opening_line(after_a)
    return out, Steps(
        think_blocks_removed=n_blocks,
        think_unterminated_removed=unterminated,
        fence_extracted=extracted,
        fence_block_empty=empty,
        unclosed_fence=unclosed,
        trim_changed=out != after_b,
    )


def extract_native(text: str) -> str:
    return extract_native_steps(text)[0]
