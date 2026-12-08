from fractions import Fraction

t_tlb = 30
t_mem = 90
hit_rate = Fraction(70, 100)

t_hit = t_tlb + t_mem
t_miss = t_tlb + 2 * t_mem
emat = hit_rate * t_hit + (1 - hit_rate) * t_miss

assert t_hit == 120
assert t_miss == 210
assert emat == 147, f"Unexpected: {emat}"
print("OK co.memory.translation-2")
