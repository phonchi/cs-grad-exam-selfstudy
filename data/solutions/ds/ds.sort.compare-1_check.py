def bubble_sort_passes(arr, passes):
    a = list(arr)
    n = len(a)
    for r in range(passes):
        for j in range(n - 1 - r):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
    return a


ans = bubble_sort_passes([9, 3, 7, 1, 6, 5, 8], 2)
assert ans == [3, 1, 6, 5, 7, 8, 9], f"Unexpected: {ans}"
print("OK ds.sort.compare-1")
