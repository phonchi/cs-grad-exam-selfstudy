from fractions import Fraction

f = Fraction(30, 100)
s_fp = Fraction(5, 1)
speedup = Fraction(1, 1) / ((1 - f) + f / s_fp)

assert speedup == Fraction(25, 19), f"Unexpected: {speedup}"
assert abs(float(speedup) - 1.3157894736842106) < 1e-12

# 圖上的數字要和答案一致
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools/site"))
from figure_blocks import blocks
figs = blocks(__file__.replace("_check.py", ".md"), "解答")
rows = figs[0][2]
text = " ".join(rows)
node = {r.split()[1]: r.split("|") for r in rows if r.startswith("n ")}
value = lambda k: float(node[k][2].split("/")[-1].split()[0].replace(",", ""))
assert value("a") == value("c") == 100 * (1 - f) and value("b") == 100 * f and value("d") == 100 * f / s_fp
assert Fraction(100, int(value("c") + value("d"))) == speedup and "共 76" in text

print("OK co.perf.metrics-2")
