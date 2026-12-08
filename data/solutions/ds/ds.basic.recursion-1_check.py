import sys

sys.setrecursionlimit(2000)


def Q(a, b):
    if a < b:
        return 0
    return Q(a - b, b) + 1


ans = Q(5861, 7)
assert ans == 837, f"Unexpected: {ans}"
assert ans == 5861 // 7
print("OK ds.basic.recursion-1")
