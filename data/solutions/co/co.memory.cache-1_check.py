addr_bits = 32
cache_bytes = 4 * 1024
line_bytes = 16

num_lines = cache_bytes // line_bytes
offset_bits = line_bytes.bit_length() - 1
index_bits = num_lines.bit_length() - 1
tag_bits = addr_bits - index_bits - offset_bits
tag_array_bits = num_lines * tag_bits

assert num_lines == 256
assert offset_bits == 4
assert index_bits == 8
assert tag_bits == 20
assert tag_array_bits == 5120
assert tag_array_bits // 8 == 640
print("OK co.memory.cache-1")
