p, g, a, b = 23, 5, 3, 7
A, B = pow(g, a, p), pow(g, b, p)
assert (A, B) == (10, 17)
assert 17 ** 3 == 4913
assert pow(B, a, p) == pow(A, b, p) == pow(g, a * b, p) == 14
print("OK sec.crypto.trust-2")
