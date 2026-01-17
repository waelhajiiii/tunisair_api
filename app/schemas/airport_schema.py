from pydantic import BaseModel
from typing import Optional, Dict

# ----------------------
# Airport statistics response
# ----------------------
class AirportStats(BaseModel):
    airport_name: str
    total_flights: int
    average_delay: float  # in minutes
    average_delay_hms: str
    reliability_score: float
    estimated_lost_hours: float
    peak_delay_hour: Optional[int] = None
    hourly_delay_probabilities: Optional[Dict[str, float]] = None  # new field with time windows

    class Config:
        orm_mode = True

# ----------------------
# Top airports summary
# ----------------------
class TopAirports(BaseModel):
    airport_name: str
    average_delay: float
    average_delay_hms: str
    reliability_score: float

    class Config:
        orm_mode = True

# ----------------------
# Hourly delay probabilities for an airport
# ----------------------
class AirportHourlyDelays(BaseModel):
    airport_name: str
    hourly_delay_probabilities: Dict[str, float]  # keys include time windows, e.g., "morning (05:00–11:59)"

    class Config:
        orm_mode = True
