"""Exact 4-directional shortest path for batches of grid mazes, bit-parallel.

The grid of each maze is packed into one Python integer with a sentinel ring of
wall bits around it, so a BFS level is four shifts and three masks done by the
interpreter's own big-integer arithmetic instead of one Python step per cell.
"""

import os
import sys

IN_DIR = "/input"
OUT_DIR = "/output"

# '.' 'S' 'E' are open cells; '#' is a wall; anything else (a stray CR) is a wall.
_OPEN = bytes.maketrans(b".SE#", b"1110")


def solve(grid, rows, cols):
    """Least number of 4-directional steps from 'S' to 'E', or -1."""
    width = cols + 2
    parts = ["0" * width]
    start = -1
    end = -1
    for r in range(rows):
        raw = grid[r]
        parts.append("0" + raw.translate(_OPEN).decode() + "0")
        if start < 0:
            c = raw.find(b"S")
            if c >= 0:
                start = (r + 1) * width + c + 1
        if end < 0:
            c = raw.find(b"E")
            if c >= 0:
                end = (r + 1) * width + c + 1
    parts.append("0" * width)
    packed = "".join(parts)
    if start < 0 or end < 0:
        return -1

    total = len(packed)
    mask = int(packed, 2)
    start_bit = 1 << (total - 1 - start)
    end_bit = 1 << (total - 1 - end)
    if start_bit == end_bit:
        return 0

    seen_a = start_bit
    seen_b = end_bit
    fa = start_bit
    fb = end_bit
    da = 0
    db = 0
    while True:
        ra = ((fa << 1) | (fa >> 1) | (fa << width) | (fa >> width)) & mask & ~seen_a
        if not ra:
            return -1
        da += 1
        if ra & fb:
            return da + db
        seen_a |= ra
        fa = ra
        rb = ((fb << 1) | (fb >> 1) | (fb << width) | (fb >> width)) & mask & ~seen_b
        if not rb:
            return -1
        db += 1
        if rb & fa:
            return da + db
        seen_b |= rb
        fb = rb


def parse(blob):
    lines = [ln.rstrip(b"\r") for ln in blob.split(b"\n")]
    n = len(lines)
    i = 0
    while i < n and not lines[i].strip():
        i += 1
    if i >= n:
        return []
    count = int(lines[i])
    i += 1
    answers = []
    for _ in range(count):
        while i < n and not lines[i].strip():
            i += 1
        if i >= n:
            break
        head = lines[i].split()
        i += 1
        rows = int(head[0])
        cols = int(head[1])
        grid = []
        while len(grid) < rows and i < n:
            line = lines[i]
            i += 1
            if not line.strip():
                continue
            grid.append(line)
        answers.append(solve(grid, rows, cols))
    return answers


def main():
    try:
        names = sorted(os.listdir(IN_DIR))
    except OSError:
        return
    for name in names:
        if not name.endswith(".in"):
            continue
        with open(os.path.join(IN_DIR, name), "rb") as handle:
            blob = handle.read()
        answers = parse(blob)
        out = os.path.join(OUT_DIR, name[:-3] + ".out")
        with open(out, "w") as handle:
            handle.write("\n".join(str(a) for a in answers))
            handle.write("\n")


if __name__ == "__main__":
    main()
    sys.exit(0)
