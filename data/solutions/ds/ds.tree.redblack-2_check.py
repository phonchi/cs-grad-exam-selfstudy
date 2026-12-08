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

    def red_keys(self):
        res = []
        def dfs(n):
            if n == self.NIL:
                return
            if n.color == RED:
                res.append(n.key)
            dfs(n.left)
            dfs(n.right)
        dfs(self.root)
        return sorted(res)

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


t = RBTree()
for k in [40, 60, 55, 15, 20, 5, 25, 30]:
    t.insert(k)
t.verify()
reds = t.red_keys()
assert reds == [5, 20, 25, 40], f"Unexpected red keys: {reds}"
assert sum(reds) == 90
print("OK ds.tree.redblack-2")
