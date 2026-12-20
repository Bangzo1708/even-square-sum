#!/usr/bin/env python3
"""First-to-Pass Even-Square Sum entry.

Reads one line of space-separated decimal integers and writes the sum of
the squares of the even ones (negative evens count, zero adds nothing,
odd integers are ignored), as an exact decimal integer.

Grader I/O contract: the test line lives in /input/<id>.in (the only file
there) and the answer must land in /output/<id>.out.  Local grade runs
may instead hand over directories through MAKEFUN_INPUT_DIR and
MAKEFUN_OUTPUT_DIR, so those variables win when set.  When no input file
is present at all (plain local run), fall back to stdin/stdout so the
program can be exercised by hand.
"""

import os
import sys

# Tokens may carry up to 1,000 digits and the answer up to about 2,006
# digits.  Python's default int<->str limit (4,300) already covers both,
# but raise it anyway so a boundary case can never trip the conversion.
if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(100_000)


def even_square_sum(data: bytes) -> int:
    """Sum of squares of the even integers in a whitespace-split line.

    Working on bytes keeps parsing cheap: bytes.split() tokenises the
    whole line in C, and the parity of a decimal integer is the parity
    of its last digit, which for an ASCII digit byte is simply the low
    bit of that byte ('0' is 48, even).  Odd tokens -- including huge
    ones with up to 1,000 digits -- are therefore rejected without ever
    converting them to int.  Only even tokens go through int(), whose
    exact big-integer arithmetic keeps squares of 1,000-digit values
    precise (no float anywhere).
    """
    total = 0
    # Squares of long tokens are worth memoising: converting and
    # squaring a several-hundred-digit integer is the only expensive
    # step here, and inputs may repeat the same large value thousands
    # of times.  Short tokens are cheaper to recompute than to look
    # up, so they bypass the cache (which also bounds its size: at
    # most one entry per distinct long token in a 5 MB line).
    long_squares = {}
    for token in data.split():
        if token[-1] & 1:
            continue  # last digit odd -> the integer is odd, skip it
        if token == b"0":
            continue  # zero is even but contributes nothing
        if len(token) > 18:
            square = long_squares.get(token)
            if square is None:
                value = int(token)
                square = value * value
                long_squares[token] = square
            total += square
        else:
            value = int(token)
            total += value * value
    return total


def find_input_file(input_dir: str):
    """Return the path of the single .in file in input_dir, or None."""
    try:
        names = os.listdir(input_dir)
    except OSError:
        return None
    candidates = sorted(name for name in names if name.endswith(".in"))
    if not candidates:
        return None
    return os.path.join(input_dir, candidates[0])


def main() -> int:
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"

    input_path = find_input_file(input_dir)
    if input_path is None:
        # No grader files: local fallback, stdin -> stdout.
        data = sys.stdin.buffer.read()
        answer = even_square_sum(data)
        sys.stdout.write(str(answer) + "\n")
        return 0

    with open(input_path, "rb") as handle:
        data = handle.read()

    answer = even_square_sum(data)

    # The output directory may not exist yet; create it if needed, but
    # never remove or chmod it (in the grader it is a mounted volume
    # owned by another user).
    os.makedirs(output_dir, exist_ok=True)
    stem = os.path.basename(input_path)[: -len(".in")]
    output_path = os.path.join(output_dir, stem + ".out")
    with open(output_path, "wb") as handle:
        handle.write(str(answer).encode("ascii") + b"\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
