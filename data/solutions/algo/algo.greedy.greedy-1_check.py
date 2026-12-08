import heapq
import sympy as sp

x = sp.Symbol("x")
# Expand (x^2 + x^3 + ... + x^14)^4 truncated at x^14
poly = sp.expand(sum(x**k for k in range(2, 15)) ** 4)
weights = {
    sym: int(poly.coeff(x, deg))
    for sym, deg in zip(["a", "b", "c", "d", "e", "f"], range(9, 15))
}
assert weights == {"a": 4, "b": 10, "c": 20, "d": 35, "e": 56, "f": 84}, weights

# Build Huffman tree (smaller weight -> left '0', larger -> right '1')
heap = [(w, sym, sym) for sym, w in weights.items()]
heapq.heapify(heap)
wpl_internal = 0
while len(heap) > 1:
    w1, _, n1 = heapq.heappop(heap)
    w2, _, n2 = heapq.heappop(heap)
    wpl_internal += w1 + w2
    heapq.heappush(heap, (w1 + w2, "", (n1, n2)))

root = heap[0][2]
codes = {}
def assign(node, prefix=""):
    if isinstance(node, str):
        codes[node] = prefix
        return
    assign(node[0], prefix + "0")
    assign(node[1], prefix + "1")

assign(root)
expected_codes = {"f": "0", "e": "10", "d": "111", "c": "1101", "b": "11001", "a": "11000"}
assert codes == expected_codes, f"Unexpected codes: {codes}"

wpl = sum(weights[s] * len(c) for s, c in codes.items())
assert wpl == 451 and wpl == wpl_internal
# Verify prefix-free property
code_list = list(codes.values())
for i in range(len(code_list)):
    for j in range(len(code_list)):
        if i != j:
            assert not code_list[i].startswith(code_list[j])
print("OK algo.greedy.greedy-1")
