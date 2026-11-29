"""Phase 2b - 0/1 Knapsack by Dynamic Programming (box / van filling)."""


def knapsack(parcels, capacity):
    """Choose the subset of parcels with maximum total value whose total weight
    is <= capacity. Time O(n*W), space O(n*W) (table kept for evidence/backtracking).

    dp[i][c] = best value using the first i parcels with capacity c.
    Returns (best_value, chosen_parcels, dp_table).
    """
    n = len(parcels)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        w, v = parcels[i - 1].weight, parcels[i - 1].value
        for c in range(capacity + 1):
            dp[i][c] = dp[i - 1][c]                       # skip parcel i
            if w <= c and dp[i - 1][c - w] + v > dp[i][c]:
                dp[i][c] = dp[i - 1][c - w] + v           # take parcel i
    # Backtrack to recover which parcels were taken
    chosen, c = [], capacity
    for i in range(n, 0, -1):
        if dp[i][c] != dp[i - 1][c]:
            chosen.append(parcels[i - 1])
            c -= parcels[i - 1].weight
    chosen.reverse()
    return dp[n][capacity], chosen, dp
