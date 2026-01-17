from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.flight import Flight
from app.schemas.airport_schema import AirportStats, TopAirports
from app.services.airport_service import get_airport_stats

router = APIRouter()

# ----------------------
# Airport statistics by name
# ----------------------
@router.get(
    "/airports/stats/{airport_name}",
    response_model=AirportStats,
    summary="Airport statistics",
    description="Retrieve delay and reliability statistics for a given departure airport.",
    responses={
        200: {"description": "Airport statistics retrieved successfully"},
        404: {"description": "No flights found for this airport"}
    }
)
def airport_stats(
    airport_name: str,
    db: Session = Depends(get_db)
):
    metrics = get_airport_stats(db, airport_name)
    if not metrics or metrics["total_flights"] == 0:
        raise HTTPException(status_code=404, detail="No flights found for this airport")

    return AirportStats(
        airport_name=metrics["airport_name"],
        total_flights=metrics["total_flights"],
        average_delay=metrics["average_delay"],
        average_delay_hms=metrics["average_delay_hms"],
        reliability_score=metrics["reliability_score"],
        estimated_lost_hours=metrics["estimated_lost_hours"],
        peak_delay_hour=metrics["peak_delay_hour"]
    )

# ----------------------
# Top reliable airports
# ----------------------
@router.get(
    "/airports/top-reliable",
    response_model=List[TopAirports],
    summary="Top reliable airports",
    description="Retrieve the top 5 departure airports with the highest reliability scores.",
    responses={
        200: {"description": "Top reliable airports retrieved successfully"}
    }
)
def top_reliable_airports(db: Session = Depends(get_db)):
    flights = db.query(Flight).all()
    airport_dict = {}

    for f in flights:
        name = f.departure_airport.split("(")[0].strip().lower()
        airport_dict.setdefault(name, []).append(f)

    results = []
    for name, fls in airport_dict.items():
        metrics = get_airport_stats(db, name)
        results.append(
            TopAirports(
                airport_name=name.title(),
                average_delay=metrics["average_delay"],
                average_delay_hms=metrics["average_delay_hms"],
                reliability_score=metrics["reliability_score"]
            )
        )

    results.sort(key=lambda x: x.reliability_score, reverse=True)
    return results[:5]

# ----------------------
# Top delayed airports
# ----------------------
@router.get(
    "/airports/top-delayed",
    response_model=List[TopAirports],
    summary="Top delayed airports",
    description="Retrieve the top 5 departure airports with the highest average delays.",
    responses={
        200: {"description": "Top delayed airports retrieved successfully"}
    }
)
def top_delayed_airports(db: Session = Depends(get_db)):
    flights = db.query(Flight).all()
    airport_dict = {}

    for f in flights:
        name = f.departure_airport.split("(")[0].strip().lower()
        airport_dict.setdefault(name, []).append(f)

    results = []
    for name, fls in airport_dict.items():
        metrics = get_airport_stats(db, name)
        results.append(
            TopAirports(
                airport_name=name.title(),
                average_delay=metrics["average_delay"],
                average_delay_hms=metrics["average_delay_hms"],
                reliability_score=metrics["reliability_score"]
            )
        )

    results.sort(key=lambda x: x.average_delay, reverse=True)
    return results[:5]

# ----------------------
# Hourly delay distribution
# ----------------------
@router.get(
    "/airports/hourly-delays/{airport_name}",
    summary="Hourly delay distribution",
    description="Retrieve delay probabilities by time window (morning, afternoon, night) for a given airport.",
    responses={
        200: {"description": "Hourly delay distribution retrieved successfully"},
        404: {"description": "No flights found for this airport"}
    }
)
def hourly_delays(
    airport_name: str,
    db: Session = Depends(get_db)
):
    metrics = get_airport_stats(db, airport_name)
    if not metrics or metrics["total_flights"] == 0:
        raise HTTPException(status_code=404, detail="No flights found for this airport")

    return {
        "airport_name": metrics["airport_name"],
        "hourly_delay_probabilities": metrics["hourly_delay_probabilities"]
    }

