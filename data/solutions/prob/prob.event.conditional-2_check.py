from fractions import Fraction
import math

p_A = Fraction(1, 3)
p_B = Fraction(1, 5)
p_A_given_B = Fraction(2, 7)

p_AB = p_A_given_B * p_B
assert p_AB == Fraction(2, 35)

# Verify probability axioms
p_A_union_B = p_A + p_B - p_AB
assert 0 <= p_AB <= min(p_A, p_B) and p_A_union_B <= 1

p_B_given_A = p_AB / p_A
assert p_B_given_A == Fraction(6, 35)
assert math.gcd(p_B_given_A.numerator, p_B_given_A.denominator) == 1
assert p_B_given_A.numerator == 6
assert p_B_given_A.denominator == 35
print("OK prob.event.conditional-2")
