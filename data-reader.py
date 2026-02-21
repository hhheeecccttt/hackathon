import numpy as np

# Load raw percentage data
try:
    data = np.loadtxt('data.txt')
except Exception as e:
    print(f"Error loading data.txt: {e}")
    exit()

# Statistical parameters for Outlier detection
mean = np.mean(data)
std_dev = np.std(data)
z_threshold = 4.0

def classify_state(r):
    # Outlier Detection based on Z-score
    z_score = (r - mean) / std_dev
    if z_score > z_threshold:
        return "OUTLIER_UP"
    if z_score < -z_threshold:
        return "OUTLIER_DOWN"
    
    # Directional Classification
    if r > 0:
        if r > 2.0:
            return "BULL_EXTREME"
        elif 1.5 < r <= 2.0:
            return "BULL_STRONG"
        elif 1.0 < r <= 1.5:
            return "BULL_MODERATE"
        elif 0.5 < r <= 1.0:
            return "BULL_STABLE"
        else:
            return "BULL_QUIET"
    else:
        # Negative values (Bear)
        abs_r = abs(r)
        if abs_r > 2.0:
            return "BEAR_EXTREME"
        elif 1.5 < abs_r <= 2.0:
            return "BEAR_STRONG"
        elif 1.0 < abs_r <= 1.5:
            return "BEAR_MODERATE"
        elif 0.5 < abs_r <= 1.0:
            return "BEAR_STABLE"
        else:
            return "BEAR_QUIET"

# Generate state sequence
state_sequence = [classify_state(r) for r in data]

# Save to granular-data.txt
with open('granular-data.txt', 'w') as f:
    for state in state_sequence:
        f.write(f"{state}\n")

# Summary of distribution
unique, counts = np.unique(state_sequence, return_counts=True)
distribution = dict(zip(unique, counts))

print(f"Classification complete. Processed {len(state_sequence)} entries.")
print("State Distribution:")
for state, count in sorted(distribution.items(), key=lambda item: item[1], reverse=True):
    print(f"{state}: {count}")