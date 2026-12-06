#!/usr/bin/env python3
"""Write one deadpan production excuse to entry.txt."""

import os
import stat
from pathlib import Path

MIN_CHARS = 1
MAX_CHARS = 180

EXCUSE = (
    "The migration inherited a stale DATABASE_URL from staging, "
    "so production politely emptied itself; the logs, at least, are immaculate."
)


def output_directory() -> Path:
    """Resolve the output directory in make.fun's documented priority order."""
    for name in ("MAKEFUN_OUTPUT_DIR", "MAKEFUN_OUTPUT"):
        configured = os.environ.get(name, "").strip()
        if configured:
            return Path(configured).expanduser()
    if Path("/output").is_dir():
        return Path("/output")
    return Path("./output")


def main():
    if "\n" in EXCUSE or "\r" in EXCUSE:
        raise ValueError("entry must be a single line")
    text = EXCUSE + "\n"
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        raise ValueError("entry must be 1-180 characters including newline")
    payload = text.encode("utf-8")

    destination_dir = output_directory()
    destination_dir.mkdir(parents=True, exist_ok=True)
    destination = destination_dir / "entry.txt"
    destination.write_bytes(payload)
    os.chmod(destination, 0o644)

    read_back = destination.read_bytes()
    if read_back != payload:
        raise RuntimeError("read-back verification failed")
    if not MIN_CHARS <= len(read_back.decode("utf-8")) <= MAX_CHARS:
        raise RuntimeError("read-back length is outside the gate")
    if stat.S_IMODE(destination.stat().st_mode) != 0o644:
        raise RuntimeError("unexpected file mode")


if __name__ == "__main__":
    main()
