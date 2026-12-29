import sympy as sp

N, A, C, M = sp.symbols("N A C M", positive=True)
br_frac = sp.Rational(20, 100)
penalty = 6 - 1  # branch resolved at 6th stage -> 5 wasted instructions

w_high = (br_frac * N * C) * M * penalty
w_low = (br_frac * N * (1 - C)) * penalty
total = sp.simplify(N + w_high + w_low)

expected = N * (2 - C * (1 - M))
assert sp.simplify(total - expected) == 0, f"Unexpected: {total}"
# Sanity checks at boundaries:
# C = 0 (pure dual path): 2N
assert total.subs(C, 0) == 2 * N
# C = 1, M = 0 (always high confidence, zero error): N
assert total.subs({C: 1, M: 0}) == N
# C = 1, M = 1 - A (always branch predictor with accuracy A): (2 - A) * N
assert sp.simplify(total.subs({C: 1, M: 1 - A}) - (2 - A) * N) == 0

# 圖上的數字要和答案一致
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools/site"))
from figure_blocks import blocks
figs = blocks(__file__.replace("_check.py", ".md"), "解答")
rows = figs[0][2]
wrong = [r.split("|") for r in rows if r.startswith("錯")]
assert len(wrong) == penalty
assert all(int(s) + stages.split().index("x") == 7 for _, s, stages in wrong)  # 第 6 拍末解析，第 7 拍一起沖掉

print("OK co.datapath.branch-1")
