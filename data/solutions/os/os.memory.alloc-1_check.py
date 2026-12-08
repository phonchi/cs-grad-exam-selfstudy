logical_addr_bits = 36
page_size_bytes = 8 * 1024  # 8 KiB = 2^13
offset_bits = page_size_bytes.bit_length() - 1
assert offset_bits == 13

vpn_bits = logical_addr_bits - offset_bits
pte_count = 1 << vpn_bits

assert pte_count == 2**23 == 8_388_608
print("OK os.memory.alloc-1")
