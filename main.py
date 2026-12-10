#!/usr/bin/env python3
"""Exact 0/1 knapsack solver, standard library only.

Input: T, then per case N W and N lines of weight value.
Output: one line per case, the maximum total value within capacity W.

Method picked per case by size:
- meet-in-the-middle for N <= 36,
- capacity DP when N * W is small enough,
- density-sorted branch and bound with a fractional-knapsack bound otherwise.
"""
import sys
from bisect import bisect_right


def solve_mitm(items, W):
    n = len(items)
    half = n // 2
    left, right = items[:half], items[half:]

    def subsets(part):
        out = [(0, 0)]
        for w, v in part:
            out += [(sw + w, sv + v) for sw, sv in out if sw + w <= W]
        return out

    r = subsets(right)
    r.sort()
    # keep Pareto frontier: increasing weight, strictly increasing value
    frontier_w, frontier_v = [], []
    best = -1
    for w, v in r:
        if v > best:
            frontier_w.append(w)
            frontier_v.append(v)
            best = v
    ans = 0
    for w, v in subsets(left):
        i = bisect_right(frontier_w, W - w) - 1
        if i >= 0 and v + frontier_v[i] > ans:
            ans = v + frontier_v[i]
    return ans


def solve_dp(items, W):
    dp = [0] * (W + 1)
    for w, v in items:
        if w > W:
            continue
        row = dp
        for cap in range(W, w - 1, -1):
            nv = row[cap - w] + v
            if nv > row[cap]:
                row[cap] = nv
    return dp[W]


def solve_bnb(items, W):
    # sort by value density, descending
    items = sorted(items, key=lambda x: x[1] / x[0] if x[0] else float('inf'),
                   reverse=True)
    n = len(items)
    ws = [w for w, _ in items]
    vs = [v for _, v in items]
    # suffix fractional bound helper: prefix sums for binary search fill
    best = 0
    # greedy incumbent
    cap, val = W, 0
    for w, v in items:
        if w <= cap:
            cap -= w
            val += v
    best = val

    def bound(i, cap, val):
        # fractional fill from i
        b = val
        while i < n and ws[i] <= cap:
            cap -= ws[i]
            b += vs[i]
            i += 1
        if i < n and ws[i] > 0:
            b += vs[i] * cap / ws[i]
        return b

    stack = [(0, W, 0)]
    while stack:
        i, cap, val = stack.pop()
        if val > best:
            best = val
        if i >= n:
            continue
        if bound(i, cap, val) <= best:
            continue
        # branch: skip, then take (take explored first via stack order)
        stack.append((i + 1, cap, val))
        if ws[i] <= cap:
            stack.append((i + 1, cap - ws[i], val + vs[i]))
    return best


def solve(items, W):
    items = [(w, v) for w, v in items if w <= W and v > 0]
    if not items or W <= 0:
        # zero-weight positive-value items were filtered by w<=W; handle w=0
        return sum(v for w, v in items if w == 0)
    zero = sum(v for w, v in items if w == 0)
    items = [(w, v) for w, v in items if w > 0]
    if not items:
        return zero
    n = len(items)
    if n <= 36:
        return zero + solve_mitm(items, W)
    if W <= 2_000_000 and n * W <= 10_000_000:
        return zero + solve_dp(items, W)
    return zero + solve_bnb(items, W)


def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    it = iter(data)
    t = next(it)
    out = []
    for _ in range(t):
        n = next(it)
        W = next(it)
        items = [(next(it), next(it)) for _ in range(n)]
        out.append(str(solve(items, W)))
    sys.stdout.write('\n'.join(out) + '\n')


if __name__ == '__main__':
    main()
