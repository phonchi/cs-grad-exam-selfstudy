def ackermann(m, n):
    if m == 0:
        return n + 1
    if n == 0:
        return ackermann(m - 1, 1)
    return ackermann(m - 1, ackermann(m, n - 1))


a32 = ackermann(3, 2)
a24 = ackermann(2, 4)
assert a32 == 29, f"Unexpected A(3,2)={a32}"
assert a24 == 11, f"Unexpected A(2,4)={a24}"
print("OK ds.basic.recursion-2")
