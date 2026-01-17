from sqlalchemy.orm import Session
from typing import List, Dict
from app.models.flight import Flight
from app.services.reliability_service import compute_delay, format_hms, calculate_reliability

# ----------------------
# Airport statistics
# ----------------------
def get_airport_stats(db: Session, airport_name: str, date_range: tuple = None) -> Dict:
    """
    Compute airport-level metrics.
    - airport_name: name of airport (case-insensitive, e.g., 'Tunis', 'Paris')
    - date_range: optional tuple (start_date, end_date) in "YYYY-MM-DD"
    """
    query = db.query(Flight).filter(Flight.departure_airport.ilike(f"%{airport_name}%"))
    
    if date_range:
        start, end = date_range
        query = query.filter(Flight.scrape_timestamp >= start, Flight.scrape_timestamp <= end)

    flights = query.all()
    metrics = calculate_reliability(flights)

    # Hourly delay counts
    hourly_counts = [0] * 24
    for f in flights:
        try:
            hour = int(f.scheduled_departure.split(":")[0])
            if compute_delay(f) > 0:
                hourly_counts[hour] += 1
        except Exception:
            continue

    # Calculate delay probability per time window
    total_flights = len(flights)
    def prob_count(hours: List[int]) -> float:
        return round(sum(hourly_counts[h] for h in hours) / total_flights * 100, 2) if total_flights else 0.0

    hourly_delay_probabilities = {
        "morning (5h-12h)": prob_count(list(range(5, 12))),
        "afternoon (12h-18h)": prob_count(list(range(12, 18))),
        "night (18h-5h)": prob_count(list(range(18, 24)) + list(range(0, 5))),
    }

    return {
        "airport_name": airport_name.upper(),
        "total_flights": metrics["total_flights"],
        "average_delay": metrics["average_delay"],
        "average_delay_hms": metrics["average_delay_hms"],
        "reliability_score": metrics["reliability_score"],
        "estimated_lost_hours": metrics["estimated_lost_hours"],
        "peak_delay_hour": hourly_counts.index(max(hourly_counts)) if flights else None,
        "hourly_delay_probabilities": hourly_delay_probabilities
    }
