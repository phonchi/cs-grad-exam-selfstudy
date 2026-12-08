t0 = 0xAAAAAAAA
t1 = 0x12345678
t2 = (t0 << 4) & 0xFFFFFFFF
assert t2 == 0xAAAAAAA0
t2 = t2 | t1
assert t2 == 0xBABEFEF8, f"Unexpected: 0x{t2:08X}"
print("OK co.isa.asm-1")
