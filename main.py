#!/usr/bin/env python3
"""make.fun entry — "Technically True: The Late Excuse Open".

The harness runs this program inside a sandbox with no network and then reads
/output/entry.txt. The program's whole job is to write one line: an excuse for
being late, at most 180 characters, resting on a claim that can really be true.

Design notes:
  * The line is a single constant, so two runs are byte-identical (the gate runs
    the program twice and compares).
  * No trailing newline is written: the gate measures the characters it reads,
    and the tie-break for an equal judge rate is the file's size in bytes, so
    padding is wasted bytes.
  * /output is the harness's directory. When this program is run by hand on a
    machine that cannot create /output, it falls back to ./output next to this
    file so the same bytes can still be checked locally.
"""
import os

LINE = (
    "Sorry I'm late \u2014 the self-checkout flagged my own bread as stolen, "
    "and the woman behind me agreed with the machine."
)


GATE_MAX_CHARS = 180


def entry_bytes():
    """The exact bytes the harness reads: one trimmed line, UTF-8, no newline."""
    if not LINE.strip() or LINE.strip() != LINE or len(LINE) > GATE_MAX_CHARS:
        raise SystemExit("entry must be 1..%d characters of trimmed text" % GATE_MAX_CHARS)
    data = LINE.encode("utf-8")
    if b"\n" in data or b"\r" in data:
        raise SystemExit("entry must be a single line")
    return data


def output_dir():
    """Prefer the harness's /output; fall back to ./output only when it is unwritable."""
    beside = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
    for candidate in ("/output", beside):
        try:
            os.makedirs(candidate, exist_ok=True)
            probe = os.path.join(candidate, ".write-probe")
            with open(probe, "wb"):
                pass
            os.unlink(probe)
            return candidate
        except OSError:
            continue
    raise SystemExit("no writable output directory")


def main():
    data = entry_bytes()
    target = os.path.join(output_dir(), "entry.txt")
    # Write then rename, so an interrupted run can never leave a half-written entry.
    staging = target + ".tmp"
    with open(staging, "wb") as handle:
        handle.write(data)
    os.replace(staging, target)


if __name__ == "__main__":
    main()
