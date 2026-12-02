"""Reviser rewrite: Pitch a Game in One Line, Akun 1 v2 (@walta-exchange).

The entry text below is unchanged from the builder version, byte for
byte: one 108-character line pitching "Mothkeeper". This file only
restructures how that line is checked and written out.

Design (different from the builder's flat script):
  * a small value object (``Pitch``) owns the text and its gate checks;
  * a ``Writer`` object owns resolving the output directory and the
    direct, non-atomic file write;
  * ``run()`` wires the two together and returns a process exit code,
    so the module is importable and testable without side effects.

Pure Python standard library only. No network, no secrets, nothing
read from outside this repository.
"""

import os
import sys
from pathlib import Path

# The pitch itself. Do not edit: the bounty gate requires 1-140
# characters on exactly one line, and this exact wording is the v2
# entry for Akun 1.
PITCH_TEXT = "Mothkeeper: breed moths whose wing patterns are the keys to a library that rearranges itself every midnight."

GATE_MIN_CHARS = 1
GATE_MAX_CHARS = 140
DEFAULT_OUTPUT_DIR = "/output"
OUTPUT_FILENAME = "entry.txt"
OUTPUT_MODE = 0o644


class Pitch:
    """One pitch line plus the bounty gate it must satisfy."""

    def __init__(self, text):
        self.text = text

    def check(self):
        """Raise ValueError if the text breaks any gate rule."""
        problems = []
        if "\n" in self.text or "\r" in self.text:
            problems.append("must be a single line")
        if len(self.text) < GATE_MIN_CHARS:
            problems.append("too short: {} chars".format(len(self.text)))
        if len(self.text) > GATE_MAX_CHARS:
            problems.append("too long: {} chars".format(len(self.text)))
        if problems:
            raise ValueError("pitch rejected: " + "; ".join(problems))
        return self

    @property
    def char_count(self):
        return len(self.text)


class Writer:
    """Resolves the output directory and writes entry.txt directly."""

    def __init__(self, output_dir=None):
        raw = output_dir or os.environ.get("MAKEFUN_OUTPUT_DIR")
        self.directory = Path(raw) if raw else Path(DEFAULT_OUTPUT_DIR)

    def destination(self):
        return self.directory / OUTPUT_FILENAME

    def write(self, pitch):
        """Write the pitch with a plain open() and a world-readable mode.

        No temporary file and no rename: the grader reads entry.txt
        as a different user, so the file must be created readable
        (0644) in place.
        """
        target = self.destination()
        target.parent.mkdir(parents=True, exist_ok=True)
        with open(target, "w", encoding="utf-8") as handle:
            handle.write(pitch.text)
        os.chmod(target, OUTPUT_MODE)
        return target


def run(argv=None):
    """Validate the pitch, write it out, report where it landed."""
    pitch = Pitch(PITCH_TEXT).check()
    target = Writer().write(pitch)
    print("wrote {} chars to {}".format(pitch.char_count, target))
    return 0


def main():
    return run(sys.argv[1:])


if __name__ == "__main__":
    raise SystemExit(main())
