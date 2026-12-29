from fractions import Fraction

t_seek_ms = Fraction(5)
rpm = Fraction(15000)
rev_per_sec = rpm / 60  # 250 rev/s
t_rev_ms = Fraction(1000) / rev_per_sec  # 4 ms
t_rot_ms = t_rev_ms / 2  # 2 ms

file_bytes = Fraction(4 * 10**3)         # 4 KB (SI)
xfer_bps = Fraction(4 * 10**6)           # 4 MB/s (SI)
t_xfer_ms = (file_bytes / xfer_bps) * 1000  # 1 ms

t_read_ms = t_seek_ms + t_rot_ms + t_xfer_ms
t_move_ms = 2 * t_read_ms

half_disk_bytes = Fraction(4 * 10**9)    # 4 GB (SI)
num_files = half_disk_bytes / file_bytes  # 10^6 files
total_sec = (num_files * t_move_ms) / 1000

assert t_rot_ms == 2
assert t_xfer_ms == 1
assert t_read_ms == 8
assert t_move_ms == 16
assert num_files == 1_000_000
assert total_sec == 16_000

# 圖上的數字要和答案一致
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools/site"))
from figure_blocks import blocks
figs = blocks(__file__.replace("_check.py", ".md"), "解答")
rows = figs[0][2]
text = " ".join(rows)
node = {r.split()[1]: r.split("|") for r in rows if r.startswith("n ")}
wide = lambda k: float(node[k][1].split(",")[2])
value = lambda k: float(node[k][2].split("/")[-1].split()[0].replace(",", ""))
assert [value(k) for k in "abcdef"] == [t_seek_ms, t_rot_ms, t_xfer_ms] * 2
assert all(wide(k) == 36 * value(k) for k in "abcdef") and sum(map(value, "abcdef")) == t_move_ms

print("OK os.storage.disk-1")
