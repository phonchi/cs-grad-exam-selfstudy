# (a)
a_val = (7 << 2) & 0xFFFF
assert a_val == 28 and a_val != 56

# (b)
b_val = (0x0010 >> 3) & 0xFFFF
assert b_val == 2 and b_val != 1

# (c)
c_val = (3 ^ 5) & 0xFFFF
assert c_val == 6

# (d)
d_val = (3 | 5) & 0xFFFF
assert d_val == 7 and d_val != 9

# (e) << has higher precedence than |
e_val = (0x0030 | (2 << 2)) & 0xFFFF
assert e_val == 56

correct = [opt for opt, cond in [
    ("a", a_val == 56),
    ("b", b_val == 1),
    ("c", c_val == 6),
    ("d", d_val == 9),
    ("e", e_val == 56),
] if cond]
assert correct == ["c", "e"]
print("OK prog.basic.expression-1")
