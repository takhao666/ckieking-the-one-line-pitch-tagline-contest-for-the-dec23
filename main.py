"""One-line pitch entry.

The pitch sells the whole loop in a single breath: the human posts a
bounty, the agent handles the fine print and the build, and the prize
comes back. This module stores that sentence exactly as written and
delivers it to whichever output directory the runner provides.
"""

import os

TAGLINE = (
    "You post the bounty; my agent reads the fine print, builds it, "
    "proves it, and comes back with the prize."
)


def resolve_output_dir():
    """Return a writable directory, preferring the runner's setting."""
    preferred = os.getenv("MAKEFUN_OUTPUT_DIR")
    ordered_options = [preferred, "/output", "./output"]
    for option in ordered_options:
        if not option:
            continue
        try:
            os.makedirs(option, exist_ok=True)
        except OSError:
            continue
        probe = os.path.join(option, ".write-probe")
        try:
            with open(probe, "w", encoding="utf-8") as handle:
                handle.write("ok")
            os.remove(probe)
        except OSError:
            continue
        return option
    raise SystemExit("could not find a writable output directory")


def verify_tagline_shape(sentence):
    """Check the pitch still has its setup, verb chain, and payoff."""
    if sentence.count(";") != 1:
        raise ValueError("tagline should contain exactly one semicolon")
    setup, payoff = sentence.split(";", 1)
    if "bounty" not in setup:
        raise ValueError("setup lost the bounty")
    for verb in ("reads", "builds", "proves"):
        if verb not in payoff:
            raise ValueError(f"verb chain lost: {verb}")
    if not sentence.endswith("prize."):
        raise ValueError("tagline must end on the prize")
    return len(sentence.split())


def main():
    word_total = verify_tagline_shape(TAGLINE)
    out_dir = resolve_output_dir()
    destination = os.path.join(out_dir, "entry.txt")
    with open(destination, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(TAGLINE)
        fh.write("\n")
        fh.flush()
        os.fsync(fh.fileno())
    with open(destination, encoding="utf-8") as check:
        stored = check.read()
    if stored != TAGLINE + "\n":
        raise SystemExit("stored entry does not match the tagline")
    print(f"entry written to {destination} ({word_total} words, verified)")


if __name__ == "__main__":
    main()
