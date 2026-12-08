from collections import deque


class Node:
    def __init__(self, key):
        self.key = key
        self.left = None
        self.right = None
        self.h = 1


def h(n):
    return n.h if n else 0


def upd(n):
    n.h = 1 + max(h(n.left), h(n.right))
    return n


def bf(n):
    return h(n.left) - h(n.right)


def rot_r(y):
    x = y.left
    y.left = x.right
    x.right = y
    upd(y)
    upd(x)
    return x


def rot_l(x):
    y = x.right
    x.right = y.left
    y.left = x
    upd(x)
    upd(y)
    return y


def insert(n, k):
    if n is None:
        return Node(k)
    if k < n.key:
        n.left = insert(n.left, k)
    else:
        n.right = insert(n.right, k)
    upd(n)
    b = bf(n)
    if b > 1 and k < n.left.key:
        return rot_r(n)
    if b < -1 and k > n.right.key:
        return rot_l(n)
    if b > 1 and k > n.left.key:
        n.left = rot_l(n.left)
        return rot_r(n)
    if b < -1 and k < n.right.key:
        n.right = rot_r(n.right)
        return rot_l(n)
    return n


def level_order(root):
    q = deque([root])
    res = []
    while q:
        n = q.popleft()
        if n is None:
            continue
        res.append(n.key)
        q.append(n.left)
        q.append(n.right)
    return res


def verify(n):
    if n is None:
        return 0
    lh, rh = verify(n.left), verify(n.right)
    assert abs(lh - rh) <= 1
    return 1 + max(lh, rh)


root = None
for k in [8, 9, 6, 3, 2]:
    root = insert(root, k)

verify(root)
assert level_order(root) == [8, 3, 9, 2, 6]
assert root.key == 8 and root.left.key == 3 and root.right.key == 9
assert root.left.left.key == 2 and root.left.right.key == 6
print("OK ds.tree.avl-2")
