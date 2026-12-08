import struct

def fp16_bits(val):
    raw = struct.pack(">e", val)
    n = int.from_bytes(raw, "big")
    return f"{n:016b}", f"0x{n:04X}"

b_neg5, h_neg5 = fp16_bits(-5.0)
b_pos25, h_pos25 = fp16_bits(2.5)

assert b_neg5 == "1100010100000000" and h_neg5 == "0xC500", (b_neg5, h_neg5)
assert b_pos25 == "0100000100000000" and h_pos25 == "0x4100", (b_pos25, h_pos25)
print("OK co.arith.float-2")
