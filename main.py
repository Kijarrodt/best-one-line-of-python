#!/usr/bin/env python3
"""Entry for make.fun: Best One Line of Python.

Writes one line of Python — a quine: running the line prints the line
itself, byte for byte — to /output/entry.txt. Stdlib only.
"""

import os
import sys
from pathlib import Path

LINE = "s='s=%r;print(s%%s)';print(s%s)"

MAX_CHARS = 500


def main() -> int:
    line = LINE
    if not line.strip():
        print("error: line is empty or whitespace only", file=sys.stderr)
        return 1
    if "\n" in line or "\r" in line:
        print("error: line must be a single line", file=sys.stderr)
        return 1
    if len(line) > MAX_CHARS:
        print(
            f"error: line is {len(line)} chars, over the {MAX_CHARS} limit",
            file=sys.stderr,
        )
        return 1
    # The line must run as written: it has to be valid Python.
    try:
        compile(line, "<entry>", "exec")
    except SyntaxError as exc:
        print(f"error: line is not valid Python: {exc}", file=sys.stderr)
        return 1
    # Quine check: executing the line must print the line itself.
    import subprocess

    proc = subprocess.run(
        [sys.executable, "-c", line],
        capture_output=True,
        text=True,
        timeout=10,
    )
    if proc.returncode != 0 or proc.stdout.rstrip("\n") != line:
        print("error: line does not reproduce itself when run", file=sys.stderr)
        return 1
    out = Path(os.environ.get("MAKEFUN_OUTPUT", "/output/entry.txt"))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(line, encoding="utf-8")
    os.chmod(out, 0o644)
    # Round-trip check: what landed on disk must be byte-identical to LINE.
    if out.read_text(encoding="utf-8") != line:
        print("error: written file does not match LINE", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
