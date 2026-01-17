from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List, Dict
from app.models.flight import Flight

# -------------------------
# Helper to compute delay
# -------------------------
def compute_delay(flight: Flight) -> int:
    """
    Compute the delay in minutes between scheduled and estimated departure.
    Handles crossing midnight: if estimated < scheduled, assume next day.
    Always non-negative. Returns 0 if invalid.
    """
    try:
        fmt = "%H:%M"
        sched = datetime.strptime(flight.scheduled_departure, fmt)
        est = datetime.strptime(flight.estimated_departure, fmt)

        if est < sched:
            est += timedelta(days=1)

        delta_seconds = (est - sched).total_seconds()
        return max(0, int(delta_seconds / 60))  # minutes
    except Exception:
        return 0

# -------------------------
# Helper to format minutes into H:M:S
# -------------------------
def format_hms(minutes: float) -> str:
    total_seconds = int(minutes * 60)
    h = total_seconds // 3600
    m = (total_seconds % 3600) // 60
    s = total_seconds % 60
    return f"{h}h {m}m {s}s"

# -------------------------
# Helper to extract city from "City (CODE)"
# -------------------------
def get_city_from_airport(airport_str: str) -> str:
    if "(" in airport_str:
        return airport_str.split("(")[0].strip()
    return airport_str.strip()

# -------------------------
# Reliability calculation
# -------------------------
def calculate_reliability(flights: List[Flight]) -> Dict:
    if not flights:
        return {
            "total_flights": 0,
            "on_time_count": 0,
            "average_delay": 0.0,
            "average_delay_hms": "0h 0m 0s",
            "reliability_score": 0.0,
            "estimated_lost_hours": 0.0
        }

    total = len(flights)
    delays = [compute_delay(f) for f in flights]
    on_time = sum(1 for d in delays if d == 0)
    avg_delay = sum(delays) / total
    avg_delay_hms = format_hms(avg_delay)
    reliability_score = max(0, 100 - avg_delay)
    lost_hours = sum(delays) / 60

    for f, d in zip(flights, delays):
        if f.delay_minutes != d:
            f.delay_minutes = d

    return {
        "total_flights": total,
        "on_time_count": on_time,
        "average_delay": round(avg_delay, 2),
        "average_delay_hms": avg_delay_hms,
        "reliability_score": round(reliability_score, 2),
        "estimated_lost_hours": round(lost_hours, 2)
    }

# -------------------------
# DB retrieval helpers
# -------------------------
def get_flights_by_number(db: Session, flight_number: str) -> List[Flight]:
    return (
        db.query(Flight)
        .filter(Flight.flight_number == flight_number)
        .order_by(Flight.scrape_timestamp.desc())
        .all()
    )

def get_hourly_delay_stats(flights: List[Flight]) -> Dict[str, float]:
    slots = {"morning": 0, "afternoon": 0, "night": 0}
    total = len(flights)
    if total == 0:
        return {k: 0.0 for k in slots}

    for f in flights:
        try:
            hour = int(f.scheduled_departure.split(":")[0])
        except Exception:
            continue

        slot = (
            "morning" if 5 <= hour < 12 else
            "afternoon" if 12 <= hour < 18 else
            "night"
        )

        if compute_delay(f) > 0:
            slots[slot] += 1

    for k in slots:
        slots[k] = round(slots[k] / total * 100, 2)

    return slots

def get_airport_stats(db: Session, airport_name: str, date_range: tuple = None) -> dict:
    """
    Compute metrics for flights departing from a given airport city name.
    Optional date_range = (start_date, end_date) as strings "YYYY-MM-DD".
    """
    airport_name = airport_name.lower().strip()
    query = db.query(Flight).filter(
        Flight.departure_airport.ilike(f"%{airport_name}%")
    )
    if date_range:
        start, end = date_range
        query = query.filter(Flight.scrape_timestamp >= start, Flight.scrape_timestamp <= end)

    flights = query.all()
    metrics = calculate_reliability(flights)

    peak_hour_counts = [0] * 24
    for f in flights:
        try:
            hour = int(f.scheduled_departure.split(":")[0])
            if compute_delay(f) > 0:
                peak_hour_counts[hour] += 1
        except Exception:
            continue
    peak_hour = peak_hour_counts.index(max(peak_hour_counts)) if flights else None

    return {
        "total_flights": metrics["total_flights"],
        "average_delay": metrics["average_delay"],
        "average_delay_hms": metrics["average_delay_hms"],
        "reliability_score": metrics["reliability_score"],
        "estimated_lost_hours": metrics["estimated_lost_hours"],
        "peak_delay_hour": peak_hour
    }

def calculate_line_reliability(flights: List[Flight]) -> Dict:
    if not flights:
        return {
            "total_flights": 0,
            "average_delay": 0.0,
            "average_delay_hms": "0h 0m 0s",
            "reliability_score": 0.0,
            "last_updated": None
        }

    delays = [compute_delay(f) for f in flights]
    avg_delay = sum(delays) / len(delays)
    avg_delay_hms = format_hms(avg_delay)
    reliability_score = max(0, 100 - avg_delay)
    last_updated = max(f.scrape_timestamp for f in flights)

    return {
        "total_flights": len(flights),
        "average_delay": round(avg_delay, 2),
        "average_delay_hms": avg_delay_hms,
        "reliability_score": round(reliability_score, 2),
        "last_updated": last_updated
    }

# -------------------------
# Airport statistics
# -------------------------
def calculate_airport_stats(flights: List[Flight]) -> Dict:
    """
    Calculate airport metrics (total flights, avg delay, reliability score, peak hour)
    """
    if not flights:
        return {
            "total_flights": 0,
            "average_delay": 0.0,
            "average_delay_hms": "0h 0m 0s",
            "reliability_score": 0.0,
            "estimated_lost_hours": 0.0,
            "peak_delay_hour": None
        }

    total = len(flights)
    delays = [compute_delay(f) for f in flights]
    avg_delay = sum(delays) / total
    avg_delay_hms = format_hms(avg_delay)
    reliability_score = max(0, 100 - avg_delay)
    lost_hours = sum(delays) / 60

    # Peak delay hour
    peak_hour_counts = [0] * 24
    for f in flights:
        try:
            hour = int(f.scheduled_departure.split(":")[0])
            if compute_delay(f) > 0:
                peak_hour_counts[hour] += 1
        except Exception:
            continue
    peak_hour = peak_hour_counts.index(max(peak_hour_counts)) if flights else None

    return {
        "total_flights": total,
        "average_delay": round(avg_delay, 2),
        "average_delay_hms": avg_delay_hms,
        "reliability_score": round(reliability_score, 2),
        "estimated_lost_hours": round(lost_hours, 2),
        "peak_delay_hour": peak_hour
    }

# -------------------------
# Airport database retrieval
# -------------------------
def get_flights_by_airport(db: Session, airport_name: str, departure=True) -> List[Flight]:
    """
    Retrieve flights either departing from or arriving to a given airport.
    Case-insensitive for airport_name.
    """
    if departure:
        return db.query(Flight).filter(
            Flight.departure_airport.ilike(f"%{airport_name}%")
        ).all()
    else:
        return db.query(Flight).filter(
            Flight.arrival_airport.ilike(f"%{airport_name}%")
        ).all()