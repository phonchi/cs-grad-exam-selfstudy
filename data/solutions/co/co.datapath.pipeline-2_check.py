from fractions import Fraction

t_no = 250
t_fwd = 300
# Break-even: (1 + p) * t_no = 1 * t_fwd  =>  p = t_fwd / t_no - 1
p_min = Fraction(t_fwd, t_no) - 1

assert p_min == Fraction(1, 5), f"Unexpected: {p_min}"
# Check slightly below and above
assert (1 + Fraction(20, 100)) * t_no == t_fwd
assert (1 + Fraction(21, 100)) * t_no > t_fwd
assert (1 + Fraction(19, 100)) * t_no < t_fwd
print("OK co.datapath.pipeline-2")
