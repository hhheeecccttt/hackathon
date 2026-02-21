import random
import matplotlib.pyplot as plt
import numpy as np
import streamlit as st

# ---- DATA PROCESSING FUNCTIONS ----

def get_category_index(val, bounds):
    n_states = len(bounds) - 1
    for i in range(n_states):
        if bounds[i] <= val < bounds[i+1]:
            return i
    return n_states - 1

def calculate_log_moves(returns, bounds):
    n_states = len(bounds) - 1
    bin_log_sums = [0.0] * n_states
    bin_counts = [0] * n_states
    
    for val in returns:
        idx = get_category_index(val, bounds)
        bin_log_sums[idx] += np.log(val)
        bin_counts[idx] += 1 
        
    log_moves = []
    for i in range(n_states):
        if bin_counts[i] > 0:
            log_moves.append(bin_log_sums[i] / bin_counts[i])
        else:
            # Handle empty bins by using the log of the boundary midpoint
            if i == 0:
                midpoint = bounds[1]
            elif i == n_states - 1:
                midpoint = bounds[-2]
            else:
                midpoint = (bounds[i] + bounds[i+1]) / 2
            log_moves.append(np.log(midpoint))
            
    return log_moves

def parse_historical_data(file_path):
    try:
        with open(file_path, 'r') as f:
            return [float(v) for v in f.read().splitlines() if v.strip()]
    except FileNotFoundError:
        st.error(f"File {file_path} not found. Ensure the data file exists.")
        return []

def build_transition_matrix(returns, bounds):
    n_states = len(bounds) - 1
    matrix = [[0.0] * n_states for _ in range(n_states)]
    state_sequence = [get_category_index(x, bounds) for x in returns]
    
    for i in range(len(state_sequence) - 1):
        current_state = state_sequence[i]
        next_state = state_sequence[i+1]
        matrix[current_state][next_state] += 1
        
    for i in range(n_states):
        row_sum = sum(matrix[i])
        if row_sum > 0:
            matrix[i] = [x / row_sum for x in matrix[i]]
        else:
            matrix[i][i] = 1.0
    return matrix

# ---- SIMULATION ENGINE ----

def run_simulation(steps, transition_matrix, log_moves):
    current_row = len(transition_matrix) // 2
    log_value = 0.0
    values = []

    for _ in range(steps):
        weights = transition_matrix[current_row]
        random_index = random.choices(
            range(len(weights)),
            weights=weights,
            k=1
        )[0]

        log_value += log_moves[random_index]
        values.append(np.exp(log_value))
        current_row = random_index

    return values

# ---- MAIN EXECUTION ----

boundaries = [
    float('-inf'), 0.970, 0.980, 0.985, 0.990, 0.991, 0.992, 0.993, 0.994, 0.995, 0.996, 0.997, 0.998, 0.999, 
    1.000, 1.001, 1.002, 1.003, 1.004, 1.005, 1.006, 1.007, 1.008, 1.009, 1.010, 1.015, 1.020, 1.030, float('inf')
]

# Initialization
historical_returns = parse_historical_data('data.txt')

if historical_returns:
    transition_matrix = build_transition_matrix(historical_returns, boundaries)
    log_moves = calculate_log_moves(historical_returns, boundaries)

    # ---- STREAMLIT UI ----
    st.title("📈 Markov Chain Stock Simulator")

    steps = st.slider("Number of Days", 100, 5000, 1825)
    runs = st.slider("Number of Simulations", 1, 50, 5)
    show_heatmap = st.checkbox("Show Transition Matrix Heatmap")

    if st.button("Run Simulation"):
        fig, ax = plt.subplots(figsize=(10, 5))
        final_values = []

        for _ in range(runs):
            sim_values = run_simulation(steps, transition_matrix, log_moves)
            ax.plot(sim_values, alpha=0.6)
            final_values.append(sim_values[-1])

        ax.set_title("Simulated Stock Paths (Log-Normal Returns)")
        ax.set_xlabel("Time Step")
        ax.set_ylabel("Price Multiplier")
        ax.axhline(1.0, color='black', linestyle='--', alpha=0.3)
        st.pyplot(fig)

        st.subheader("📊 Statistics")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Mean Final Value", f"{np.mean(final_values):.4f}")
            st.metric("Median Final Value", f"{np.median(final_values):.4f}")
        with col2:
            st.metric("Max Final Value", f"{np.max(final_values):.4f}")
            st.metric("Min Final Value", f"{np.min(final_values):.4f}")

    if show_heatmap:
        st.subheader("🔥 Transition Matrix Heatmap")
        matrix_np = np.array(transition_matrix)
        
        fig2, ax2 = plt.subplots(figsize=(10, 8))
        im = ax2.imshow(matrix_np, cmap='viridis')
        plt.colorbar(im)
        ax2.set_xlabel("Next State Index")
        ax2.set_ylabel("Current State Index")
        st.pyplot(fig2)