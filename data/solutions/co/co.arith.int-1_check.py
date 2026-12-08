def to_sign_mag_8(val):
    assert -127 <= val <= 127
    sign = "1" if val < 0 else "0"
    mag = format(abs(val), "07b")
    return sign + mag


def from_sign_mag_8(bits):
    assert len(bits) == 8
    mag = int(bits[1:], 2)
    return -mag if bits[0] == "1" else mag


def add_sign_mag_8(b1, b2):
    s1, m1 = b1[0], int(b1[1:], 2)
    s2, m2 = b2[0], int(b2[1:], 2)
    if s1 == s2:
        m = m1 + m2
        assert m <= 127
        return s1 + format(m, "07b")
    if m1 >= m2:
        return s1 + format(m1 - m2, "07b")
    return s2 + format(m2 - m1, "07b")


b_pos19 = to_sign_mag_8(19)
b_pos23 = to_sign_mag_8(23)
b_neg23 = to_sign_mag_8(-23)
res_bits = add_sign_mag_8(b_pos19, b_neg23)
res_dec = from_sign_mag_8(res_bits)

assert b_pos19 == "00010011"
assert b_pos23 == "00010111"
assert b_neg23 == "10010111"
assert res_bits == "10000100", f"Unexpected: {res_bits}"
assert res_dec == -4
print("OK co.arith.int-1")
