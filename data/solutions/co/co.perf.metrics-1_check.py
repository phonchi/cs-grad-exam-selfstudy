from fractions import Fraction

base_cpi = Fraction(3, 1)
mem_freq = Fraction(8, 100)
miss_rate = Fraction(1, 2)
miss_penalty = 150

stall_cpi = mem_freq * miss_rate * miss_penalty
actual_cpi = base_cpi + stall_cpi

assert stall_cpi == 6
assert actual_cpi == 9
print("OK co.perf.metrics-1")
