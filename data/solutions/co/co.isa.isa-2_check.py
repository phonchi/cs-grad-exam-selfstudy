addrs = [8, 20, 182, 88, 39, 40, 98, 182, 57, 32, 66, 88]
word_bytes = 32 // 8

first_unaligned = None
for idx, a in enumerate(addrs, 1):
    if a % word_bytes != 0:
        first_unaligned = (idx, a)
        break

assert first_unaligned == (3, 182), f"Unexpected: {first_unaligned}"

# 圖上的數字要和答案一致
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools/site"))
from figure_blocks import blocks
figs = blocks(__file__.replace("_check.py", ".md"), "解答")
rows = figs[0][2]
text = " ".join(rows)
node = {r.split()[1]: r.split("|") for r in rows if r.startswith("n ")}
assert [int(node[k][2]) for k in "abcdefgh" if "warn" in node[k][3]] == list(range(first_unaligned[1], first_unaligned[1] + word_bytes))
assert int(node["a"][2]) % word_bytes == 0 and f"第 {first_unaligned[0]} 筆" in text

print("OK co.isa.isa-2")
