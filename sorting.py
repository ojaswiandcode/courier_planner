"""Phase 2a - Merge sort (stable, O(n log n) in best/average/worst case)."""


def merge_sort(items, key):
    """Return a new list sorted ascending by key(item). Stable."""
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    left, right = merge_sort(items[:mid], key), merge_sort(items[mid:], key)
    merged, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        # '<=' takes from the left on ties -> stability
        if key(left[i]) <= key(right[j]):
            merged.append(left[i]); i += 1
        else:
            merged.append(right[j]); j += 1
    merged.extend(left[i:]); merged.extend(right[j:])
    return merged


def sort_parcels(parcels):
    """Earliest deadline first; ties -> higher priority first; then lighter first."""
    return merge_sort(parcels, key=lambda p: (p.deadline, -p.priority, p.weight))
