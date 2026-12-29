logical_addr_bits = 36
page_size_bytes = 8 * 1024  # 8 KiB = 2^13
offset_bits = page_size_bytes.bit_length() - 1
assert offset_bits == 13

vpn_bits = logical_addr_bits - offset_bits
pte_count = 1 << vpn_bits

assert pte_count == 2**23 == 8_388_608

# 圖上的數字要和答案一致
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools/site"))
from figure_blocks import blocks
figs = blocks(__file__.replace("_check.py", ".md"), "解答")
rows = figs[0][2]
text = " ".join(rows)
used = 116 * 2**20 // page_size_bytes
for shown in (f"{vpn_bits} 位元", f"{offset_bits} 位元", f"第 {used - 1:,} 筆", f"第 {used:,} 筆", f"第 {pte_count - 1:,} 筆", f"用到 {used:,} 筆"):
    assert shown in text, shown

print("OK os.memory.alloc-1")
