from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

# Base schema shared between input/output
class FlightBase(BaseModel):
    flight_number: str
    status: str
    scheduled_departure: str
    estimated_departure: str
    scheduled_arrival: str
    estimated_arrival: str
    departure_airport: str
    arrival_airport: str
    delay_minutes: int

# Schema for creating a new flight (internal use)
class FlightCreate(FlightBase):
    scrape_timestamp: Optional[datetime] = None  # optional, can default to now

# Schema for returning flight info to passengers (no internal ID exposed)
class FlightPublic(FlightBase):
    scrape_timestamp: datetime

    class Config:
        orm_mode = True

# Schema for internal use (full info including ID)
class FlightInternal(FlightBase):
    id: int
    scrape_timestamp: datetime

    class Config:
        orm_mode = True

