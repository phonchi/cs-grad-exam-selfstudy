from fractions import Fraction

n_inst = 300
issue_width = 4
ideal_cycles = Fraction(n_inst, issue_width)

stall_dep = Fraction(30, 100) * n_inst * 1
stall_load = Fraction(10, 100) * n_inst * 2
stall_br = Fraction(20, 100) * n_inst * 3
total_stalls = stall_dep + stall_load + stall_br

total_cycles = ideal_cycles + total_stalls
ipc = Fraction(n_inst, total_cycles)

# Cross-check via CPI
cpi_total = Fraction(1, issue_width) + Fraction(30, 100) * 1 + Fraction(10, 100) * 2 + Fraction(20, 100) * 3
assert cpi_total == Fraction(27, 20)  # 1.35
assert total_cycles == 405
assert ipc == Fraction(20, 27) and ipc == 1 / cpi_total

# 圖上的數字要和答案一致
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools/site"))
from figure_blocks import blocks
figs = blocks(__file__.replace("_check.py", ".md"), "解答")
rows = figs[0][2]
text = " ".join(rows)
node = {r.split()[1]: r.split("|") for r in rows if r.startswith("n ")}
wide = lambda k: float(node[k][1].split(",")[2])
value = lambda k: float(node[k][2].split("/")[-1].split()[0].replace(",", ""))
assert [value(k) for k in "abcd"] == [ideal_cycles, stall_dep, stall_load, stall_br]
assert all(abs(wide(k) - .8 * value(k)) < 1e-9 for k in "abcd") and f"共 {total_stalls}" in text

print("OK co.datapath.ilp-1")
