"""Reviser rewrite: Pitch a Game in One Line, Akun 1 v2 (@walta-exchange).

The entry text below is unchanged from the builder version, byte for
byte: one 108-character line pitching "Mothkeeper". This file only
restructures how that line is checked and written out.

Design (different from the reviser's Pitch + Writer split):
  * ``GateValidator`` owns the gate rules as separate per-rule checks
    and can be tested on any string on its own;
  * ``Pitch`` is now a plain value object delegating to a validator;
  * ``OutputResolver`` resolves the output directory, ``EntryWriter``
    owns the direct, non-atomic file write, and ``Writer`` remains
    only as a facade over the two;
  * ``PitchPipeline`` wires validate -> resolve -> write as three
    explicit stages, and ``run()`` is a thin wrapper over it.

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


class GateValidator:
    """Standalone validator for the bounty gate rules.

    Split out of ``Pitch`` so the gate rules live in one place and can
    be tested on any string without constructing a pitch object.
    Each rule returns a problem string or ``None``.
    """

    def __init__(self, min_chars=GATE_MIN_CHARS, max_chars=GATE_MAX_CHARS):
        self.min_chars = min_chars
        self.max_chars = max_chars

    def _single_line(self, text):
        if "\n" in text or "\r" in text:
            return "must be a single line"
        return None

    def _length(self, text):
        if len(text) < self.min_chars:
            return "too short: {} chars".format(len(text))
        if len(text) > self.max_chars:
            return "too long: {} chars".format(len(text))
        return None

    def problems(self, text):
        """Collect every gate problem for ``text`` (empty = valid)."""
        found = []
        for rule in (self._single_line, self._length):
            problem = rule(text)
            if problem is not None:
                found.append(problem)
        return found

    def validate(self, text):
        """Raise ValueError listing all problems, or return ``text``."""
        problems = self.problems(text)
        if problems:
            raise ValueError("pitch rejected: " + "; ".join(problems))
        return text


class Pitch:
    """One pitch line; validation is delegated to a GateValidator."""

    def __init__(self, text, validator=None):
        self.text = text
        self.validator = validator or GateValidator()

    def check(self):
        """Raise ValueError if the text breaks any gate rule."""
        self.validator.validate(self.text)
        return self

    @property
    def char_count(self):
        return len(self.text)


class OutputResolver:
    """Resolves the output directory from an argument or the env var."""

    def __init__(self, output_dir=None):
        raw = output_dir or os.environ.get("MAKEFUN_OUTPUT_DIR")
        self.directory = Path(raw) if raw else Path(DEFAULT_OUTPUT_DIR)

    def destination(self):
        return self.directory / OUTPUT_FILENAME


class EntryWriter:
    """Writes a validated pitch to entry.txt directly, mode 0644.

    No temporary file and no rename: the grader reads entry.txt
    as a different user, so the file must be created readable
    (0644) in place.
    """

    def __init__(self, resolver=None):
        self.resolver = resolver or OutputResolver()

    def write(self, pitch):
        target = self.resolver.destination()
        target.parent.mkdir(parents=True, exist_ok=True)
        with open(target, "w", encoding="utf-8") as handle:
            handle.write(pitch.text)
        os.chmod(target, OUTPUT_MODE)
        return target


class Writer:
    """Backwards-compatible facade over OutputResolver + EntryWriter."""

    def __init__(self, output_dir=None):
        self._writer = EntryWriter(OutputResolver(output_dir))

    def destination(self):
        return self._writer.resolver.destination()

    def write(self, pitch):
        return self._writer.write(pitch)


class PitchPipeline:
    """Three-stage pipeline: validate the pitch, resolve output, write.

    ``run()`` below is a thin wrapper over this class so the module
    stays importable and testable without side effects.
    """

    def __init__(self, text=PITCH_TEXT, validator=None, writer=None):
        self.pitch = Pitch(text, validator=validator)
        self.writer = writer or EntryWriter()

    def execute(self):
        """Run validate -> write and return (char_count, target path)."""
        self.pitch.check()
        target = self.writer.write(self.pitch)
        return self.pitch.char_count, target


def run(argv=None):
    """Validate the pitch, write it out, report where it landed."""
    count, target = PitchPipeline().execute()
    print("wrote {} chars to {}".format(count, target))
    return 0


def main():
    return run(sys.argv[1:])


if __name__ == "__main__":
    raise SystemExit(main())
