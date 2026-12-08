from itertools import permutations

def is_valid_stack_output(seq, inp="ABCD"):
    stack = []
    idx = 0
    for ch in seq:
        while (not stack or stack[-1] != ch) and idx < len(inp):
            stack.append(inp[idx])
            idx += 1
        if stack and stack[-1] == ch:
            stack.pop()
        else:
            return False
    return True

impossible_counts = {c: 0 for c in "ABCD"}
for p in permutations("ABCD"):
    if not is_valid_stack_output(p):
        impossible_counts[p[0]] += 1

assert impossible_counts == {"A": 1, "B": 1, "C": 3, "D": 5}, f"Unexpected: {impossible_counts}"
print("OK ds.linear.stack-1")
