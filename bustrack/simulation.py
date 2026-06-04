import math
from datetime import datetime, timezone

from apscheduler.schedulers.background import BackgroundScheduler

from . import models
from .database import SessionLocal


EARTH_RADIUS_KM = 6371.0
TICK_SECONDS = 5


def haversine_distance_km(
    lat1: float, lng1: float, lat2: float, lng2: float
) -> float:
    lat1_rad = math.radians(lat1)
    lng1_rad = math.radians(lng1)
    lat2_rad = math.radians(lat2)
    lng2_rad = math.radians(lng2)

    dlat = lat2_rad - lat1_rad
    dlng = lng2_rad - lng1_rad

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlng / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return EARTH_RADIUS_KM * c


def _ordered_stops(db, route_id: int) -> list[models.Stop]:
    return (
        db.query(models.Stop)
        .filter(models.Stop.route_id == route_id)
        .order_by(models.Stop.sequence)
        .all()
    )


def _normalize_segments(bus: models.Bus, stops: list[models.Stop]) -> tuple[int, int]:
    if len(stops) < 2:
        return 0, 0

    start_index = bus.current_segment_start
    end_index = bus.current_segment_end
    if start_index < 0 or end_index < 0 or start_index >= len(stops) or end_index >= len(stops):
        return 0, 1
    if start_index == end_index:
        return start_index, (start_index + 1) % len(stops)
    return start_index, end_index


def _move_toward_stop(bus: models.Bus, next_stop: models.Stop, distance_km: float) -> None:
    distance_remaining = haversine_distance_km(
        bus.current_lat,
        bus.current_lng,
        next_stop.latitude,
        next_stop.longitude,
    )
    if distance_remaining <= 0:
        bus.current_lat = next_stop.latitude
        bus.current_lng = next_stop.longitude
        return

    progress = min(distance_km / distance_remaining, 1.0)
    bus.current_lat += (next_stop.latitude - bus.current_lat) * progress
    bus.current_lng += (next_stop.longitude - bus.current_lng) * progress


def update_bus_positions(db) -> None:
    buses = db.query(models.Bus).all()
    now = datetime.now(timezone.utc)

    for bus in buses:
        stops = _ordered_stops(db, bus.route_id)
        if len(stops) < 2:
            bus.last_updated = now
            continue

        start_index, end_index = _normalize_segments(bus, stops)
        bus.current_segment_start = start_index
        bus.current_segment_end = end_index

        next_stop = stops[end_index]
        distance_remaining = haversine_distance_km(
            bus.current_lat,
            bus.current_lng,
            next_stop.latitude,
            next_stop.longitude,
        )
        distance_this_tick = bus.speed_kmh * (TICK_SECONDS / 3600)

        if distance_this_tick >= distance_remaining:
            bus.current_lat = next_stop.latitude
            bus.current_lng = next_stop.longitude

            if end_index == len(stops) - 1:
                first_stop = stops[0]
                bus.current_lat = first_stop.latitude
                bus.current_lng = first_stop.longitude
                bus.current_segment_start = 0
                bus.current_segment_end = 1
            else:
                bus.current_segment_start = end_index
                bus.current_segment_end = end_index + 1
        else:
            _move_toward_stop(bus, next_stop, distance_this_tick)

        bus.last_updated = now

    db.commit()


def calculate_eta(bus: models.Bus, stops: list[models.Stop]) -> list[dict]:
    if len(stops) < 2 or bus.speed_kmh <= 0:
        return []

    _, end_index = _normalize_segments(bus, stops)
    stop_count = len(stops)
    upcoming_indices = [
        (end_index + offset) % stop_count for offset in range(stop_count - 1)
    ]

    eta_items = []
    cumulative_distance = 0.0
    current_lat = bus.current_lat
    current_lng = bus.current_lng

    for stop_index in upcoming_indices:
        stop = stops[stop_index]
        cumulative_distance += haversine_distance_km(
            current_lat,
            current_lng,
            stop.latitude,
            stop.longitude,
        )
        eta_items.append(
            {
                "stop_id": stop.id,
                "stop_name": stop.name,
                "eta_minutes": round(
                    (cumulative_distance / bus.speed_kmh) * 60 + bus.delay_offset,
                    2,
                ),
            }
        )
        current_lat = stop.latitude
        current_lng = stop.longitude

    return eta_items


def _run_update_job() -> None:
    db = SessionLocal()
    try:
        update_bus_positions(db)
    finally:
        db.close()


def start_simulation(app) -> None:
    scheduler = getattr(app.state, "scheduler", None)
    if scheduler and scheduler.running:
        return

    scheduler = BackgroundScheduler()
    scheduler.add_job(
        _run_update_job,
        "interval",
        seconds=TICK_SECONDS,
        id="update_bus_positions",
        replace_existing=True,
    )
    scheduler.start()
    app.state.scheduler = scheduler


def stop_simulation(app) -> None:
    scheduler = getattr(app.state, "scheduler", None)
    if scheduler and scheduler.running:
        scheduler.shutdown(wait=False)
