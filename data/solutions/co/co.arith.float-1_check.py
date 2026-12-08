import struct
from fractions import Fraction

val = 10.0 / 3.0
packed = struct.pack(">f", val)
bits_int = int.from_bytes(packed, "big")
bits_str = f"{bits_int:032b}"

# Exact rational verification of nearest IEEE 754 float32
# 10/3 = 2^1 * (5/3); 23 fraction bits -> scale by 2^23
# Exact mantissa integer M = round_ties_even((5/3) * 2^23)
exact_scaled = Fraction(5, 3) * (1 << 23)
q, r = divmod(exact_scaled.numerator, exact_scaled.denominator)
# r/3 is 1/3 < 1/2 -> round down to q
assert r == 1 and exact_scaled.denominator == 3
frac = q - (1 << 23)
exp = 1 + 127
manual_int = (0 << 31) | (exp << 23) | frac

assert bits_int == manual_int
assert bits_int == 0x40555555, f"Unexpected: 0x{bits_int:08X}"
assert bits_str == "01000000010101010101010101010101"
print("OK co.arith.float-1")
