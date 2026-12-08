from fractions import Fraction

t_mem = Fraction(100)  # ns
t_clean = Fraction(8 * 10**6)   # ns
t_dirty = Fraction(20 * 10**6)  # ns
dirty_prob = Fraction(7, 10)

t_pf = (1 - dirty_prob) * t_clean + dirty_prob * t_dirty
assert t_pf == 16_400_000

# (1 - p) * t_mem + p * t_pf <= 200
# p * (t_pf - t_mem) <= 200 - t_mem
p_max = Fraction(200 - t_mem, t_pf - t_mem)
assert p_max == Fraction(1, 163_999)
assert abs(float(p_max) - 6.097598156086318e-6) < 1e-12
print("OK os.memory.demand_paging-2")
