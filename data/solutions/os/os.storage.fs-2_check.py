bitmap = [0] * 16
bitmap[0] = 1  # root directory

def alloc(n):
    allocated = []
    for i in range(len(bitmap)):
        if bitmap[i] == 0:
            bitmap[i] = 1
            allocated.append(i)
            if len(allocated) == n:
                break
    return allocated

def free(blocks):
    for i in blocks:
        bitmap[i] = 0

def fmt(bm):
    s = "".join(str(b) for b in bm)
    return " ".join(s[i:i+4] for i in range(0, len(s), 4))

file_a = alloc(6)
assert fmt(bitmap) == "1111 1110 0000 0000"

file_b = alloc(5)
ans_a = fmt(bitmap)
assert ans_a == "1111 1111 1111 0000"

free(file_a)
ans_b = fmt(bitmap)
assert ans_b == "1000 0001 1111 0000"

# 圖上的數字要和答案一致
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools/site"))
from figure_blocks import blocks
figs = blocks(__file__.replace("_check.py", ".md"), "解答")
rows = figs[0][2]
cells = lambda row: [c.strip() for c in row.split("|")[1].split(",")]
shown = [fmt([c.rstrip("*!") for c in cells(r)]) for r in rows]
assert shown == ["1111 1110 0000 0000", ans_a, ans_b]
assert [i for i, c in enumerate(cells(rows[1])) if c.endswith("*")] == file_b
assert [i for i, c in enumerate(cells(rows[2])) if c.endswith("!")] == file_a

print("OK os.storage.fs-2")
