previousValue = 0

numBins = 30
coef = [[0] * numBins for _ in range(numBins)]
binEdges = [-10, -8, -6, -4, -3, -2, -1.5, -1, -0.75, -0.5, -0.4, -0.3, -0.2, -0.1, 0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.75, 1, 1.5, 2, 3, 4, 6, 8, 10]

def categorize(value):
    if value <= binEdges[0]:
        return 0
    if value >= binEdges[-1]:
        return numBins - 1
    for i in range(len(binEdges)-1):
        if binEdges[i] <= value < binEdges[i+1]:
            return i

def normalize(array):
    for i, row in enumerate(array):
        rowSum = sum(row)
        if rowSum == 0:
            uniformProbability = 1 / len(row)
            array[i] = [uniformProbability] * len(row)
        else:
            array[i] = [value / rowSum for value in row]
    for i, row in enumerate(array):
        for j, num in enumerate(row):
            array[i][j] = round(num, 2)
    
    return array
        

with open("ALL_CHANGES.txt", "r") as data:
    for entry in data:
        move = float(entry.strip())
        coef[previousValue][categorize(move)] += 1;
        previousValue = categorize(move)
    coef = normalize(coef)

print(coef)



