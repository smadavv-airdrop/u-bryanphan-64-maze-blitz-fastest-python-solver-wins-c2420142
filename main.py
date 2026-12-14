"""Exact 4-directional shortest path for batches of grid mazes, bit-parallel.

Each maze is packed into one Python integer with a ring of wall bits around it,
so a BFS level is four shifts and three masks evaluated by the interpreter's own
big-integer arithmetic instead of one Python step per cell. Two fronts grow from
'S' and 'E' and meet in the middle, which halves the number of levels.

The run contract is a file in and a file out: the batch is read from
/input/<id>.in and the answers are written to /output/<id>.out. The harness also
exports the two mount points as MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR, which is
what a run outside the pinned container sees, so both are honoured.
"""

import os

IN_DIR = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"

# '.' 'S' 'E' are open cells, '#' a wall; anything else (a stray CR) is a wall.
_OPEN = bytes.maketrans(b".SE#", b"1110")
_BLANK = b"\n\r\t "


def solve(rows, cols, cells, start, end):
    """Least number of 4-directional steps from 'S' to 'E', or -1."""
    width = cols + 2
    ring = b"0" * width
    parts = [ring]
    for raw in cells:
        parts.append(b"0" + raw.translate(_OPEN) + b"0")
    parts.append(ring)
    packed = b"".join(parts)
    total = len(packed)
    start_bit = 1 << (total - 1 - ((start[0] + 1) * width + start[1] + 1))
    end_bit = 1 << (total - 1 - ((end[0] + 1) * width + end[1] + 1))
    mask = int(packed, 2) | start_bit | end_bit
    # free_a / free_b are the cells each front has not reached yet; a level is
    # one masked shift set instead of a shift, a mask and a negated seen set.
    free_a = mask
    free_b = mask

    fa = start_bit
    fb = end_bit
    da = 0
    db = 0
    up = width
    while True:
        ra = (((fa << 1) | (fa >> 1)) | ((fa << up) | (fa >> width))) & free_a
        if not ra:
            return -1
        da += 1
        if ra & fb:
            return da + db
        free_a ^= ra
        fa = ra
        rb = (((fb << 1) | (fb >> 1)) | ((fb << up) | (fb >> width))) & free_b
        if not rb:
            return -1
        db += 1
        if rb & fa:
            return da + db
        free_b ^= rb
        fb = rb


def parse(blob):
    """Answers for one batch, in the order the mazes appear."""
    lines = blob.split(b"\n")
    n = len(lines)
    i = 0
    while i < n and not lines[i].strip(_BLANK):
        i += 1
    if i >= n:
        return []
    answers = []
    try:
        count = int(lines[i])
    except ValueError:
        return []
    i += 1
    for _ in range(count):
        while i < n and not lines[i].strip(_BLANK):
            i += 1
        if i >= n:
            break
        head = lines[i].split()
        i += 1
        rows = int(head[0])
        cols = int(head[1])
        cells = []
        start = None
        end = None
        while len(cells) < rows and i < n:
            line = lines[i]
            i += 1
            if not line.strip(_BLANK):
                continue
            if start is None:
                c = line.find(b"S")
                if c >= 0:
                    start = (len(cells), c)
            if end is None:
                c = line.find(b"E")
                if c >= 0:
                    end = (len(cells), c)
            cells.append(line)
        if start is None or end is None:
            answers.append(-1)
        else:
            answers.append(solve(rows, cols, cells, start, end))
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
        with open(os.path.join(OUT_DIR, name[:-3] + ".out"), "wb") as handle:
            handle.write(b"\n".join(b"%d" % a for a in answers) + b"\n")


if __name__ == "__main__":
    main()
