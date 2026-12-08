from fractions import Fraction

p_I = Fraction(8, 100)
p_not_I = 1 - p_I
p_T_given_I = Fraction(98, 100)
p_T_given_not_I = Fraction(3, 100)

p_T = p_T_given_I * p_I + p_T_given_not_I * p_not_I
assert p_T == Fraction(1060, 10000)

p_not_I_given_T = (p_T_given_not_I * p_not_I) / p_T
assert p_not_I_given_T == Fraction(69, 265)
assert abs(float(p_not_I_given_T) - 0.26037735849056604) < 1e-12
print("OK prob.event.conditional-1")
