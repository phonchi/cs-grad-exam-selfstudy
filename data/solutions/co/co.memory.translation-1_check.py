va_bits = (4 * 2**30).bit_length() - 1
pa_bits = (256 * 2**20).bit_length() - 1
page_offset = (1 * 2**10).bit_length() - 1
vpn = va_bits - page_offset
ppn = pa_bits - page_offset
tlb_sets = 4
tlb_index = tlb_sets.bit_length() - 1
tlb_tag = vpn - tlb_index

assert (va_bits, pa_bits) == (32, 28)
assert page_offset == 10
assert vpn == 22
assert ppn == 18
assert tlb_index == 2
assert tlb_tag == 20

# 圖上的數字要和答案一致
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools/site"))
from figure_blocks import blocks
figs = blocks(__file__.replace("_check.py", ".md"), "解答")
rows = figs[0][2]
text = " ".join(rows)
node = {r.split()[1]: r.split("|") for r in rows if r.startswith("n ")}
value = lambda k: float(node[k][2].split("/")[-1].split()[0].replace(",", ""))
assert [value(k) for k in "abcpq"] == [tlb_tag, tlb_index, page_offset, ppn, page_offset]
assert f"VPN {vpn} 位元" in text and f"虛擬位址 {va_bits} 位元" in text and f"實體位址 {pa_bits} 位元" in text

print("OK co.memory.translation-1")
