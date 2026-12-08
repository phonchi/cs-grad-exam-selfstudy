def max_heapify(a, n, i):
    while True:
        largest = i
        left = 2 * i + 1
        right = 2 * i + 2
        if left < n and a[left] > a[largest]:
            largest = left
        if right < n and a[right] > a[largest]:
            largest = right
        if largest == i:
            break
        a[i], a[largest] = a[largest], a[i]
        i = largest


def build_max_heap(arr):
    a = list(arr)
    n = len(a)
    for i in range(n // 2 - 1, -1, -1):
        max_heapify(a, n, i)
    return a


ans = build_max_heap([14, 4, 19, 2, 18, 7, 17, 9, 16, 13])
assert ans == [19, 18, 17, 16, 13, 7, 14, 9, 2, 4], f"Unexpected: {ans}"
# Verify max-heap property
for i in range(len(ans)):
    for c in (2 * i + 1, 2 * i + 2):
        if c < len(ans):
            assert ans[i] >= ans[c]
print("OK ds.tree.heap-2")
