import math

from models import JapanDestinator

MAX_HISTOGRAM_BINS = 1000


def build_distance_histogram(
    distances: list[float],
    step_km: int = 200,
) -> tuple[list[str], list[int]]:
    if step_km <= 0:
        raise ValueError("step_km must be positive")
    if not distances:
        return [], []
    if any(not math.isfinite(dist) or dist < 0 for dist in distances):
        raise ValueError("distances must be finite non-negative numbers")

    max_dist = max(distances)
    bin_count = int(max_dist // step_km) + 1
    if bin_count > MAX_HISTOGRAM_BINS:
        raise ValueError(f"too many histogram bins: {bin_count}")

    upper_bound = bin_count * step_km
    edges = list(range(0, upper_bound + step_km, step_km))
    counts = [0] * bin_count

    for dist in distances:
        idx = min(int(dist // step_km), len(counts) - 1)
        counts[idx] += 1

    labels = [f"{edges[i]}–{edges[i + 1]}km" for i in range(len(counts))]
    return labels, counts


def get_distance_histogram(step_km: int = 200) -> tuple[list[str], list[int]]:
    distances = [
        row.distance_km
        for row in JapanDestinator.select(JapanDestinator.distance_km)
        if row.distance_km is not None
    ]
    return build_distance_histogram(distances, step_km=step_km)