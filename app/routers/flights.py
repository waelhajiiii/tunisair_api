from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.flight import Flight
from app.schemas.flight_schema import FlightPublic
from app.schemas.reliability_schema import LineReliability, TopLines
from app.services.reliability_service import calculate_line_reliability, get_city_from_airport

router = APIRouter()


# ----------------------
# Helper: convert minutes to H:M:S
# ----------------------
def minutes_to_hms(minutes: float) -> str:
    h = int(minutes // 60)
    m = int(minutes % 60)
    s = int((minutes - int(minutes)) * 60)
    return f"{h}h {m}m {s}s"


# ----------------------
# Get all flights
# ----------------------
@router.get(
    "/flights/all",
    response_model=List[FlightPublic],
    summary="Retrieve all flights",
    description="Get a list of all flights in the database.",
    responses={
        200: {"description": "Successful Response"},
        404: {"description": "No flights available in the database."},
        422: {"description": "Validation Error"}
    }
)
def get_all_flights(db: Session = Depends(get_db)):
    flights = db.query(Flight).all()
    if not flights:
        raise HTTPException(status_code=404, detail="No flights available in the database.")
    return flights


# ----------------------
# Get flight details by flight number
# ----------------------
@router.get(
    "/flights/number/{flight_number}",
    response_model=List[FlightPublic],
    summary="Get flights by flight number",
    description="Retrieve all historical flights for a specific flight number.",
    responses={
        200: {"description": "Successful Response"},
        404: {"description": "No flights found for the requested flight number."},
        422: {"description": "Validation Error"}
    }
)
def get_flights_by_number(flight_number: str, db: Session = Depends(get_db)):
    flights = (
        db.query(Flight)
        .filter(Flight.flight_number == flight_number)
        .order_by(Flight.scrape_timestamp.desc())
        .all()
    )
    if not flights:
        raise HTTPException(status_code=404, detail=f"No flights found for flight number '{flight_number}'.")
    return flights


# ----------------------
# Line reliability (MAIN endpoint)
# ----------------------
@router.get(
    "/flights/reliability/line",
    response_model=LineReliability,
    summary="Get reliability for a flight line",
    description="Compute reliability metrics for all flights between two cities.",
    responses={
        200: {"description": "Successful Response"},
        404: {"description": "No flights found for the specified line."},
        422: {"description": "Validation Error: check city names."}
    }
)
def line_reliability(departure_city: str, arrival_city: str, db: Session = Depends(get_db)):
    dep_city = departure_city.lower().strip()
    arr_city = arrival_city.lower().strip()

    flights = [
        f for f in db.query(Flight).all()
        if get_city_from_airport(f.departure_airport).lower() == dep_city
        and get_city_from_airport(f.arrival_airport).lower() == arr_city
    ]

    if not flights:
        raise HTTPException(
            status_code=404,
            detail=f"No flights found from '{departure_city}' to '{arrival_city}'."
        )

    metrics = calculate_line_reliability(flights)
    hms = minutes_to_hms(metrics["average_delay"])

    return LineReliability(
        departure_airport=departure_city.title(),
        arrival_airport=arrival_city.title(),
        total_flights=metrics["total_flights"],
        average_delay=metrics["average_delay"],
        average_delay_hms=hms,
        reliability_score=metrics["reliability_score"],
        last_updated=metrics["last_updated"]
    )


# ----------------------
# Top reliable lines
# ----------------------
@router.get(
    "/flights/top-reliable-lines",
    response_model=List[TopLines],
    summary="Top 5 most reliable flight lines",
    description="Retrieve the top 5 flight lines with the highest reliability scores.",
    responses={
        200: {"description": "Successful Response"},
        404: {"description": "No flights available in the database."},
        422: {"description": "Validation Error"}
    }
)
def top_reliable_lines(db: Session = Depends(get_db)):
    flights = db.query(Flight).all()
    if not flights:
        raise HTTPException(status_code=404, detail="No flights available in the database.")

    lines = {}
    for f in flights:
        dep = get_city_from_airport(f.departure_airport)
        arr = get_city_from_airport(f.arrival_airport)
        key = (dep.lower(), arr.lower())
        lines.setdefault(key, []).append(f)

    results = []
    for (dep, arr), fls in lines.items():
        metrics = calculate_line_reliability(fls)
        hms = minutes_to_hms(metrics["average_delay"])
        results.append(
            TopLines(
                departure_airport=dep.title(),
                arrival_airport=arr.title(),
                average_delay=metrics["average_delay"],
                average_delay_hms=hms,
                reliability_score=metrics["reliability_score"]
            )
        )

    results.sort(key=lambda x: x.reliability_score, reverse=True)
    return results[:5]


# ----------------------
# Top delayed lines
# ----------------------
@router.get(
    "/flights/top-delayed-lines",
    response_model=List[TopLines],
    summary="Top 5 delayed flight lines",
    description="Retrieve the top 5 flight lines with the highest average delays.",
    responses={
        200: {"description": "Successful Response"},
        404: {"description": "No flights available in the database."},
        422: {"description": "Validation Error"}
    }
)
def top_delayed_lines(db: Session = Depends(get_db)):
    flights = db.query(Flight).all()
    if not flights:
        raise HTTPException(status_code=404, detail="No flights available in the database.")

    lines = {}
    for f in flights:
        dep = get_city_from_airport(f.departure_airport)
        arr = get_city_from_airport(f.arrival_airport)
        key = (dep.lower(), arr.lower())
        lines.setdefault(key, []).append(f)

    results = []
    for (dep, arr), fls in lines.items():
        metrics = calculate_line_reliability(fls)
        hms = minutes_to_hms(metrics["average_delay"])
        results.append(
            TopLines(
                departure_airport=dep.title(),
                arrival_airport=arr.title(),
                average_delay=metrics["average_delay"],
                average_delay_hms=hms,
                reliability_score=metrics["reliability_score"]
            )
        )

    results.sort(key=lambda x: x.average_delay, reverse=True)
    return results[:5]


