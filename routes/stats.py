import math

from peewee import fn

from models import JapanDestinator, Prefecture, User

MAX_HISTOGRAM_BINS = 1000
MAX_USER_MAX_ITEMS = 1000
MAX_PREF_AVG_ITEMS = 100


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


def build_user_max_distances(
    records: list[tuple[int, str, float | None]],
) -> tuple[list[str], list[float]]:
    if not records:
        return [], []

    max_by_user: dict[int, tuple[str, float]] = {}
    for user_id, user_name, distance_km in records:
        if distance_km is None:
            continue
        if not math.isfinite(distance_km) or distance_km < 0:
            raise ValueError("distance_km must be a finite non-negative number")

        prev = max_by_user.get(user_id)
        if prev is None or distance_km > prev[1]:
            max_by_user[user_id] = (user_name, distance_km)

    if not max_by_user:
        return [], []

    if len(max_by_user) > MAX_USER_MAX_ITEMS:
        raise ValueError(f"too many users: {len(max_by_user)}")

    sorted_items = sorted(
        max_by_user.items(),
        key=lambda item: (-item[1][1], item[1][0], item[0]),
    )
    labels = [name for _, (name, _) in sorted_items]
    values = [round(dist, 1) for _, (_, dist) in sorted_items]
    return labels, values


def get_user_max_distances() -> tuple[list[str], list[float]]:
    query = (
        JapanDestinator.select(
            User.id.alias("user_id"),
            User.name.alias("user_name"),
            fn.MAX(JapanDestinator.distance_km).alias("max_distance"),
        )
        .join(User)
        .where(JapanDestinator.distance_km.is_null(False))
        .group_by(User.id, User.name)
        .dicts()
    )
    records = [
        (row["user_id"], row["user_name"], row["max_distance"])
        for row in query
    ]
    return build_user_max_distances(records)


def build_prefecture_avg_distances(
    records: list[tuple[int, str, float | None]],
) -> tuple[list[str], list[float]]:
    if not records:
        return [], []

    totals_by_pref: dict[int, tuple[str, float, int]] = {}
    for pref_id, pref_name, distance_km in records:
        if distance_km is None:
            continue
        if not math.isfinite(distance_km) or distance_km < 0:
            raise ValueError("distance_km must be a finite non-negative number")

        prev = totals_by_pref.get(pref_id)
        if prev is None:
            totals_by_pref[pref_id] = (pref_name, float(distance_km), 1)
        else:
            totals_by_pref[pref_id] = (
                prev[0],
                prev[1] + float(distance_km),
                prev[2] + 1,
            )

    if not totals_by_pref:
        return [], []

    if len(totals_by_pref) > MAX_PREF_AVG_ITEMS:
        raise ValueError(f"too many prefectures: {len(totals_by_pref)}")

    averages = [
        (pref_id, pref_name, total / count)
        for pref_id, (pref_name, total, count) in totals_by_pref.items()
    ]
    sorted_items = sorted(
        averages,
        key=lambda item: (-item[2], item[1], item[0]),
    )
    labels = [name for _, name, _ in sorted_items]
    values = [round(avg, 1) for _, _, avg in sorted_items]
    return labels, values


def get_prefecture_avg_distances() -> tuple[list[str], list[float]]:
    query = (
        JapanDestinator.select(
            Prefecture.id.alias("pref_id"),
            Prefecture.name.alias("pref_name"),
            fn.AVG(JapanDestinator.distance_km).alias("avg_distance"),
        )
        .join(Prefecture)
        .where(JapanDestinator.distance_km.is_null(False))
        .group_by(Prefecture.id, Prefecture.name)
        .dicts()
    )
    records = [
        (row["pref_id"], row["pref_name"], row["avg_distance"])
        for row in query
    ]
    return build_prefecture_avg_distances(records)