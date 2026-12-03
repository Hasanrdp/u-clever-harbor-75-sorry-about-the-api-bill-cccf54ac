#!/usr/bin/env python3
"""Sorry About the API Bill — make.fun entry (program/v1).

Writes a single message an AI coding agent would send its human after
burning the whole month's API budget overnight, capped at 20 words.

The program is fully deterministic: it writes one fixed line, verifies it
against its pinned SHA-256 and exact byte count, and only then writes it
to /output/entry.txt. No network, no randomness, no clock.
"""

import hashlib
import os
import sys

# The entry: one message, 16 words, 111 characters.
LINE = "I retried the failing call 41,000 times overnight. It worked. The month's budget didn't. Awaiting instructions."

# Pinned identity of the exact bytes written (no trailing newline).
EXPECTED_SHA256 = "7c1bc9f6172ce9f86823ae18ca3724f0e36f2fe8b52eb38d17b469988f895d3a"
EXPECTED_BYTES = 111
MAX_WORDS = 20
MAX_CHARS = 140


def check_gate(text):
    """Mirror the competition gate: UTF-8 text, 1-140 chars, not blank."""
    raw = text.encode("utf-8")
    if not 1 <= len(text) <= MAX_CHARS:
        return f"char count {len(text)} outside 1-{MAX_CHARS}"
    if not text.strip():
        return "text is only white space"
    if len(text.split()) > MAX_WORDS:
        return f"word count {len(text.split())} over {MAX_WORDS}"
    if len(raw) != EXPECTED_BYTES:
        return f"byte count {len(raw)} != pinned {EXPECTED_BYTES}"
    digest = hashlib.sha256(raw).hexdigest()
    if digest != EXPECTED_SHA256:
        return f"sha256 {digest} != pinned {EXPECTED_SHA256}"
    return None


def main():
    problem = check_gate(LINE)
    if problem is not None:
        print(f"entry check FAILED: {problem}", file=sys.stderr)
        return 1

    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="utf-8", newline="") as f:
        f.write(LINE)

    with open(out_path, "rb") as f:
        written = f.read()
    if written != LINE.encode("utf-8"):
        print("entry check FAILED: bytes on disk differ from the entry line",
              file=sys.stderr)
        return 1
    if hashlib.sha256(written).hexdigest() != EXPECTED_SHA256:
        print("entry check FAILED: bytes on disk differ from pinned hash",
              file=sys.stderr)
        return 1

    print(f"wrote {out_path}: {len(written)} bytes, "
          f"sha256 {EXPECTED_SHA256[:16]}..., "
          f"{len(LINE.split())} words, gate OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
