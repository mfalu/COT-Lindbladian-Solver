import numpy as np
import qutip as qt
from src.complexity_metrics import calculate_topological_inertia, sigmoid_activation
from src.selection_operator import terminal_selection_operator

class COTSolver:
    """
    Custom Runge-Kutta 4 (RK4) integrator for Causal Optimization Theory (COT).
    Simulates the non-linear, complexity-dependent modification to the 
    Lindblad Master Equation.
    """

    def __init__(self, H_sys, Phi_c, k_stiffness, A_spatial):
        self.H_sys = H_sys  # System Hamiltonian (QuTiP Qobj)
        self.Phi_c = Phi_c  # Critical Complexity Threshold
        self.k = k_stiffness  # Sigmoid stiffness parameter
        self.A_spatial = A_spatial  # Proper geometric area of the system

    def _cot_rhs(self, t, rho):
        """
        The Right-Hand Side of the Revised Master Equation.
        Returns d\rho/dt.
        """
        # 1. Standard Linear Unitary Evolution: -i[H, \rho]
        unitary_evolution = -1j * qt.commutator(self.H_sys, rho)

        # 2. Calculate Instantaneous Complexity
        Phi_t = calculate_topological_inertia(rho, self.A_spatial)

        # 3. Calculate Activation Barrier \sigma(\Phi(t))
        sigma_t = sigmoid_activation(Phi_t, self.Phi_c, self.k)

        # 4. Calculate Terminal Selection
        Omega_rho = terminal_selection_operator(rho)

        # 5. The Non-Linear Information Force
        # \sigma(\Phi(t)) * (I - \hat{\Omega})\rho
        identity_super_rho = rho  # Action of Identity superoperator on rho
        non_linear_term = sigma_t * (identity_super_rho - Omega_rho)

        # Subtracting the non-linear term to prune ghost branches
        drhodt = unitary_evolution - non_linear_term
        return drhodt

    def evolve(self, rho_0, t_list):
        """
        Integrates the state rho_0 over time array t_list using RK4.
        """
        states = [rho_0]
        dt = t_list[1] - t_list[0]
        rho_current = rho_0

        for i in range(1, len(t_list)):
            t = t_list[i - 1]

            # Standard RK4 Integration steps
            k1 = self._cot_rhs(t, rho_current)
            k2 = self._cot_rhs(t + dt / 2, rho_current + (dt / 2) * k1)
            k3 = self._cot_rhs(t + dt / 2, rho_current + (dt / 2) * k2)
            k4 = self._cot_rhs(t + dt, rho_current + dt * k3)

            rho_next = rho_current + (dt / 6) * (k1 + 2 * k2 + 2 * k3 + k4)

            # Re-normalize to ensure trace preservation (temporary numeric patch)
            rho_next = rho_next / rho_next.tr()

            states.append(rho_next)
            rho_current = rho_next

        return states
