"""Minimum spanning tree solver (Kruskal) for make.fun's MST Blitz bounty.

Reads one graph from /input/<id>.in and writes the MST total weight (or -1
when the graph is disconnected) to /output/<id>.out. Standard input is
closed and standard output is not read, so this program only uses the files.

Speed notes (the whole game here is wall/CPU time on up to 50,000 vertices
and 100,000 edges, weights up to 2**62 - 1, answers past 2**63):

* Parsing is `list(map(int, data.split()))` -- the bytes split and the int
  conversions both run in C.
* Each edge is packed into one integer key, ``(w << 34) | (u << 17) | v``
  (vertices fit in 17 bits), so the sort orders by weight first and runs on
  plain ints instead of tuples -- measurably faster than sorting tuples.
* Union-find keeps the set size as a negative number in the parent array
  itself (``parent[root] == -size``), so a find is one list and path
  halving is done inline, with the weight decoded only when the edge
  actually joins two components.
* Everything is exact Python integers: no floats anywhere, so weights and
  totals keep all 62+ bits.
"""

import os

# The grader mounts the case under /input and takes the answer from /output
# in its containers, and under the local process driver it hands the same
# directories through these variables instead (its own null entry reads them
# the same way), so honour the variables with the mount paths as fallback.
INPUT_DIR = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def main():
    names = os.listdir(INPUT_DIR)
    name = None
    for candidate in names:
        if candidate.endswith(".in"):
            name = candidate
            break
    if name is None:
        name = names[0]
    with open(INPUT_DIR + "/" + name, "rb") as f:
        data = f.read()

    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]

    if n == 1:
        answer = 0
    elif m < n - 1:
        # Fewer edges than a spanning tree needs: cannot be connected.
        answer = -1
    else:
        # Pack (weight, u, v) into one int so the sort is on plain ints.
        keys = [
            (w << 34) | (u << 17) | v
            for w, u, v in zip(nums[4::3], nums[2::3], nums[3::3])
        ]
        keys.sort()

        # Union-find: parent[x] < 0 means x is a root holding -size.
        parent = [-1] * n
        total = 0
        taken = 0
        need = n - 1
        for k in keys:
            u = (k >> 17) & 131071
            v = k & 131071
            if u == v:
                continue  # loop: never part of a tree
            pu = u
            while parent[pu] >= 0:
                grand = parent[parent[pu]]
                if grand >= 0:
                    parent[pu] = grand
                pu = parent[pu]
            pv = v
            while parent[pv] >= 0:
                grand = parent[parent[pv]]
                if grand >= 0:
                    parent[pv] = grand
                pv = parent[pv]
            if pu != pv:
                if parent[pu] > parent[pv]:
                    pu, pv = pv, pu
                parent[pu] += parent[pv]
                parent[pv] = pu
                total += k >> 34
                taken += 1
                if taken == need:
                    break
        answer = total if taken == need else -1

    is_in = name.endswith(".in")
    out_name = name[:-3] + ".out" if is_in else name + ".out"
    with open(OUTPUT_DIR + "/" + out_name, "wb") as f:
        f.write(str(answer).encode() + b"\n")


if __name__ == "__main__":
    main()
