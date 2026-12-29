from fractions import Fraction

cpi_a = Fraction(1, 1)
cpi_b = Fraction(1, 1) + Fraction(40, 100) * 1
freq_ratio_b_over_a = Fraction(105, 100)

# T_B / T_A = (cpi_b / freq_b) / (cpi_a / freq_a) = (cpi_b / cpi_a) / (freq_b / freq_a)
speedup_a_over_b = (cpi_b / cpi_a) / freq_ratio_b_over_a

assert cpi_b == Fraction(7, 5)
assert speedup_a_over_b == Fraction(4, 3), f"Unexpected: {speedup_a_over_b}"
assert speedup_a_over_b > 1  # Machine A is faster

# 圖上的數字要和答案一致
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools/site"))
from figure_blocks import blocks
figs = blocks(__file__.replace("_check.py", ".md"), "解答")
rows = figs[0][2]
lines = [(int(r.split("|")[1]), r.split("|")[2].split()) for r in rows]
use = [s + i for s, st in lines[:1] for i, k in enumerate(st) if k == "MEM"] + [s + i for s, st in lines for i, k in enumerate(st) if k == "IF"]
assert len(set(use)) == len(use)  # load 的 MEM 與任何一條的 IF 不同拍
assert sum(st.count("-") for _, st in lines) == 1

print("OK co.datapath.pipeline-1")
