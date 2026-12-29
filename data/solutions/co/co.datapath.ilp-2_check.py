# Verify minimum clock cycles via exact resource-constrained DAG scheduling
# (1 MUL and 1 ADD per cycle, latency 1 cycle each)

def min_cycles_schedule(ops):
    """
    ops: dict[name -> (op_type, deps_tuple)] where op_type in {'MUL', 'ADD'}
    Returns minimum makespan using BFS/DP over completed operation bitmasks.
    For structured verification here we test both phases cleanly.
    """
    names = list(ops.keys())
    idx = {name: i for i, name in enumerate(names)}
    n = len(names)
    dep_mask = [0] * n
    op_type = [ops[name][0] for name in names]
    for i, name in enumerate(names):
        m = 0
        for d in ops[name][1]:
            m |= 1 << idx[d]
        dep_mask[i] = m

    full = (1 << n) - 1
    visited = {0}
    frontier = [0]
    cycles = 0
    while frontier:
        if full in visited:
            return cycles
        cycles += 1
        next_frontier = []
        for state in frontier:
            ready_mul = [i for i in range(n) if not (state & (1 << i)) and op_type[i] == "MUL" and (state & dep_mask[i]) == dep_mask[i]]
            ready_add = [i for i in range(n) if not (state & (1 << i)) and op_type[i] == "ADD" and (state & dep_mask[i]) == dep_mask[i]]
            mul_choices = [None] + ready_mul
            add_choices = [None] + ready_add
            for m in mul_choices:
                for a in add_choices:
                    if m is None and a is None:
                        continue
                    ns = state
                    if m is not None:
                        ns |= 1 << m
                    if a is not None:
                        ns |= 1 << a
                    if ns not in visited:
                        visited.add(ns)
                        next_frontier.append(ns)
        frontier = next_frontier
    raise RuntimeError("Unreachable")


# Phase 1: z = sum_{i=1..16} a_i*w_i + b
# Lower bound: 16 MULs require >= 16 cycles, and last ADD uses last MUL -> >= 17 cycles.
# Simulate explicit schedule for Phase 1:
mul_done = {}
add_done = {}
for c in range(1, 17):
    mul_done[f"p{c}"] = c
for c in range(2, 18):
    k = c - 1
    # s_k = (b if k==1 else s_{k-1}) + p_k
    assert mul_done[f"p{k}"] < c
    if k > 1:
        assert add_done[f"s{k-1}"] < c
    add_done[f"s{k}"] = c
phase1_cycles = add_done["s16"]
assert phase1_cycles == 17

# Phase 2A: Horner's method Y = D + z * (E + F * z)
horner_ops = {
    "t1": ("MUL", ()),          # F * z
    "t2": ("ADD", ("t1",)),     # E + t1
    "t3": ("MUL", ("t2",)),     # z * t2
    "Y":  ("ADD", ("t3",)),     # D + t3
}
p2_horner = min_cycles_schedule(horner_ops)
assert p2_horner == 4

# Phase 2B: Direct form Y = (D + E*z) + (F*z)*z
direct1_ops = {
    "u1": ("MUL", ()),          # E * z
    "u2": ("MUL", ()),          # F * z
    "u3": ("MUL", ("u2",)),     # (F*z) * z
    "v1": ("ADD", ("u1",)),     # D + E*z
    "Y":  ("ADD", ("v1", "u3")),
}
p2_direct1 = min_cycles_schedule(direct1_ops)
assert p2_direct1 == 4

# Phase 2C: Direct form Y = D + (E*z + F*(z*z))
direct2_ops = {
    "u1": ("MUL", ()),          # E * z
    "z2": ("MUL", ()),          # z * z
    "u3": ("MUL", ("z2",)),     # F * z^2
    "v1": ("ADD", ("u1", "u3")),
    "Y":  ("ADD", ("v1",)),
}
p2_direct2 = min_cycles_schedule(direct2_ops)
assert p2_direct2 == 5

total_min_cycles = phase1_cycles + min(p2_horner, p2_direct1, p2_direct2)
assert total_min_cycles == 21, f"Unexpected: {total_min_cycles}"

# 圖上的數字要和答案一致
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools/site"))
from figure_blocks import blocks
figs = blocks(__file__.replace("_check.py", ".md"), "解答")
rows = figs[0][2]
cells = lambda row: [c.strip() for c in row.split("|")[1].split(",")]
cols = [c.strip() for c in figs[0][1]["cols"].split(",")]
mul, add = (dict(zip(cols, cells(r))) for r in rows)
assert add[str(phase1_cycles)] == "z*" and add[str(total_min_cycles)] == "Y*" and cols[-1] == str(total_min_cycles)
assert mul["16"] == "p16" and add["16"] == "s15"
assert [mul["18"], add["19"], mul["20"]] == ["t1", "t2", "t3"]

print("OK co.datapath.ilp-2")
