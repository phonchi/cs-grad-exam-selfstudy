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
print("OK co.datapath.single-1")
