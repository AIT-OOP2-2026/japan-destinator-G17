from peewee import fn

from models import JapanDestinator, User


def build_distance_histogram(
    distances: list[float],
    step_km: int = 200,
) -> tuple[list[str], list[int]]:
    if step_km <= 0:
        raise ValueError("step_km must be positive")
    if not distances:
        return [], []
    if any(dist < 0 for dist in distances):
        raise ValueError("distances must be non-negative")

    max_dist = max(distances)
    upper_bound = (int(max_dist // step_km) + 1) * step_km
    edges = list(range(0, upper_bound + step_km, step_km))
    counts = [0] * (len(edges) - 1)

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


def build_user_max_distances(
    records: list[tuple[str, float]],
) -> tuple[list[str], list[float]]:
    max_by_user: dict[str, float] = {}
    for user_name, distance_km in records:
        if distance_km is None:
            continue
        if distance_km < 0:
            raise ValueError("distance_km must be non-negative")
        current = max_by_user.get(user_name)
        if current is None or distance_km > current:
            max_by_user[user_name] = float(distance_km)

    sorted_items = sorted(
        max_by_user.items(),
        key=lambda item: item[1],
        reverse=True,
    )
    labels = [name for name, _ in sorted_items]
    values = [round(dist, 1) for _, dist in sorted_items]
    return labels, values


def get_user_max_distances() -> tuple[list[str], list[float]]:
    query = (
        JapanDestinator.select(
            User.name,
            fn.MAX(JapanDestinator.distance_km).alias("max_distance"),
        )
        .join(User)
        .where(JapanDestinator.distance_km.is_null(False))
        .group_by(User.id, User.name)
    )
    records = [(row.user.name, row.max_distance) for row in query]
    return build_user_max_distances(records)