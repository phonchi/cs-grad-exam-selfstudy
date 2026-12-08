imm_bits = 16
signed_min = -(1 << (imm_bits - 1))
signed_max = (1 << (imm_bits - 1)) - 1
unsigned_max = (1 << imm_bits) - 1

branch_bytes_min = signed_min * 4
branch_bytes_max = signed_max * 4

assert (signed_min, signed_max) == (-32768, 32767)
assert (0, unsigned_max) == (0, 65535)
assert (branch_bytes_min, branch_bytes_max) == (-131072, 131068)
assert branch_bytes_min == -(1 << 17)
assert branch_bytes_max == (1 << 17) - 4
print("OK co.isa.isa-1")
