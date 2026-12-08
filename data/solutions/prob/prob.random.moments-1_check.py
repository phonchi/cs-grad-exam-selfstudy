from fractions import Fraction
import itertools

# Brute-force enumerate all 2^M undirected graphs (with self-loops) for |V| = 1, 2, 3, 4
for n in range(1, 5):
    pairs = [(u, v) for u in range(n) for v in range(u, n)]
    m = len(pairs)
    assert m == n * (n + 1) // 2

    total_edges = 0
    num_graphs = 1 << m
    for mask in range(num_graphs):
        total_edges += mask.bit_count()

    expected = Fraction(total_edges, num_graphs)
    formula = Fraction(n * (n + 1), 4)
    assert expected == formula, f"n={n}: {expected} != {formula}"

print("OK prob.random.moments-1")
