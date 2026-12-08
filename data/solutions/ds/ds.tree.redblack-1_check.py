from collections import deque

RED, BLACK = "R", "B"


class Node:
    def __init__(self, key, color=RED, left=None, right=None, parent=None):
        self.key = key
        self.color = color
        self.left = left
        self.right = right
        self.parent = parent


class RBTree:
    def __init__(self):
        self.NIL = Node(None, BLACK)
        self.root = self.NIL

    def left_rotate(self, x):
        y = x.right
        x.right = y.left
        if y.left != self.NIL:
            y.left.parent = x
        y.parent = x.parent
        if x.parent == self.NIL:
            self.root = y
        elif x == x.parent.left:
            x.parent.left = y
        else:
            x.parent.right = y
        y.left = x
        x.parent = y

    def right_rotate(self, y):
        x = y.left
        y.left = x.right
        if x.right != self.NIL:
            x.right.parent = y
        x.parent = y.parent
        if y.parent == self.NIL:
            self.root = x
        elif y == y.parent.right:
            y.parent.right = x
        else:
            y.parent.left = x
        x.right = y
        y.parent = x

    def insert(self, key):
        z = Node(key, RED, self.NIL, self.NIL, self.NIL)
        y, x = self.NIL, self.root
        while x != self.NIL:
            y = x
            x = x.left if key < x.key else x.right
        z.parent = y
        if y == self.NIL:
            self.root = z
        elif key < y.key:
            y.left = z
        else:
            y.right = z
        self._fixup(z)

    def _fixup(self, z):
        while z.parent.color == RED:
            if z.parent == z.parent.parent.left:
                u = z.parent.parent.right
                if u.color == RED:
                    z.parent.color = BLACK
                    u.color = BLACK
                    z.parent.parent.color = RED
                    z = z.parent.parent
                else:
                    if z == z.parent.right:
                        z = z.parent
                        self.left_rotate(z)
                    z.parent.color = BLACK
                    z.parent.parent.color = RED
                    self.right_rotate(z.parent.parent)
            else:
                u = z.parent.parent.left
                if u.color == RED:
                    z.parent.color = BLACK
                    u.color = BLACK
                    z.parent.parent.color = RED
                    z = z.parent.parent
                else:
                    if z == z.parent.left:
                        z = z.parent
                        self.right_rotate(z)
                    z.parent.color = BLACK
                    z.parent.parent.color = RED
                    self.left_rotate(z.parent.parent)
        self.root.color = BLACK

    def find(self, key):
        cur = self.root
        while cur != self.NIL:
            if key == cur.key:
                return cur
            cur = cur.left if key < cur.key else cur.right
        return None

    def level_order(self):
        q = deque([self.root])
        res = []
        while q:
            n = q.popleft()
            if n == self.NIL:
                continue
            res.append(n.key)
            q.append(n.left)
            q.append(n.right)
        return res

    def verify(self):
        assert self.root.color == BLACK
        def check(n):
            if n == self.NIL:
                return 1
            if n.color == RED:
                assert n.left.color == BLACK and n.right.color == BLACK
            lh = check(n.left)
            rh = check(n.right)
            assert lh == rh
            return lh + (1 if n.color == BLACK else 0)
        check(self.root)


# Verify unique valid initial coloring of BST [52, 33, 80, 100]
valid_colorings = []
for c33 in (RED, BLACK):
    for c80 in (RED, BLACK):
        for c100 in (RED, BLACK):
            t = RBTree()
            n52 = Node(52, BLACK, t.NIL, t.NIL, t.NIL)
            n33 = Node(33, c33, t.NIL, t.NIL, n52)
            n80 = Node(80, c80, t.NIL, t.NIL, n52)
            n100 = Node(100, c100, t.NIL, t.NIL, n80)
            n52.left, n52.right = n33, n80
            n80.right = n100
            t.root = n52
            try:
                t.verify()
                valid_colorings.append((c33, c80, c100))
            except AssertionError:
                pass

assert valid_colorings == [(BLACK, BLACK, RED)], f"Unexpected: {valid_colorings}"

# Build initial tree and perform insertions
t = RBTree()
for k in [52, 33, 80, 100]:
    t.insert(k)
t.verify()
assert t.level_order() == [52, 33, 80, 100]
assert t.find(33).color == BLACK  # A is False

t.insert(65)
t.insert(55)
t.verify()
assert t.find(100).color == BLACK  # B is True

t.insert(60)
t.verify()
assert t.find(60).color == BLACK  # C is True
assert t.level_order() == [52, 33, 80, 60, 100, 55, 65]  # D is True
print("OK ds.tree.redblack-1")
