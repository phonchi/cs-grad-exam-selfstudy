from fractions import Fraction

t_mem = Fraction(100)            # 100 ns
t_pf = Fraction(15 * 10**6)      # 15 ms = 15,000,000 ns
p = Fraction(4, 10**7)           # 0.0000004

eat = (1 - p) * t_mem + p * t_pf
assert eat == Fraction(10599996, 100000)
assert abs(float(eat) - 105.99996) < 1e-12
print("OK os.memory.demand_paging-1")
