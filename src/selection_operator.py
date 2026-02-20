import numpy as np
import qutip as qt

def terminal_selection_operator(rho):
    """
    The non-unitary operator \Omega that projects the system onto 
    a definite history, pruning virtual potentiality.
    """
    # Identify the dominant pointer state (eigenstate with highest probability)
    eigenvalues, eigenstates = rho.eigenstates()
    dominant_idx = np.argmax(eigenvalues)
    dominant_state = eigenstates[dominant_idx]

    # Formulate the projection superoperator \Omega(\rho)
    # Note: Ensuring Trace-Preservation here is the core "Area of Inquiry"
    P_k = dominant_state * dominant_state.dag()

    # Apply projection (simplified trace-normalized projection for simulation)
    rho_projected = P_k * rho * P_k
    if rho_projected.tr() > 0:
        rho_projected = rho_projected / rho_projected.tr()

    return rho_projected
