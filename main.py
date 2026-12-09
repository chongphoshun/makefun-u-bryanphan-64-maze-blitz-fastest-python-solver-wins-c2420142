import os
import sys

# translate: '#' -> b'0', any other byte -> b'1'; int(..., 2) then holds
# column c at bit (C-1-c) within its row chunk -- symmetric, shifts work.
_TR = bytes(48 if i == 35 else 49 for i in range(256))


def solve_maze(rows, R, C):
    """rows: list of bytes, each of length C. Return min steps S->E or -1.

    Hybrid, chosen per maze by branching fraction (share of open cells
    with >= 3 open neighbours, via bit-parallel shifts of the open mask):
    - corridor-like mazes (fraction < 0.08: serpentine/spiral, very long
      answers) -> single-sided deque BFS over a wall-padded flat grid.
      A flat bitset BFS costs O(levels x grid bits) per level there, which
      blows the 0.75 s cap on 120x120 serpentines; the deque costs
      O(cells visited) instead.
    - everything else -> flat bitset bidirectional BFS (one Python int
      per side, bit r*W + (C-1-c) = cell (r, c), W = C+1 row stride; the
      extra bit per row is a guard bit that horizontal shifts fall into
      instead of wrapping to the next row, so no column masks are needed).
      Neighbours are (f<<1)|(f>>1)|(f<<W)|(f>>W), masked by open cells
      and unvisited cells. Expanding the side with the smaller depth
      keeps |ds-de| <= 1, so the first meeting gives the exact shortest
      distance (ds+de+1, pre-expansion depths).
    """
    W = C + 1
    openm = 0
    sr = sc = er = ec = -1
    for r in range(R):
        row = rows[r]
        openm |= int(row.translate(_TR), 2) << (r * W)
        j = row.find(83)  # 'S'
        if j >= 0:
            sr = r
            sc = j
        j = row.find(69)  # 'E'
        if j >= 0:
            er = r
            ec = j
    # branching fraction: cells with >= 3 open neighbours
    L = (openm >> 1) & openm
    Rr = (openm << 1) & openm
    U = (openm >> W) & openm
    D = (openm << W) & openm
    s3 = (L & Rr & U) | (L & Rr & D) | (L & U & D) | (Rr & U & D)
    if s3.bit_count() * 25 < openm.bit_count() * 2:  # frac < 0.08
        # corridor-like: deque BFS on wall-padded flat grid
        PW = C + 2
        grid = bytearray(b"#" * (PW * (R + 2)))
        for r in range(R):
            grid[(r + 1) * PW + 1:(r + 1) * PW + 1 + C] = rows[r]
        s = (sr + 1) * PW + 1 + sc
        e = (er + 1) * PW + 1 + ec
        seen = bytearray(PW * (R + 2))
        seen[s] = 1
        q = [s]
        append = q.append
        head = 0
        d = 0
        while head < len(q):
            d += 1
            end = len(q)
            while head < end:
                u = q[head]
                head += 1
                v = u - 1
                if not seen[v] and grid[v] != 35:
                    if v == e:
                        return d
                    seen[v] = 1
                    append(v)
                v = u + 1
                if not seen[v] and grid[v] != 35:
                    if v == e:
                        return d
                    seen[v] = 1
                    append(v)
                v = u - PW
                if not seen[v] and grid[v] != 35:
                    if v == e:
                        return d
                    seen[v] = 1
                    append(v)
                v = u + PW
                if not seen[v] and grid[v] != 35:
                    if v == e:
                        return d
                    seen[v] = 1
                    append(v)
        return -1
    sb = 1 << (sr * W + (C - 1 - sc))
    eb = 1 << (er * W + (C - 1 - ec))
    vs = sb
    ve = eb
    fs = sb
    fe = eb
    ds = de = 0
    while fs and fe:
        if ds <= de:
            y = ((fs << 1) | (fs >> 1) | (fs << W) | (fs >> W)) & openm & ~vs
            if y & ve:
                return ds + de + 1
            vs |= y
            fs = y
            ds += 1
        else:
            y = ((fe << 1) | (fe >> 1) | (fe << W) | (fe >> W)) & openm & ~ve
            if y & vs:
                return ds + de + 1
            ve |= y
            fe = y
            de += 1
    return -1


def main():
    argv = sys.argv[1:]
    if len(argv) == 2:
        in_path, out_path = argv
    else:
        names = os.listdir("/input")
        in_path = "/input/" + names[0]
        cid = names[0][:-3] if names[0].endswith(".in") else names[0]
        out_path = "/output/" + cid + ".out"
    with open(in_path, "rb") as f:
        data = f.read()
    lines = data.split(b"\n")
    # first line T; then per maze: "R C" + R rows. No blank lines in input.
    t = int(lines[0])
    idx = 1
    out = []
    for _ in range(t):
        sp = lines[idx].find(b" ")
        R = int(lines[idx][:sp])
        C = int(lines[idx][sp + 1:])
        idx += 1
        out.append(str(solve_maze(lines[idx:idx + R], R, C)))
        idx += R
    with open(out_path, "wb") as f:
        f.write("\n".join(out).encode())
        f.write(b"\n")


main()
