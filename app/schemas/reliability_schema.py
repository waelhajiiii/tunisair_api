from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

# ----------------------
# Reliability info for a single flight
# ----------------------
class FlightReliability(BaseModel):
    flight_number: str
    total_flights: int
    on_time_count: int
    average_delay: float  # in minutes
    average_delay_hms: str  # human-readable H:M:S
    reliability_score: float  # percentage of on-time flights
    estimated_lost_hours: float  # total hours lost on average
    last_updated: Optional[datetime] = None

    class Config:
        orm_mode = True


# ----------------------
# Time-of-day analysis for delays
# ----------------------
class FlightTimeAnalysis(BaseModel):
    flight_number: str
    morning_delay_prob: float
    afternoon_delay_prob: float
    night_delay_prob: float

    class Config:
        orm_mode = True


# ----------------------
# Top reliable or top delayed flights
# ----------------------
class TopFlights(BaseModel):
    flight_number: str
    reliability_score: Optional[float] = None
    average_delay: Optional[float] = None
    average_delay_hms: Optional[str] = None  # new human-readable

    class Config:
        orm_mode = True


# ----------------------
# Flight comparison response
# ----------------------
class FlightComparison(BaseModel):
    flight_number: str
    average_delay: float
    average_delay_hms: str  # new human-readable
    reliability_score: float
    estimated_lost_hours: float

    class Config:
        orm_mode = True


# ----------------------
# Line reliability for a departure → arrival route
# ----------------------
class LineReliability(BaseModel):
    departure_airport: str
    arrival_airport: str
    total_flights: int
    average_delay: float
    average_delay_hms: str  # human-readable
    reliability_score: float
    last_updated: Optional[datetime] = None

    class Config:
        orm_mode = True


# ----------------------
# Top lines summary
# ----------------------
class TopLines(BaseModel):
    departure_airport: str
    arrival_airport: str
    average_delay: float
    average_delay_hms: str  # human-readable
    reliability_score: float

    class Config:
        orm_mode = True

