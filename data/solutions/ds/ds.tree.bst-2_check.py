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
    else:
        root.right = insert(root.right, key)
    return root


def delete_with_successor(root, key):
    if root is None:
        return None
    if key < root.key:
        root.left = delete_with_successor(root.left, key)
    elif key > root.key:
        root.right = delete_with_successor(root.right, key)
    else:
        if root.left is None:
            return root.right
        if root.right is None:
            return root.left
        succ = root.right
        while succ.left is not None:
            succ = succ.left
        root.key = succ.key
        root.right = delete_with_successor(root.right, succ.key)
    return root


def postorder(root):
    if root is None:
        return []
    return postorder(root.left) + postorder(root.right) + [root.key]


root = None
for k in [15, 10, 20, 8, 12, 17, 25, 19]:
    root = insert(root, k)
root = delete_with_successor(root, 20)
ans = postorder(root)
assert ans == [8, 12, 10, 19, 17, 25, 15], f"Unexpected: {ans}"
print("OK ds.tree.bst-2")
