addrs = [8, 20, 182, 88, 39, 40, 98, 182, 57, 32, 66, 88]
word_bytes = 32 // 8

first_unaligned = None
for idx, a in enumerate(addrs, 1):
    if a % word_bytes != 0:
        first_unaligned = (idx, a)
        break

assert first_unaligned == (3, 182), f"Unexpected: {first_unaligned}"
print("OK co.isa.isa-2")
