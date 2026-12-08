import numpy as np

rng = np.random.default_rng(42)
A = rng.normal(size=(6, 3))
b = rng.normal(size=(6,))
assert np.linalg.matrix_rank(A) == 3

x_hat = np.linalg.inv(A.T @ A) @ A.T @ b
x_lstsq, _, _, _ = np.linalg.lstsq(A, b, rcond=None)

assert np.allclose(x_hat, x_lstsq)
# Verify residual is orthogonal to Col(A)
res = b - A @ x_hat
assert np.allclose(A.T @ res, np.zeros(3))
A = rng.normal(size=(3, 6))
b = rng.normal(size=3)
x_min = A.T @ np.linalg.solve(A @ A.T, b)
x_lstsq, _, _, _ = np.linalg.lstsq(A, b, rcond=None)
assert np.allclose(A @ x_min, b)
assert np.allclose(x_min, x_lstsq)
print("OK la.ortho.ls-1")
