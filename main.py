#!/usr/bin/env python3
"""0/1 Knapsack Blitz — exact solver that picks the fastest method per case.

Reads one batch from /input/<id>.in, writes answers to /output/<id>.out.
Per case (items filtered to weight <= W):
  - every usable item fits -> sum of values
  - n <= 30 -> meet in the middle
  - n * W <= 2,000,000 -> DP over capacity
  - n * total value <= 2,000,000 -> DP over value
  - otherwise -> Pareto-frontier DP (non-dominated weight/value pairs)
Standard library only, deterministic, no network.
"""

import bisect
import os


def solve_case(items, W):
    usable = [(w, v) for w, v in items if w <= W]
    if not usable:
        return 0
    total_w = sum(w for w, _ in usable)
    if total_w <= W:
        return sum(v for _, v in usable)
    n = len(usable)
    total_v = sum(v for _, v in usable)
    if n <= 30:
        return meet_in_the_middle(usable, W)
    if n * W <= 2_000_000:
        return dp_capacity(usable, W)
    if n * total_v <= 2_000_000:
        return dp_value(usable, W, total_v)
    return pareto(usable, W)


def meet_in_the_middle(items, W):
    half = len(items) // 2
    left = enum_subsets(items[:half], W)
    right = enum_subsets(items[half:], W)
    right.sort()
    best_w = []
    best_v = []
    top = -1
    for w, v in right:
        if v > top:
            top = v
            best_w.append(w)
            best_v.append(v)
    ans = 0
    for w, v in left:
        if w > W:
            continue
        i = bisect.bisect_right(best_w, W - w) - 1
        if i >= 0:
            ans = max(ans, v + best_v[i])
    return ans


def enum_subsets(items, W):
    out = [(0, 0)]
    for w, v in items:
        out += [(pw + w, pv + v) for pw, pv in out if pw + w <= W]
    return out


def dp_capacity(items, W):
    dp = [0] * (W + 1)
    d = dp  # local alias: the inner loop is the hot path
    for w, v in items:
        for cap in range(W, w - 1, -1):
            nv = d[cap - w] + v
            if nv > d[cap]:
                d[cap] = nv
    return d[W]


def dp_value(items, W, total_v):
    inf = float("inf")
    dp = [inf] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        if v == 0:
            continue
        for val in range(total_v, v - 1, -1):
            nw = dp[val - v] + w
            if nw < dp[val]:
                dp[val] = nw
    for val in range(total_v, -1, -1):
        if dp[val] <= W:
            return val
    return 0


def pareto(items, W):
    pairs = [(0, 0)]
    for w, v in items:
        cand = [(pw + w, pv + v) for pw, pv in pairs if pw + w <= W]
        merged = sorted(pairs + cand)
        pruned = []
        top = -1
        for pw, pv in merged:
            if pv > top:
                top = pv
                pruned.append((pw, pv))
        pairs = pruned
    return pairs[-1][1] if pairs else 0


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return []
    t = nums[0]
    idx = 1
    answers = []
    for _ in range(t):
        n = nums[idx]
        W = nums[idx + 1]
        idx += 2
        items = []
        for _ in range(n):
            items.append((nums[idx], nums[idx + 1]))
            idx += 2
        answers.append(solve_case(items, W))
    return answers


def main():
    in_dir = "/input"
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "r", encoding="utf-8") as f:
        data = f.read()
    answers = solve(data)
    out_id = name[:-3] if name.endswith(".in") else name
    os.makedirs("/output", exist_ok=True)
    with open(os.path.join("/output", out_id + ".out"), "w", encoding="utf-8") as f:
        f.write("\n".join(str(a) for a in answers) + "\n")


if __name__ == "__main__":
    main()
