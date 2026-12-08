def infix_to_postfix(expr):
    prec = {"+": 1, "-": 1, "*": 2, "/": 2}
    stack = []
    out = []
    for ch in expr:
        if ch == " ":
            continue
        if ch.isalnum():
            out.append(ch)
        elif ch == "(":
            stack.append(ch)
        elif ch == ")":
            while stack and stack[-1] != "(":
                out.append(stack.pop())
            assert stack and stack[-1] == "("
            stack.pop()
        else:
            while stack and stack[-1] != "(" and prec[stack[-1]] >= prec[ch]:
                out.append(stack.pop())
            stack.append(ch)
    while stack:
        out.append(stack.pop())
    return out


def eval_postfix(tokens, env):
    st = []
    for t in tokens:
        if t.isdigit():
            st.append(int(t))
        elif t.isalpha():
            st.append(env[t])
        else:
            b = st.pop()
            a = st.pop()
            if t == "+":
                st.append(a + b)
            elif t == "-":
                st.append(a - b)
            elif t == "*":
                st.append(a * b)
    assert len(st) == 1
    return st[0]


expr = "(A-2)*((B+C)-D*E)*A"
postfix = infix_to_postfix(expr)
assert "".join(postfix) == "A2-BC+DE*-*A*", f"Unexpected: {postfix}"

# Cross-check numeric evaluation against Python eval
env = {"A": 7, "B": 3, "C": 5, "D": 4, "E": 6}
assert eval_postfix(postfix, env) == eval(expr, {}, env)
print("OK ds.linear.stack-2")
