from fractions import Fraction

t_seek_avg = Fraction(5)           # 5 ms
t_seek_cluster = Fraction(500, 1000)  # 0.5 ms
t_rot = Fraction(10)               # 10 ms
t_xfer = Fraction(20, 1000)        # 0.02 ms
n_blocks = 100

t_scattered = n_blocks * (t_seek_avg + t_rot + t_xfer)
t_clustered = (t_seek_avg + t_rot + t_xfer) + (n_blocks - 1) * (t_seek_cluster + t_rot + t_xfer)

assert t_scattered == Fraction(1502)
assert t_clustered == Fraction(2113, 2)  # 1056.5 ms
assert float(t_clustered) == 1056.5

# 圖上的數字要和答案一致
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools/site"))
from figure_blocks import blocks
figs = blocks(__file__.replace("_check.py", ".md"), "解答")
rows = figs[0][2]
text = " ".join(rows)
node = {r.split()[1]: r.split("|") for r in rows if r.startswith("n ")}
wide = lambda k: float(node[k][1].split(",")[2])
assert [wide(k) / 17 for k in "abcd"] == [t_seek_avg, t_rot, t_seek_cluster, t_rot]
assert f"{float(t_seek_avg + t_rot + t_xfer)} ms" in text and f"{float(t_seek_cluster + t_rot + t_xfer)} ms" in text

print("OK os.storage.disk-2")
