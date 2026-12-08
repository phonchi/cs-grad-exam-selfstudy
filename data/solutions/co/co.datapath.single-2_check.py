from fractions import Fraction

mix = {
    "load": Fraction(26, 100),
    "store": Fraction(10, 100),
    "rtype": Fraction(49, 100),
    "br": Fraction(15, 100),
}
assert sum(mix.values()) == 1

cpi5 = mix["load"] * 5 + mix["store"] * 4 + mix["rtype"] * 4 + mix["br"] * 3
cpi6 = mix["load"] * 6 + mix["store"] * 5 + mix["rtype"] * 4 + mix["br"] * 3

f5 = Fraction(48, 10)  # GHz
f6 = Fraction(56, 10)  # GHz

t5_per_inst = cpi5 / f5
t6_per_inst = cpi6 / f6
speedup = t5_per_inst / t6_per_inst

assert cpi5 == Fraction(411, 100)
assert cpi6 == Fraction(447, 100)
assert speedup == Fraction(959, 894), f"Unexpected: {speedup}"
assert speedup > 1
assert abs(float(speedup) - 1.0727069351230425) < 1e-12
print("OK co.datapath.single-2")
