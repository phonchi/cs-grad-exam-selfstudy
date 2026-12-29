from fractions import Fraction

t_tlb = 30
t_mem = 90
hit_rate = Fraction(70, 100)

t_hit = t_tlb + t_mem
t_miss = t_tlb + 2 * t_mem
emat = hit_rate * t_hit + (1 - hit_rate) * t_miss

assert t_hit == 120
assert t_miss == 210
assert emat == 147, f"Unexpected: {emat}"

# 圖上的數字要和答案一致
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools/site"))
from figure_blocks import blocks
figs = blocks(__file__.replace("_check.py", ".md"), "解答")
rows = figs[0][2]
text = " ".join(rows)
node = {r.split()[1]: r.split("|") for r in rows if r.startswith("n ")}
value = lambda k: float(node[k][2].split("/")[-1].split()[0].replace(",", ""))
assert value("a") + value("b") == t_hit and value("c") + value("d") + value("e") == t_miss
assert f"共 {t_hit}" in text and f"共 {t_miss}" in text and "70%" in text and "30%" in text

print("OK co.memory.translation-2")
