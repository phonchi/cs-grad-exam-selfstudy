x = 12
y = 25

# Verify each intermediate step (Python int uses infinite two's complement,
# matching 32-bit signed int since no overflow occurs in y << 2)
not_x = ~x
assert not_x == -13

t1 = y & not_x
assert t1 == 17

t2 = x ^ t1
assert t2 == 29

t3 = y << 2
assert t3 == 100

ans = t2 | t3
assert ans == 125
assert (x ^ y & ~x | y << 2) == 125
print("OK prog.basic.expression-2")
