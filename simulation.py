import random
import matplotlib.pyplot as plt
import numpy as np
import streamlit as st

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
        return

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

boundaries = [
    float('-inf'), 0.970, 0.980, 0.985, 0.990, 0.991, 0.992, 0.993, 0.994, 0.995, 0.996, 0.997, 0.998, 0.999, 
    1.000, 1.001, 1.002, 1.003, 1.004, 1.005, 1.006, 1.007, 1.008, 1.009, 1.010, 1.015, 1.020, 1.030, float('inf')
]

st.title("Stock Market Simulator/Predictor ft. Markov Chains")

dataset_option = st.radio(
    "Select Historical Dataset:",
    ("NASDAQ", "S&P 500", "Dow Jones"),
    horizontal=True
)

file_map = {
    "NASDAQ": "nasdaq_data.txt",
    "S&P 500": "sp_500_data.txt",
    "Dow Jones": "dow_data.txt"
}
selected_file = file_map[dataset_option]

historical_returns = parse_historical_data(selected_file)

if historical_returns:
    transition_matrix = build_transition_matrix(historical_returns, boundaries)
    log_moves = calculate_log_moves(historical_returns, boundaries)

    steps = st.slider("Number of Days", 100, 5000, 250)
    runs = st.slider("Number of Simulations", 1, 50, 5)

    if st.button("Run Simulation"):
        fig, ax = plt.subplots(figsize=(10, 5))
        final_values = []

        for _ in range(runs):
            sim_values = run_simulation(steps, transition_matrix, log_moves)
            ax.plot(sim_values, alpha=0.6)
            final_values.append(sim_values[-1])

        ax.set_title(f"Generated Paths for {dataset_option}")
        ax.set_xlabel("Day")
        ax.set_ylabel("Price")
        ax.axhline(1.0, color='black', linestyle='--', alpha=0.3)
        st.pyplot(fig)

        st.subheader(f"{dataset_option} stats for nerds")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Mean Return", f"{np.mean(final_values):.4f}")
            st.metric("Median Return", f"{np.median(final_values):.4f}")
        with col2:
            st.metric("Max Return", f"{np.max(final_values):.4f}")
            st.metric("Min Return", f"{np.min(final_values):.4f}")

    if True:
        st.subheader(f"HEATMAP for {dataset_option}")
        matrix_np = np.array(transition_matrix)
        
        axis_labels = []
        for i in range(len(boundaries) - 1):
            lower = boundaries[i]
            upper = boundaries[i+1]
            
            if lower == float('-inf'):
                label = f"< {(upper - 1) * 100 -1:.1f}%"
            elif upper == float('inf'):
                label = f"> {(lower - 1) * 100 +1:.1f}%"
            else:
                l_pct = (lower - 1) * 100
                u_pct = (upper - 1) * 100
                label = f"{l_pct:.1f}%"
            axis_labels.append(label)

        fig2, ax2 = plt.subplots(figsize=(12, 10))

        im = ax2.imshow(matrix_np, cmap='binary')
        plt.colorbar(im, label='Probability')

        ticks = np.arange(len(axis_labels))
        ax2.set_xticks(ticks)
        ax2.set_yticks(ticks)
        
        ax2.set_xticklabels(axis_labels, rotation=90, fontsize=10)
        ax2.set_yticklabels(axis_labels, fontsize=10)

        ax2.set_xlabel("Predicted Change")
        ax2.set_ylabel("Current Day Change")
        
        st.pyplot(fig2)