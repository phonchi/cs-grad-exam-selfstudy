import numpy as np

rng = np.random.default_rng(123)
M = rng.normal(size=(5, 3))
MtM = M.T @ M
I = np.eye(3)

A = np.linalg.inv(MtM + 4 * I) @ (MtM - 4 * I)

eigvals, eigvecs = np.linalg.eigh(MtM)
for lam, v in zip(eigvals, eigvecs.T):
    assert lam >= -1e-12
    expected_mu = (lam - 4.0) / (lam + 4.0)
    assert np.allclose(A @ v, expected_mu * v)

print("OK la.eigen.eigen-1")
