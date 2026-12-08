from fractions import Fraction

# Exact brute-force verification on a 4x4 binary matrix (2^16 = 65536 outcomes)
m, n = 4, 4
total = 1 << (m * n)

def is_feasible(grid, r, c):
    # 0-indexed r, c corresponding to 1-indexed (r+1, c+1)
    if r == 0 or r == m - 1 or c == 0 or c == n - 1:
        return False
    return (
        grid[r - 1][c] == 1
        and grid[r + 1][c] == 1
        and grid[r][c - 1] == 1
        and grid[r][c + 1] == 1
    )

cnt_22 = 0
cnt_33 = 0
cnt_23 = 0
cnt_22_and_33 = 0
cnt_22_and_23 = 0

for mask in range(total):
    grid = [[(mask >> (r * n + c)) & 1 for c in range(n)] for r in range(m)]
    f22 = is_feasible(grid, 1, 1)  # (2, 2)
    f33 = is_feasible(grid, 2, 2)  # (3, 3)
    f23 = is_feasible(grid, 1, 2)  # (2, 3)
    if f22:
        cnt_22 += 1
    if f33:
        cnt_33 += 1
    if f23:
        cnt_23 += 1
    if f22 and f33:
        cnt_22_and_33 += 1
    if f22 and f23:
        cnt_22_and_23 += 1

p22 = Fraction(cnt_22, total)
p33 = Fraction(cnt_33, total)
p23 = Fraction(cnt_23, total)
p22_33 = Fraction(cnt_22_and_33, total)
p22_23 = Fraction(cnt_22_and_23, total)

assert p22 == Fraction(1, 16)
assert p33 == Fraction(1, 16)
assert p23 == Fraction(1, 16)

# Diagonal neighbors (2,2) and (3,3) are DEPENDENT: 1/64 != 1/256
assert p22_33 == Fraction(1, 64)
assert p22_33 != p22 * p33

# Orthogonal neighbors (2,2) and (2,3) are INDEPENDENT: 1/256 == 1/256
assert p22_23 == Fraction(1, 256)
assert p22_23 == p22 * p23

print("OK prob.event.basic-1")
