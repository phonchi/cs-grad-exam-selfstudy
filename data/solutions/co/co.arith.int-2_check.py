bits = "10011011"
assert len(bits) == 8
unsigned_val = int(bits, 2)
signed_val = unsigned_val - (1 << len(bits)) if bits[0] == "1" else unsigned_val

# Cross-check by bitwise invert + 1
inv = "".join("1" if b == "0" else "0" for b in bits)
mag = int(inv, 2) + 1
assert -mag == signed_val
assert signed_val == -101, f"Unexpected: {signed_val}"
print("OK co.arith.int-2")
