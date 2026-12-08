# Checks the state before the undefined expression. Any multiplication below
# models a rewritten C program with separate full expressions.
a = 15
a += 2  # *ptr += 2, with ptr = &a
assert a == 17

saved = a  # int saved = *ptr;
a += 1  # ++a;
assert saved * a == 306  # printf("%d", saved * a);
