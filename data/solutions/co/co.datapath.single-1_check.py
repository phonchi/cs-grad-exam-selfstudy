instructions = [
    ("LW", "R1, 16(R10)"),
    ("LW", "R2, 20(R10)"),
    ("LW", "R3, 24(R10)"),
    ("LW", "R4, 28(R10)"),
    ("ADD", "R5, R1, R2"),
    ("SUB", "R6, R3, R4"),
    ("ADD", "R7, R5, R6"),
    ("SW", "R7, 32(R10)"),
]

imem_accesses = len(instructions)
dmem_accesses = sum(1 for op, _ in instructions if op in ("LW", "SW"))

assert imem_accesses == 8
assert dmem_accesses == 5

# 圖上的數字要和答案一致
import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools/site"))
from figure_blocks import blocks
figs = blocks(__file__.replace("_check.py", ".md"), "解答")
rows = figs[0][2]
cells = lambda row: [c.strip() for c in row.split("|")[1].split(",")]
assert [c.strip() for c in figs[0][1]["cols"].split(",")] == [op for op, _ in instructions]
assert sum(c != "_" for c in cells(rows[0])) == imem_accesses and sum(c != "_" for c in cells(rows[1])) == dmem_accesses

print("OK co.datapath.single-1")
