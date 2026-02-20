import numpy as np

def calculate_topological_inertia(rho, A_spatial):
    """
    Calculates the instantaneous Topological Inertia \Phi(t).
    \Phi(N) \approx (2^N * ln(2)) / A_spatial
    """
    # Simplified metric proportional to the active Hilbert space dimension
    N_qubits = np.log2(rho.shape[0])
    phi_t = ((2 ** N_qubits) * np.log(2)) / A_spatial
    return phi_t

def sigmoid_activation(Phi_t, Phi_c, k):
    """
    The Exponential Probability Barrier.
    sigma(\Phi) = 1 / (1 + exp(-k(\Phi - \Phi_c)))
    """
    # Use np.clip to prevent overflow errors in exp
    exponent = np.clip(-k * (Phi_t - Phi_c), -700, 700)
    return 1.0 / (1.0 + np.exp(exponent))
