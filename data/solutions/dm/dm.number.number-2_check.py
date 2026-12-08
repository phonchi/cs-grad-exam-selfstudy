ans = pow(5, 2003, 1001)

assert pow(5, 2003, 7) == 3
assert pow(5, 2003, 11) == 4
assert pow(5, 2003, 13) == 8
assert ans == 983
assert 983 % 7 == 3 and 983 % 11 == 4 and 983 % 13 == 8
print("OK dm.number.number-2")
