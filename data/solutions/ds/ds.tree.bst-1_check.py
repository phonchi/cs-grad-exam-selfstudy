class Node:
    def __init__(self, key):
        self.key = key
        self.left = None
        self.right = None


def insert(root, key):
    if root is None:
        return Node(key)
    if key < root.key:
        root.left = insert(root.left, key)
    elif key > root.key:
        root.right = insert(root.right, key)
    return root


def postorder(root):
    if root is None:
        return []
    return postorder(root.left) + postorder(root.right) + [root.key]


root = None
for k in [20, 30, 70, 15, 40, 55, 80, 45]:
    root = insert(root, k)

ans = postorder(root)
assert ans == [15, 45, 55, 40, 80, 70, 30, 20], f"Unexpected: {ans}"
print("OK ds.tree.bst-1")
