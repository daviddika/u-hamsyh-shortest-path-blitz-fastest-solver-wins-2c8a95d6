# SPDX-License-Identifier: MIT
"""Shortest Path Blitz: fastest single-source shortest-path solver.

Reads one case and writes one answer per query: the exact minimum total
weight of a directed path from s to t, or -1 when t is unreachable.

Grading channel (kit competition.yaml wins over the listing brief): the
case is read from /input/<id>.in (the only file in /input) and answers
are written to /output/<id>.out. When /input holds no case file, the
program falls back to reading stdin and writing stdout, so it also
honours the listing brief's stdin/stdout channel.

Speed design (reference on the graders: 0.28-0.40 s wall per heavy test,
caps 1.65 s / 1.2 s / 0.6 s, Python start included):
  * one C-speed parse: data.split() + map(int, ...) over the whole input;
  * queries deduplicated by (source, target) pair, then grouped by
    source: one Dijkstra run per distinct source, never per query;
  * Dijkstra with a binary heap, exact Python ints (answers pass 2**53,
    so no floats anywhere), early exit the moment every target asked
    from that source is settled;
  * distance / visited state kept in two flat lists allocated once and
    reused across sources via a generation stamp, so many-source cases
    never pay an O(N) reset per source;
  * M == 0 fast path: only s == t can be answered 0, the rest are -1.
  * No floats, no network, no output beyond the answers file/stdout.
"""
import os
import sys
from heapq import heappush, heappop


def solve(data):
    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]
    q = nums[2]
    pos = 3

    # Edges first (input order), then queries.
    adj = [[] for _ in range(n)]
    for _ in range(m):
        u = nums[pos]
        v = nums[pos + 1]
        w = nums[pos + 2]
        pos += 3
        adj[u].append((v, w))

    # Deduplicate query pairs, keeping input order.
    pair_id = {}
    uniq_src = []
    uniq_tgt = []
    qid = [0] * q
    for i in range(q):
        s = nums[pos]
        t = nums[pos + 1]
        pos += 2
        key = (s, t)
        uid = pair_id.get(key)
        if uid is None:
            uid = len(uniq_src)
            pair_id[key] = uid
            uniq_src.append(s)
            uniq_tgt.append(t)
        qid[i] = uid

    ans = [-1] * len(uniq_src)
    if m == 0:
        # No edges: only s == t is reachable, at distance 0.
        for uid in range(len(uniq_src)):
            if uniq_src[uid] == uniq_tgt[uid]:
                ans[uid] = 0
    else:
        # Group unique pairs by source.
        by_src = {}
        for uid in range(len(uniq_src)):
            s = uniq_src[uid]
            lst = by_src.get(s)
            if lst is None:
                by_src[s] = [(uniq_tgt[uid], uid)]
            else:
                lst.append((uniq_tgt[uid], uid))

        dist = [0] * n
        seen = [0] * n
        mark = 0
        push = heappush
        pop = heappop
        for s, targets in by_src.items():
            mark += 1
            want = {}
            for t, uid in targets:
                want[t] = uid
            remaining = len(want)
            seen[s] = mark
            dist[s] = 0
            heap = [(0, s)]
            while heap and remaining:
                d, u = pop(heap)
                if seen[u] != mark or dist[u] != d:
                    continue
                uid = want.get(u)
                if uid is not None:
                    ans[uid] = d
                    remaining -= 1
                    if remaining == 0:
                        break
                for v, w in adj[u]:
                    nd = d + w
                    if seen[v] != mark or nd < dist[v]:
                        seen[v] = mark
                        dist[v] = nd
                        push(heap, (nd, v))

    out = "\n".join(str(ans[uid]) for uid in qid)
    return out + "\n"


def main():
    in_path = None
    out_path = None
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    for name in names:
        if name.endswith(".in"):
            in_path = "/input/" + name
            out_path = "/output/" + name[:-3] + ".out"
            break
    if in_path is not None:
        with open(in_path, "rb") as f:
            data = f.read()
        text = solve(data)
        os.makedirs("/output", exist_ok=True)
        with open(out_path, "wb") as f:
            f.write(text.encode())
    else:
        data = sys.stdin.buffer.read()
        sys.stdout.write(solve(data))


if __name__ == "__main__":
    main()
