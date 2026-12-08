from itertools import combinations


def merge_comparisons(left, right):
    i = j = comps = 0
    out = []
    while i < len(left) and j < len(right):
        comps += 1
        if left[i] <= right[j]:
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1
    out.extend(left[i:])
    out.extend(right[j:])
    assert out == sorted(left + right)
    return comps


for n in (2, 4, 6, 8, 10):
    half = n // 2
    elems = list(range(1, n + 1))
    worst = 0
    best = 10**9
    for comb in combinations(elems, half):
        left = list(comb)
        right = [x for x in elems if x not in comb]
        c = merge_comparisons(left, right)
        worst = max(worst, c)
        best = min(best, c)
    assert worst == n - 1, f"n={n}: worst={worst}"
    assert best == half, f"n={n}: best={best}"
    # Verify interleaved example achieves n - 1
    interleaved_c = merge_comparisons(list(range(1, n, 2)), list(range(2, n + 1, 2)))
    assert interleaved_c == n - 1

print("OK algo.dc.divide-2")
