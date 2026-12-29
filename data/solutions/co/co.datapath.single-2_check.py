from fractions import Fraction

mix = {
    "load": Fraction(26, 100),
    "store": Fraction(10, 100),
    "rtype": Fraction(49, 100),
    "br": Fraction(15, 100),
}
assert sum(mix.values()) == 1

cpi5 = mix["load"] * 5 + mix["store"] * 4 + mix["rtype"] * 4 + mix["br"] * 3
cpi6 = mix["load"] * 6 + mix["store"] * 5 + mix["rtype"] * 4 + mix["br"] * 3

f5 = Fraction(48, 10)  # GHz
f6 = Fraction(56, 10)  # GHz

t5_per_inst = cpi5 / f5
t6_per_inst = cpi6 / f6
speedup = t5_per_inst / t6_per_inst

assert cpi5 == Fraction(411, 100)
assert cpi6 == Fraction(447, 100)
assert speedup == Fraction(959, 894), f"Unexpected: {speedup}"
assert speedup > 1
assert abs(float(speedup) - 1.0727069351230425) < 1e-12

# 圖上的數字要和答案一致
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools/site"))
from figure_blocks import blocks
figs = blocks(__file__.replace("_check.py", ".md"), "解答")
rows = figs[0][2]
beats = {r.split("|")[0].strip(): len(r.split("|")[2].split()) for r in rows}
assert beats == {"load 舊": 5, "load 新": 6, "store 舊": 4, "store 新": 5, "R 型": 4, "分支": 3}

print("OK co.datapath.single-2")
