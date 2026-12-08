from fractions import Fraction

n_inst = 300
issue_width = 4
ideal_cycles = Fraction(n_inst, issue_width)

stall_dep = Fraction(30, 100) * n_inst * 1
stall_load = Fraction(10, 100) * n_inst * 2
stall_br = Fraction(20, 100) * n_inst * 3
total_stalls = stall_dep + stall_load + stall_br

total_cycles = ideal_cycles + total_stalls
ipc = Fraction(n_inst, total_cycles)

# Cross-check via CPI
cpi_total = Fraction(1, issue_width) + Fraction(30, 100) * 1 + Fraction(10, 100) * 2 + Fraction(20, 100) * 3
assert cpi_total == Fraction(27, 20)  # 1.35
assert total_cycles == 405
assert ipc == Fraction(20, 27) and ipc == 1 / cpi_total
print("OK co.datapath.ilp-1")
