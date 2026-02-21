import random
import numpy as np

boundaries = [
    float('-inf'), 0.970, 0.980, 0.985, 0.990, 0.991, 0.992, 0.993, 0.994, 0.995, 0.996, 0.997, 0.998, 0.999, 
    1.000, 1.001, 1.002, 1.003, 1.004, 1.005, 1.006, 1.007, 1.008, 1.009, 1.010, 1.015, 1.020, 1.030, float('inf')
]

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
            midpoint = (bounds[i] + bounds[i+1]) / 2 if i > 0 and i < n_states-1 else 1.0
            log_moves.append(np.log(midpoint))
            
    return log_moves

def parse_historical_data(file_path):
    with open(file_path, 'r') as f:
        return [float(v) for v in f.read().splitlines() if v.strip()]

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

historical_returns = parse_historical_data('data.txt')
s2 = build_transition_matrix(historical_returns, boundaries)

log_moves = calculate_log_moves(historical_returns, boundaries)

log_value = 0.0
current_row = 13

for i in range(250):
    weights = s2[current_row]
    random_index = random.choices(range(len(weights)), weights=weights, k=1)[0]
    
    log_value += log_moves[random_index]
    
    current_multiplier = np.exp(log_value)
    
    current_row = random_index
    print(f"{i}, {current_multiplier:.4f}")