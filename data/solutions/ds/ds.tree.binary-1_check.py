def build_and_preorder(inorder, postorder):
    if not inorder:
        return []
    root = postorder[-1]
    idx = inorder.index(root)
    left_in = inorder[:idx]
    right_in = inorder[idx + 1:]
    left_post = postorder[:len(left_in)]
    right_post = postorder[len(left_in):-1]
    return [root] + build_and_preorder(left_in, left_post) + build_and_preorder(right_in, right_post)


class Node:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def build_tree(inorder, postorder):
    if not inorder:
        return None
    root = postorder[-1]
    idx = inorder.index(root)
    return Node(
        root,
        build_tree(inorder[:idx], postorder[:idx]),
        build_tree(inorder[idx + 1:], postorder[idx:-1]),
    )


def inorder_trav(node):
    return [] if not node else inorder_trav(node.left) + [node.val] + inorder_trav(node.right)


def postorder_trav(node):
    return [] if not node else postorder_trav(node.left) + postorder_trav(node.right) + [node.val]


def preorder_trav(node):
    return [] if not node else [node.val] + preorder_trav(node.left) + preorder_trav(node.right)


in_seq = "ABCDEFGHIJ"
post_seq = "ABDCGIHJFE"
tree = build_tree(in_seq, post_seq)
assert "".join(inorder_trav(tree)) == in_seq
assert "".join(postorder_trav(tree)) == post_seq
pre = "".join(preorder_trav(tree))
assert pre == "ECBADFJHGI", f"Unexpected: {pre}"
assert "".join(build_and_preorder(in_seq, post_seq)) == pre
print("OK ds.tree.binary-1")
