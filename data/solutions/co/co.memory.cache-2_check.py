from fractions import Fraction

i_miss_rate = Fraction(2, 100)
i_penalty = 80
d_freq = Fraction(35, 100)
d_miss_rate = Fraction(5, 100)
d_penalty = 100

i_stall_per_inst = i_miss_rate * i_penalty
d_stall_per_inst = d_freq * d_miss_rate * d_penalty
total_stall_per_inst = i_stall_per_inst + d_stall_per_inst

assert i_stall_per_inst == Fraction(8, 5)  # 1.6
assert d_stall_per_inst == Fraction(7, 4)  # 1.75
assert total_stall_per_inst == Fraction(67, 20)  # 3.35
print("OK co.memory.cache-2")
