from fastapi import FastAPI
from app.database import engine, Base
from app.models import flight, user

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Tunisair Travel Disruption API")

# TEMPORARY root endpoint to test FastAPI
@app.get("/")
def read_root():
    return {"message": "Tunisair API is running!"}

