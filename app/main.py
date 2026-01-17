from fastapi import FastAPI
from app.database import engine, Base
from app.models import flight, user
from app.routers import flights, scraper, airports  # <-- added airports

# Create all tables in the database
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(title="Tunisair Travel Disruption API")

# Include routers
app.include_router(flights.router, prefix="/api", tags=["Flights"])
app.include_router(scraper.router, prefix="/api/scraper", tags=["Scraper"])
app.include_router(airports.router, prefix="/api/airports", tags=["Airports"])  # <-- new

# TEMPORARY root endpoint to test FastAPI
@app.get("/", tags=["Root"])
def read_root():
    return {"message": "Tunisair API is running!"}
