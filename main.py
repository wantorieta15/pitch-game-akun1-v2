"""Pitch a Game in One Line - v2 entry for @walta-exchange (Akun 1).

Writes exactly one line - a 108-character pitch for the game
"Mothkeeper" - to $MAKEFUN_OUTPUT_DIR/entry.txt, falling back to
/output/entry.txt. Pure standard library only: no network access,
no secrets, nothing read from outside this repository.

The pitch names the game, shows its hook (breeding moths whose wing
patterns are the keys), and conjures one concrete moment of play: a
library that rearranges itself every midnight. It is a completely
different game from the v1 entry (no lighthouse, no storm, no
rewinding) and from the Akun 2 entries.
"""

import os

ENTRY = "Mothkeeper: breed moths whose wing patterns are the keys to a library that rearranges itself every midnight."

MIN_LENGTH = 1
MAX_LENGTH = 140


def main():
    """Validate the pitch and write it to entry.txt directly."""
    if "\n" in ENTRY or "\r" in ENTRY:
        raise ValueError("pitch must be a single line")
    if not MIN_LENGTH <= len(ENTRY) <= MAX_LENGTH:
        raise ValueError("pitch length out of gate: {}".format(len(ENTRY)))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    # Direct write (no atomic temp-file dance): the grader reads
    # entry.txt as another user, so the file must stay world-readable.
    with open(path, "w", encoding="utf-8") as f:
        f.write(ENTRY)
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
