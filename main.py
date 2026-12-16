"""Minimum vertex cover size for a batch of graphs (exact, fast).

Reads the single case file in /input and writes one answer per graph to
/output/<id>.out.  A minimum vertex cover is the complement of a maximum
independent set, so each graph is solved as a maximum independent set over
vertex bitmasks:

* vertices of degree 0 or 1 in the remaining graph are always taken into
  the independent set (a leaf is never worse than its only neighbour),
  which also removes that neighbour;
* otherwise branch on a vertex of maximum remaining degree: take it
  (dropping it and its neighbours) or drop it;
* results for a remaining-vertex mask are memoised.

Dense or near-regular components (where leaf reductions never fire and
the branching tree grows) instead go to a Tomita-style maximum-clique
search on the complement graph, bounded by a greedy colouring of the
complement (each colour class is a clique of the original graph, so it
contributes at most one vertex to an independent set).
"""

import os


def max_independent(adj, full):
    memo = {}

    def solve(p):
        got = memo.get(p)
        if got is not None:
            return got
        start = p
        taken = 0
        while p:
            # One scan: apply a degree-0/1 reduction if one exists,
            # otherwise remember a maximum-degree vertex to branch on.
            branch_v = -1
            branch_deg = -1
            q = p
            reduced = False
            while q:
                lsb = q & -q
                v = lsb.bit_length() - 1
                q ^= lsb
                nbrs = adj[v] & p
                deg = nbrs.bit_count()
                if deg == 0:
                    taken += 1
                    p ^= lsb
                    reduced = True
                    break
                if deg == 1:
                    taken += 1
                    p &= ~(lsb | nbrs)
                    reduced = True
                    break
                if deg > branch_deg:
                    branch_deg = deg
                    branch_v = v
            if reduced:
                continue
            # No reduction: branch on the maximum-degree vertex.
            bit = 1 << branch_v
            take = 1 + solve(p & ~(bit | adj[branch_v]))
            drop = solve(p & ~bit)
            ans = taken + (take if take > drop else drop)
            memo[start] = ans
            return ans
        memo[start] = taken
        return taken

    return solve(full)


def max_independent_dense(adj, comp):
    """Maximum independent set of one component, as a maximum clique of
    the complement graph with a greedy-colouring bound (Tomita MCQ)."""
    verts = []
    q = comp
    while q:
        lsb = q & -q
        verts.append(lsb.bit_length() - 1)
        q ^= lsb
    # Complement adjacency within the component, as bitmasks.
    hadj = {v: comp & ~adj[v] & ~(1 << v) for v in verts}
    # Greedy clique incumbent under a few orderings.
    best = 0
    orders = (
        sorted(verts, key=lambda v: -hadj[v].bit_count()),
        sorted(verts, key=lambda v: (adj[v] & comp).bit_count()),
        verts,
    )
    for order in orders:
        cand = comp
        c = 0
        for v in order:
            if cand >> v & 1:
                c += 1
                cand &= hadj[v]
        if c > best:
            best = c

    def color_sort(p):
        # Greedy colouring of the complement: a colour class is a clique
        # of the original graph (each member adjacent to all earlier
        # members).  Returns vertices ordered by colour, colours 1-based
        # and non-decreasing, so colours[i] bounds any clique inside p[:i+1].
        classes = []
        colored = []
        for v in p:
            av = adj[v]
            for ci, cm in enumerate(classes):
                if not cm & ~av:
                    classes[ci] = cm | (1 << v)
                    colored.append((ci + 1, v))
                    break
            else:
                classes.append(1 << v)
                colored.append((len(classes), v))
        colored.sort()
        return [v for _, v in colored], [c for c, _ in colored]

    def expand(r, p, colors):
        nonlocal best
        for i in range(len(p) - 1, -1, -1):
            if r + colors[i] <= best:
                return
            v = p[i]
            hv = hadj[v]
            new_p = [u for u in p[:i] if hv >> u & 1]
            if new_p:
                np_, nc = color_sort(new_p)
                expand(r + 1, np_, nc)
            elif r + 1 > best:
                best = r + 1

    p0, c0 = color_sort(sorted(verts, key=lambda v: hadj[v].bit_count()))
    expand(0, p0, c0)
    return best


def cover_size(n, adj):
    if n == 0:
        return 0
    # Solve each connected component apart; isolated vertices are their
    # own component and contribute 0 to the cover.
    remaining = (1 << n) - 1
    cover = 0
    while remaining:
        lsb = remaining & -remaining
        comp = lsb
        frontier = lsb
        while frontier:
            nxt = 0
            f = frontier
            while f:
                b = f & -f
                nxt |= adj[b.bit_length() - 1]
                f ^= b
            frontier = nxt & remaining & ~comp
            comp |= frontier
        remaining &= ~comp
        if comp & (comp - 1):  # more than one vertex
            size = comp.bit_count()
            degs = []
            q = comp
            while q:
                lsb = q & -q
                degs.append((adj[lsb.bit_length() - 1] & comp).bit_count())
                q ^= lsb
            avg = sum(degs) / size
            if avg >= 12 or (avg >= 5 and max(degs) - min(degs) <= 2):
                cover += size - max_independent_dense(adj, comp)
            else:
                cover += size - max_independent(adj, comp)
    return cover


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = os.listdir(in_dir)
    name = names[0]
    with open(in_dir + "/" + name, "rb") as fh:
        data = list(map(int, fh.read().split()))
    out = []
    i = 1
    for _ in range(data[0]):
        n = data[i]
        m = data[i + 1]
        i += 2
        adj = [0] * n
        for _ in range(m):
            u = data[i]
            v = data[i + 1]
            i += 2
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        out.append(str(cover_size(n, adj)))
    stem = name[:-3] if name.endswith(".in") else name
    with open(out_dir + "/" + stem + ".out", "w") as fh:
        fh.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
