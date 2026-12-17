"""Futoshiki Blitz solver.

Contract: one batch file in, one answer file out; every puzzle has
exactly one solution, and the output is that solution's numbers in
input order, N lines of N space-separated integers per puzzle.

Reads the batch from the only file in $MAKEFUN_INPUT_DIR (fallback /input)
and writes the solved grids to $MAKEFUN_OUTPUT_DIR/<id>.out (fallback
/output), in input order. Standard input is not used when an input file
exists (grading closes it).

Mechanism (picked by objective multi-seed timing tournament over distinct
solver mechanisms on self-generated minimal-clue hard puzzles):
each cell's possible values are a bitmask (bit v-1 = value v). A work queue
propagates every domain shrink: a single value leaves its row and column,
and each inequality pushes the other cell's bound through empty cells
(larger >= min(smaller)+1, smaller <= max(larger)-1). On top of that,
hidden singles are deduced in rows/columns, but only units touched by a
domain shrink since the last scan are rescanned (dirty units). Search
branches on the cell with the fewest values left, ties broken by the
highest inequality degree, values ascending, copying the masks.
"""
import os

PC = [bin(i).count('1') for i in range(256)]
_cache = {}


def _tables(N):
    if N not in _cache:
        peers = []
        for r in range(N):
            for c in range(N):
                peers.append(tuple([r * N + j for j in range(N) if j != c] +
                                   [i * N + c for i in range(N) if i != r]))
        units = ([tuple(r * N + j for j in range(N)) for r in range(N)] +
                 [tuple(i * N + c for i in range(N)) for c in range(N)])
        cell_units = [(i // N, N + i % N) for i in range(N * N)]
        _cache[N] = (peers, units, cell_units)
    return _cache[N]


def solve(N, givens, ineq):
    peers, units, cell_units = _tables(N)
    M = N * N
    full = (1 << N) - 1
    dom = [full] * M
    lt = [[] for _ in range(M)]   # lt[a]: cells that must be > a
    gt = [[] for _ in range(M)]   # gt[b]: cells that must be < b
    active = bytearray(M)
    q0 = []
    for i, g in enumerate(givens):
        if g:
            dom[i] = 1 << (g - 1)
            active[i] = 1
            q0.append(i)
    for a, b in ineq:
        lt[a].append(b)
        gt[b].append(a)
        if not active[a]:
            active[a] = 1
            q0.append(a)
        if not active[b]:
            active[b] = 1
            q0.append(b)
    degree = [len(lt[i]) + len(gt[i]) for i in range(M)]
    # Scan branch candidates highest-degree first: the first 2-value cell
    # met is then the MRV cell with the highest degree, so we can stop.
    order = sorted(range(M), key=lambda i: -degree[i])
    inq = bytearray(M)
    pc = PC

    def propagate(dom, q, changed):
        for i in q:
            inq[i] = 1
        while q:
            i = q.pop()
            inq[i] = 0
            m = dom[i]
            if m & (m - 1) == 0:          # single value leaves row/column
                nmask = ~m
                for p in peers[i]:
                    if dom[p] & m:
                        nm = dom[p] & nmask
                        if not nm:
                            for x in q:
                                inq[x] = 0
                            return False
                        dom[p] = nm
                        changed.append(p)
                        if not inq[p]:
                            inq[p] = 1
                            q.append(p)
            if lt[i]:                      # larger >= min(i) + 1
                keep = ~((1 << (m & -m).bit_length()) - 1)
                for j in lt[i]:
                    if dom[j] & ~keep:
                        nm = dom[j] & keep
                        if not nm:
                            for x in q:
                                inq[x] = 0
                            return False
                        dom[j] = nm
                        changed.append(j)
                        if not inq[j]:
                            inq[j] = 1
                            q.append(j)
            if gt[i]:                      # smaller <= max(i) - 1
                keep = (1 << (m.bit_length() - 1)) - 1
                for j in gt[i]:
                    if dom[j] & ~keep:
                        nm = dom[j] & keep
                        if not nm:
                            for x in q:
                                inq[x] = 0
                            return False
                        dom[j] = nm
                        changed.append(j)
                        if not inq[j]:
                            inq[j] = 1
                            q.append(j)
        return True

    def dirty_units(changed):
        seen = bytearray(2 * N)
        dirty = []
        for i in changed:
            u, v = cell_units[i]
            if not seen[u]:
                seen[u] = 1
                dirty.append(u)
            if not seen[v]:
                seen[v] = 1
                dirty.append(v)
        return dirty

    def search(dom, dirty):
        while dirty:
            q = []
            for ui in dirty:
                unit = units[ui]
                once = 0
                twice = 0
                for i in unit:
                    m = dom[i]
                    twice |= once & m
                    once |= m
                if once != full:           # a value has no placement left
                    return None
                singles = once & ~twice    # values with exactly one placement
                while singles:
                    bit = singles & -singles
                    singles ^= bit
                    for i in unit:
                        if dom[i] & bit:
                            if dom[i] != bit:
                                dom[i] = bit
                                q.append(i)
                            break
            if not q:
                break
            changed = q[:]
            if not propagate(dom, q, changed):
                return None
            dirty = dirty_units(changed)
        best = -1
        bestc = 99
        bestd = -1
        for i in order:
            c = pc[dom[i]]
            if c > 1 and (c < bestc or (c == bestc and degree[i] > bestd)):
                bestc = c
                best = i
                bestd = degree[i]
                if c == 2:
                    break
        if best < 0:
            return dom
        m = dom[best]
        while m:
            bit = m & -m
            m ^= bit
            d2 = dom[:]
            d2[best] = bit
            changed = [best]
            if propagate(d2, [best], changed):
                r = search(d2, dirty_units(changed))
                if r is not None:
                    return r
        return None

    changed = []
    if not propagate(dom, q0, changed):
        return None
    r = search(dom, list(range(2 * N)))
    return [m.bit_length() for m in r] if r else None


def run(data):
    nums = list(map(int, data.split()))
    pos = 0
    t = nums[pos]
    pos += 1
    out = []
    for _ in range(t):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        givens = nums[pos:pos + n * n]
        pos += n * n
        ineq = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            ineq.append((r1 * n + c1, r2 * n + c2))
        sol = solve(n, givens, ineq)
        for r in range(n):
            out.append(' '.join(map(str, sol[r * n:(r + 1) * n])))
    return '\n'.join(out) + '\n'


def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR') or '/input'
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    name = None
    if os.path.isdir(in_dir):
        for entry in sorted(os.listdir(in_dir)):
            if entry.endswith('.in'):
                name = entry
                break
    if name is None:
        # Manual run only: grading always mounts /input/<id>.in.
        import sys
        sys.stdout.write(run(sys.stdin.buffer.read()))
        return
    with open(os.path.join(in_dir, name), 'rb') as f:
        data = f.read()
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + '.out'), 'w') as f:
        f.write(run(data))


if __name__ == '__main__':
    main()
