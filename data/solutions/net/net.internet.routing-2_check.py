INF = float("inf")
NODES = "PQRST"


def link(cost, x, y):
    return cost.get((x, y), cost.get((y, x), INF))


def one_round(cost, vectors):
    """所有路由器同時用鄰居上一輪的向量重算。"""
    new = {}
    for x in NODES:
        near = [v for v in NODES if v != x and link(cost, x, v) < INF]
        new[x] = [0 if x == y else min(link(cost, x, v) + vectors[v][j] for v in near) for j, y in enumerate(NODES)]
    return new


cost = {("P", "Q"): 3, ("P", "R"): 1, ("Q", "R"): 6, ("Q", "S"): 2, ("S", "T"): 4}
vectors = {x: [0 if x == y else link(cost, x, y) for y in NODES] for x in NODES}
while True:
    updated = one_round(cost, vectors)
    if updated == vectors:
        break
    vectors = updated

# 題目給的穩定向量
assert vectors == {"P": [0, 3, 1, 5, 9], "Q": [3, 0, 4, 2, 6], "R": [1, 4, 0, 6, 10],
                   "S": [5, 2, 6, 0, 4], "T": [9, 6, 10, 4, 0]}

# (1) Q–R 降為 1：兩端只改到對方那一格，再跑一輪
cost[("Q", "R")] = 1
vectors["Q"][NODES.index("R")] = 1
vectors["R"][NODES.index("Q")] = 1
vectors = one_round(cost, vectors)
assert vectors["R"] == [1, 1, 0, 3, 7]
assert vectors["P"] == [0, 2, 1, 5, 9]
assert vectors["Q"] == [2, 0, 1, 2, 6]

# (2) Q–S 斷線：兩端把到對方改成無限大，再跑一輪
del cost[("Q", "S")]
vectors["Q"][NODES.index("S")] = INF
vectors["S"][NODES.index("Q")] = INF
vectors = one_round(cost, vectors)
s = NODES.index("S")
assert vectors["Q"][s] == 4
assert vectors["R"][s] == 6

# (3) 斷線後 S 與 P、Q、R 不連通；數字會繼續變大
seen, stack = {"Q"}, ["Q"]
while stack:
    x = stack.pop()
    for y in NODES:
        if y not in seen and link(cost, x, y) < INF:
            seen.add(y)
            stack.append(y)
assert seen == {"P", "Q", "R"}
before = vectors["Q"][s]
for _ in range(6):
    vectors = one_round(cost, vectors)
assert before < vectors["Q"][s] < INF
print("OK net.internet.routing-2")
