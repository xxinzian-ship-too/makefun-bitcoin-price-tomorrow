#!/usr/bin/env python3
"""Bitcoin Price Tomorrow: One Number, One Reason - make.fun program/v1 entry.

Writes one line of text to /output/entry.txt (or $MAKEFUN_OUTPUT_DIR/entry.txt
for local checks). Runs on Python 3.13, standard library only; no network.
The text is validated against the competition gate BEFORE anything is written:
a missing/blank text or a text over the character limit fails loudly
(a clear message and a non-zero exit) instead of leaving a bad file behind
a success exit code.
"""
import os
import re
import sys

TEXT = "$44,150. The $41,000 capitulation wick flushed leveraged longs and buyers defended that level twice, so a relief bounce toward $44,000 is the path of least resistance."
MAX_CHARS = 280
OUT_NAME = "entry.txt"
# The brief demands exactly one predicted price, up front, as a dollar
# amount. Catch a typo or a reformatted prediction before it is written.
PRICE_RE = re.compile(r"^\$(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)\.")
MIN_PLAUSIBLE_PRICE = 1_000
MAX_PLAUSIBLE_PRICE = 1_000_000


def main() -> int:
    text = TEXT
    if not text.strip():
        print("gate: text is empty or only whitespace", file=sys.stderr)
        return 1
    if len(text) > MAX_CHARS:
        print(
            f"gate: text is {len(text)} characters, over the {MAX_CHARS} limit",
            file=sys.stderr,
        )
        return 1
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:
        print(f"gate: text is not valid UTF-8: {exc}", file=sys.stderr)
        return 1
    match = PRICE_RE.match(text)
    if not match:
        print(
            "gate: text must start with one exact dollar price "
            "(e.g. $44,150.)",
            file=sys.stderr,
        )
        return 1
    price = float(match.group(1).replace(",", ""))
    if not MIN_PLAUSIBLE_PRICE <= price <= MAX_PLAUSIBLE_PRICE:
        print(f"gate: predicted price ${price:,.2f} is not plausible", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, OUT_NAME)
    # Write atomically: a crash or kill mid-write must never leave a
    # half-written entry.txt behind for the judge to read.
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text + "\n")
        f.flush()
        os.fsync(f.fileno())
    os.chmod(tmp_path, 0o644)
    os.replace(tmp_path, path)
    print(f"wrote {path} ({len(text)} characters)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
