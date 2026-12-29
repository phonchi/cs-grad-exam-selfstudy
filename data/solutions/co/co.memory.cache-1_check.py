addr_bits = 32
cache_bytes = 4 * 1024
line_bytes = 16

num_lines = cache_bytes // line_bytes
offset_bits = line_bytes.bit_length() - 1
index_bits = num_lines.bit_length() - 1
tag_bits = addr_bits - index_bits - offset_bits
tag_array_bits = num_lines * tag_bits

assert num_lines == 256
assert offset_bits == 4
assert index_bits == 8
assert tag_bits == 20
assert tag_array_bits == 5120
assert tag_array_bits // 8 == 640

# 圖上的數字要和答案一致
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools/site"))
from figure_blocks import blocks
figs = blocks(__file__.replace("_check.py", ".md"), "解答")
rows = figs[0][2]
text = " ".join(rows)
node = {r.split()[1]: r.split("|") for r in rows if r.startswith("n ")}
value = lambda k: float(node[k][2].split("/")[-1].split()[0].replace(",", ""))
assert [value(k) for k in "tio"] == [tag_bits, index_bits, offset_bits]
assert f"第 {num_lines - 1} 條" in text and f"標籤 {tag_bits} 位元" in text and f"資料 {line_bytes} bytes" in text

print("OK co.memory.cache-1")
