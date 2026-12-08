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
print("OK co.memory.translation-1")
