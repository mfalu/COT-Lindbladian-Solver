import numpy as np
import matplotlib.pyplot as plt
import os

# --- Fundamental COT Constants ---
PHI_C = 3.83e69  # Critical Complexity Threshold (m^-2)
A_CHIP = 1e-4  # Proper area of a 1 cm^2 superconducting processor (m^2)
K_STIFFNESS = 5e-68  # Sigmoid stiffness parameter k (tuned for macro-scaling)

# --- Standard Physical Constants ---
T2_ENV = 100e-6  # Baseline environmental decoherence time (100 us)
T_PLANCK = 5.39e-44  # Planck time (s) - The ultimate coherence floor

def topological_inertia(N, A_spatial):
    """
    Calculates the Topological Inertia \Phi(N) for a maximally entangled GHZ state.
    Equation: \Phi(N) = (2^N * ln(2)) / A_spatial
    """
    # Using float64 allows calculation up to roughly N=1023 before overflow
    return ((2.0 ** N) * np.log(2)) / A_spatial

def sigmoid_barrier(phi, phi_c, k):
    """
    The Exponential Probability Barrier driving the Topological Phase Transition.
    Equation: \sigma(\Phi) = 1 / (1 + exp(-k * (\Phi - \Phi_c)))
    """
    exponent = -k * (phi - phi_c)
    # Clip exponent to avoid numpy overflow warnings
    exponent = np.clip(exponent, -700, 700)
    return 1.0 / (1.0 + np.exp(exponent))

def compute_effective_coherence(N_array):
    """
    Models the effective T2 time. As \sigma -> 1, the system is forced 
    from the fluid quantum phase into the solid classical history.
    """
    t2_effective = []
    phi_values = []

    for N in N_array:
        phi_n = topological_inertia(N, A_CHIP)
        sigma = sigmoid_barrier(phi_n, PHI_C, K_STIFFNESS)

        # Subtractive interaction: standard T2 is pruned by the Selection Operator
        t2_eff = T2_ENV * (1 - sigma) + T_PLANCK * sigma

        t2_effective.append(t2_eff)
        phi_values.append(phi_n)

    return np.array(t2_effective), np.array(phi_values)

# --- Simulation Execution & Plotting ---
if __name__ == "__main__":
    print("Initializing Causal Optimization Scaling Simulation...")

    # Generate an array of N from 1 to 230 qubits
    N_qubits = np.linspace(1, 230, 1000)

    # Compute the theoretical coherence limits
    T2_array, Phi_array = compute_effective_coherence(N_qubits)

    # Find the exact Ncrit where T2 drops by 50%
    N_crit_idx = np.argmin(np.abs(T2_array - (T2_ENV / 2)))
    N_crit_observed = N_qubits[N_crit_idx]

    print(f"Simulation Complete. Complexity Wall observed at N ≈ {N_crit_observed:.2f}")

    # --- Generate Professional Academic Plot ---
    plt.style.use('seaborn-v0_8-whitegrid')
    fig, ax1 = plt.subplots(figsize=(10, 6))

    color1 = 'tab:blue'
    ax1.set_xlabel('Number of Entangled Qubits ($N$)', fontsize=14)
    ax1.set_ylabel('Effective Coherence Time $T_2$ (seconds)', color=color1, fontsize=14)
    ax1.plot(N_qubits, T2_array, color=color1, linewidth=2.5, label='COT Predicted $T_2$')
    ax1.tick_params(axis='y', labelcolor=color1)
    ax1.set_yscale('log')
    ax1.set_ylim(1e-45, 1e-3)

    # Add the vertical threshold line
    plt.axvline(x=218, color='red', linestyle='--', linewidth=2, label=r'Critical Threshold $N_{crit} \approx 218$')

    # Annotations
    plt.text(180, 1e-10, 'Quantum Phase\n(Unitary RAM)', fontsize=12, color='green', ha='center')
    plt.text(225, 1e-10, 'Classical Phase\n(ROM Storage)', fontsize=12, color='purple', ha='left')

    fig.tight_layout()
    plt.title('Causal Optimization Theory: $T_2$ Coherence Collapse vs Qubit Scaling', fontsize=16, fontweight='bold')
    ax1.legend(loc='upper right', fontsize=12)

    # Save the figure for the README
    save_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'docs')
    os.makedirs(save_dir, exist_ok=True)
    save_path = os.path.join(save_dir, 'Complexity_Wall_Plot.png')
    
    plt.savefig(save_path, dpi=300)
    print(f"Plot saved to: {save_path}")
