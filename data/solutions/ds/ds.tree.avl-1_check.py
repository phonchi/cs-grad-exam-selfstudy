from collections import deque

# --- AVL Tree ---
class AVLNode:
    def __init__(self, key):
        self.key = key
        self.left = None
        self.right = None
        self.h = 1


def avl_h(n):
    return n.h if n else 0


def avl_upd(n):
    n.h = 1 + max(avl_h(n.left), avl_h(n.right))
    return n


def avl_bf(n):
    return avl_h(n.left) - avl_h(n.right)


def avl_rot_r(y):
    x = y.left
    y.left = x.right
    x.right = y
    avl_upd(y)
    avl_upd(x)
    return x


def avl_rot_l(x):
    y = x.right
    x.right = y.left
    y.left = x
    avl_upd(x)
    avl_upd(y)
    return y


def avl_insert(n, k):
    if n is None:
        return AVLNode(k)
    if k < n.key:
        n.left = avl_insert(n.left, k)
    else:
        n.right = avl_insert(n.right, k)
    avl_upd(n)
    b = avl_bf(n)
    if b > 1 and k < n.left.key:
        return avl_rot_r(n)
    if b < -1 and k > n.right.key:
        return avl_rot_l(n)
    if b > 1 and k > n.left.key:
        n.left = avl_rot_l(n.left)
        return avl_rot_r(n)
    if b < -1 and k < n.right.key:
        n.right = avl_rot_r(n.right)
        return avl_rot_l(n)
    return n


def avl_verify(n):
    if n is None:
        return 0
    lh = avl_verify(n.left)
    rh = avl_verify(n.right)
    assert abs(lh - rh) <= 1
    return 1 + max(lh, rh)


def avl_level(root):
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


# --- Red-Black Tree ---
RED, BLACK = "R", "B"


class RBNode:
    def __init__(self, key, color=RED, left=None, right=None, parent=None):
        self.key, self.color, self.left, self.right, self.parent = key, color, left, right, parent


class RBTree:
    def __init__(self):
        self.NIL = RBNode(None, BLACK)
        self.root = self.NIL

    def lr(self, x):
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

    def rr(self, y):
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
        z = RBNode(key, RED, self.NIL, self.NIL, self.NIL)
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
                        self.lr(z)
                    z.parent.color = BLACK
                    z.parent.parent.color = RED
                    self.rr(z.parent.parent)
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
                        self.rr(z)
                    z.parent.color = BLACK
                    z.parent.parent.color = RED
                    self.lr(z.parent.parent)
        self.root.color = BLACK

    def verify(self):
        assert self.root.color == BLACK
        def chk(n):
            if n == self.NIL:
                return 1
            if n.color == RED:
                assert n.left.color == BLACK and n.right.color == BLACK
            lh, rh = chk(n.left), chk(n.right)
            assert lh == rh
            return lh + (1 if n.color == BLACK else 0)
        chk(self.root)

    def level(self):
        q = deque([self.root])
        res = []
        while q:
            n = q.popleft()
            if n == self.NIL:
                continue
            res.append((n.key, n.color))
            q.append(n.left)
            q.append(n.right)
        return res


seq = [50, 10, 80, 90, 70, 60, 65, 62]
avl = None
rb = RBTree()
for k in seq:
    avl = avl_insert(avl, k)
    rb.insert(k)

avl_verify(avl)
rb.verify()

assert avl_level(avl) == [70, 50, 80, 10, 62, 90, 60, 65]
assert avl.left.right.key == 62 and avl.left.right.left.key == 60 and avl.left.right.right.key == 65
assert rb.level() == [
    (65, "B"), (50, "R"), (80, "R"),
    (10, "B"), (60, "B"), (70, "B"), (90, "B"),
    (62, "R"),
]
print("OK ds.tree.avl-1")
