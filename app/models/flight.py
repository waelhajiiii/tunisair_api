from sqlalchemy import Column, Integer, String, DateTime
from app.database import Base

class Flight(Base):
    __tablename__ = "flights"

    id = Column(Integer, primary_key=True, index=True)
    flight_number = Column(String, index=True)
    status = Column(String)
    scheduled_departure = Column(String)
    estimated_departure = Column(String)
    scheduled_arrival = Column(String)
    estimated_arrival = Column(String)
    departure_airport = Column(String)
    arrival_airport = Column(String)
    delay_minutes = Column(Integer)
    scrape_timestamp = Column(DateTime)
