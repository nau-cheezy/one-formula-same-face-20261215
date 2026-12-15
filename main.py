#!/usr/bin/env python3
"""Emit the reusable same-face image formula, exactly as written.

The entry in entry.txt is a five-line recipe for keeping one
invented character recognisable across generated images: a locked
description block that is pasted verbatim every time, a template
that only swaps scene, action and camera, three worked scenes, a
reuse rule built on the first approved image as reference, and a
short reject list for spotting drift before it compounds.

This script is only the guard around that text. It reads
entry.txt from its own folder, checks the formula is present and
fits the 1000-character bounty limit, writes it unchanged to
$MAKEFUN_OUTPUT_DIR/entry.txt (falling back to /output/entry.txt,
mode 0644) and prints it.

Standard library only; no network, no randomness, no timestamps.
Running it twice produces byte-identical output, which matters
for a formula whose whole argument is "never reword the lock".
"""

import os
import sys
from pathlib import Path

# The whole formula, internal line breaks included, must fit in
# 1000 characters. The newline ending the file is not counted.
MAX_CHARS = 1000


def load_formula() -> str:
    """Read entry.txt beside this script and return its text.

    Anchoring the lookup to __file__ keeps the script correct
    from any working directory the runner chooses, instead of
    depending on being launched from inside the repository.
    """
    here = Path(__file__).resolve().parent
    raw = (here / "entry.txt").read_text(encoding="utf-8")
    # Strip exactly one trailing newline for the checks and the
    # count. Anything beyond it, like a blank final line, stays
    # in the text and is rejected below rather than forgiven.
    return raw[:-1] if raw.endswith("\n") else raw


def main() -> int:
    entry = load_formula()

    if not entry.strip():
        print("entry.txt is empty", file=sys.stderr)
        return 1

    # Blank lines at either end and stray carriage returns waste
    # characters from a tight budget and usually mean an editor
    # touched the file, so they are errors, not things to trim.
    lines = entry.split("\n")
    if not lines[0].strip() or not lines[-1].strip() or "\r" in entry:
        print(
            "formula must not start or end with a blank line "
            f"(got {len(lines)} lines, {len(entry)} characters)",
            file=sys.stderr,
        )
        return 1

    # Report both counts and stop. Truncating a formula to fit
    # would silently drop the drift check at the end, which is
    # the part that keeps the face the same in practice.
    if len(entry) > MAX_CHARS:
        print(
            f"formula has {len(entry)} characters, limit is {MAX_CHARS}",
            file=sys.stderr,
        )
        return 1

    # Both halves of the recipe must survive any edit: the named
    # lock that gets pasted verbatim, and the REJECT line that
    # catches drift. Losing either one breaks the formula even
    # if the character count still fits.
    if "JUNO-LOCK" not in entry or "REJECT" not in entry:
        print("formula lost its JUNO-LOCK or REJECT line", file=sys.stderr)
        return 1

    # The bounty runner names its collection folder through the
    # environment; a plain local run writes to /output instead.
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.txt"

    # Verbatim write, single trailing newline restored, so the
    # collected bytes match entry.txt byte for byte.
    out_path.write_text(entry + "\n", encoding="utf-8")
    os.chmod(out_path, 0o644)
    print(entry)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
