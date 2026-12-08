from fractions import Fraction
import heapq

probs = {
    "alpha": Fraction(25, 100),
    "beta": Fraction(20, 100),
    "gamma": Fraction(15, 100),
    "delta": Fraction(14, 100),
    "epsilon": Fraction(13, 100),
    "theta": Fraction(8, 100),
    "eta": Fraction(5, 100),
}
assert sum(probs.values()) == 1
assert len(probs) % 2 == 1  # No dummy needed for ternary Huffman

heap = [(p, name, name) for name, p in probs.items()]
heapq.heapify(heap)
internal_sum = Fraction(0)

while len(heap) > 1:
    p1, _, n1 = heapq.heappop(heap)
    p2, _, n2 = heapq.heappop(heap)
    p3, _, n3 = heapq.heappop(heap)
    s = p1 + p2 + p3
    internal_sum += s
    heapq.heappush(heap, (s, "", (n1, n2, n3)))

codes = {}
def assign(node, prefix=""):
    if isinstance(node, str):
        codes[node] = prefix
        return
    for digit, child in zip("012", node):
        assign(child, prefix + digit)

assign(heap[0][2])
expected = {
    "alpha": "0",
    "eta": "10", "theta": "11", "epsilon": "12",
    "delta": "20", "gamma": "21", "beta": "22",
}
assert codes == expected, f"Unexpected: {codes}"

avg_len = sum(probs[k] * len(v) for k, v in codes.items())
assert avg_len == Fraction(7, 4) and avg_len == internal_sum
print("OK algo.greedy.greedy-2")
