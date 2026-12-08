import itertools
from math import comb

A = [3, 5, 9, 11, 13, 17]
all_pairs = [(a, b) for a in A for b in A]

# Brute force all 3-element subsets of A x A
sym_count = 0
for subset in itertools.combinations(all_pairs, 3):
    s = set(subset)
    if all((b, a) in s for (a, b) in s):
        sym_count += 1

formula = comb(6, 3) * comb(15, 0) + comb(6, 1) * comb(15, 1)
assert sym_count == formula == 110
print("OK dm.set.relation-1")
