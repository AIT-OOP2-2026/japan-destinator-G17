import math

from peewee import fn

from models import JapanDestinator, Prefecture, User

MAX_HISTOGRAM_BINS = 1000
MAX_USER_MAX_ITEMS = 1000
MAX_PREF_AVG_ITEMS = 100


def _validate_distance(distance_km: float | None) -> float | None:
    if distance_km is None:
        return None
    if not math.isfinite(distance_km) or distance_km < 0:
        raise ValueError("distance_km must be a finite non-negative number")
    return float(distance_km)


def _format_metric_ranking(
    entries: dict[int, tuple[str, float]],
    *,
    max_items: int,
    limit_label: str,
) -> tuple[list[str], list[float]]:
    if not entries:
        return [], []
    if len(entries) > max_items:
        raise ValueError(f"too many {limit_label}: {len(entries)}")

    sorted_items = sorted(
        entries.items(),
        key=lambda item: (-item[1][1], item[1][0], item[0]),
    )
    labels = [name for _, (name, _) in sorted_items]
    values = [round(value, 1) for _, (_, value) in sorted_items]
    return labels, values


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
        validated = _validate_distance(distance_km)
        if validated is None:
            continue

        prev = max_by_user.get(user_id)
        if prev is None or validated > prev[1]:
            max_by_user[user_id] = (user_name, validated)

    return _format_metric_ranking(
        max_by_user,
        max_items=MAX_USER_MAX_ITEMS,
        limit_label="users",
    )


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


def build_prefecture_stats(
    records: list[tuple[int, str, float | None, int | None]],
) -> tuple[list[str], list[float], list[int]]:
    if not records:
        return [], [], []

    totals_by_pref: dict[int, tuple[str, float, int]] = {}
    for pref_id, pref_name, distance_km, record_count in records:
        validated = _validate_distance(distance_km)
        if validated is None:
            continue

        count = 1 if record_count is None else record_count
        if count < 0:
            raise ValueError("record_count must be non-negative")

        prev = totals_by_pref.get(pref_id)
        if prev is None:
            totals_by_pref[pref_id] = (pref_name, validated * count, count)
        else:
            totals_by_pref[pref_id] = (
                prev[0],
                prev[1] + validated * count,
                prev[2] + count,
            )

    if not totals_by_pref:
        return [], [], []

    averages = {
        pref_id: (pref_name, total / count)
        for pref_id, (pref_name, total, count) in totals_by_pref.items()
        if count > 0
    }
    labels, values = _format_metric_ranking(
        averages,
        max_items=MAX_PREF_AVG_ITEMS,
        limit_label="prefectures",
    )
    sorted_prefs = sorted(
        totals_by_pref.items(),
        key=lambda item: (-item[1][1] / item[1][2], item[1][0], item[0]),
    )
    counts = [count for _, (_, _, count) in sorted_prefs]
    return labels, values, counts


def build_prefecture_avg_distances(
    records: list[tuple[int, str, float | None]],
) -> tuple[list[str], list[float]]:
    normalized = [
        (pref_id, pref_name, dist, 1) for pref_id, pref_name, dist in records
    ]
    labels, values, _ = build_prefecture_stats(normalized)
    return labels, values


def get_prefecture_stats() -> tuple[list[str], list[float], list[int]]:
    query = (
        JapanDestinator.select(
            Prefecture.id.alias("pref_id"),
            Prefecture.name.alias("pref_name"),
            fn.AVG(JapanDestinator.distance_km).alias("avg_distance"),
            fn.COUNT(JapanDestinator.id).alias("record_count"),
        )
        .join(Prefecture)
        .where(JapanDestinator.distance_km.is_null(False))
        .group_by(Prefecture.id, Prefecture.name)
        .dicts()
    )
    records = [
        (
            row["pref_id"],
            row["pref_name"],
            row["avg_distance"],
            row["record_count"],
        )
        for row in query
    ]
    return build_prefecture_stats(records)


def get_prefecture_avg_distances() -> tuple[list[str], list[float]]:
    labels, values, _ = get_prefecture_stats()
    return labels, values