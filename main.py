"""Futoshiki Blitz: fastest inequality grid solver.

Contract (from RULES.txt): read the batch from the only file in
/input/<id>.in, write solved grids to /output/<id>.out. T puzzles,
each N (4..8) with K inequalities a < b; every row and column
holds 1..N once; each puzzle has a unique solution.

Method, per the kit's own warning that plain backtracking times
out: keep a bitmask domain per cell, propagate row/column
singletons plus inequality bounds through empty cells (a < b
caps a below b's maximum and floors b above a's minimum) to a
fixpoint, then branch on the smallest domain (MRV). Locally
tested on the public sample under the file-I/O contract.
"""

import os
import sys

sys.setrecursionlimit(10000)


def propagate(dom, n, peers, ineq):
    """Shrink domains in place; return False on contradiction."""
    changed = True
    while changed:
        changed = False
        # Row/column: a singleton value leaves every peer.
        for i in range(n * n):
            d = dom[i]
            if d == 0:
                return False
            if d & (d - 1) == 0:
                for j in peers[i]:
                    if dom[j] & d:
                        if dom[j] == d:
                            return False
                        dom[j] &= ~d
                        if dom[j] == 0:
                            return False
                        changed = True
        # Inequalities: carry bounds through empty cells.
        for a, b in ineq:
            da, db = dom[a], dom[b]
            max_b = db.bit_length() - 1  # highest value bit in b
            min_a = (da & -da).bit_length() - 1  # lowest value bit in a
            na = da & ((1 << max_b) - 1)  # a must stay below some b
            nb = db & ~((1 << (min_a + 1)) - 1)  # b above some a
            if na == 0 or nb == 0:
                return False
            if na != da:
                dom[a] = na
                changed = True
            if nb != db:
                dom[b] = nb
                changed = True
    return True


def solve_one(n, grid, ineq):
    full = (1 << (n + 1)) - 2  # bits 1..n
    dom = [full] * (n * n)
    for r in range(n):
        for c in range(n):
            v = grid[r][c]
            if v:
                dom[r * n + c] = 1 << v
    peers = []
    for r in range(n):
        for c in range(n):
            ps = [r * n + cc for cc in range(n) if cc != c]
            ps += [rr * n + c for rr in range(n) if rr != r]
            peers.append(ps)

    def search(dom):
        if not propagate(dom, n, peers, ineq):
            return None
        # Branch on the smallest remaining domain.
        best, best_size = -1, n + 1
        for i, d in enumerate(dom):
            size = d.bit_count()
            if 1 < size < best_size:
                best, best_size = i, size
                if size == 2:
                    break
        if best < 0:
            return dom
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            nxt = dom[:]
            nxt[best] = bit
            got = search(nxt)
            if got is not None:
                return got
        return None

    solved = search(dom)
    return [
        [solved[r * n + c].bit_length() - 1 for c in range(n)]
        for r in range(n)
    ]


def solve_batch(text):
    nums = iter(text.split())
    t = int(next(nums))
    out_lines = []
    for _ in range(t):
        n = int(next(nums))
        k = int(next(nums))
        grid = [[int(next(nums)) for _ in range(n)] for _ in range(n)]
        ineq = []
        for _ in range(k):
            r1, c1, r2, c2 = (int(next(nums)) for _ in range(4))
            ineq.append((r1 * n + c1, r2 * n + c2))
        for row in solve_one(n, grid, ineq):
            out_lines.append(" ".join(str(v) for v in row))
    return "\n".join(out_lines) + "\n"


def main():
    in_dir = "/input"
    if os.path.isdir(in_dir) and os.listdir(in_dir):
        name = sorted(os.listdir(in_dir))[0]
        with open(os.path.join(in_dir, name), encoding="utf-8") as fh:
            text = fh.read()
        os.makedirs("/output", exist_ok=True)
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        with open(os.path.join("/output", out_name), "w", encoding="utf-8") as fh:
            fh.write(solve_batch(text))
    else:
        # Hand-run fallback for the public sample check only.
        sys.stdout.write(solve_batch(sys.stdin.read()))


if __name__ == "__main__":
    main()
