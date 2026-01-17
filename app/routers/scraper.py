# app/routers/scraper.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pathlib import Path
from datetime import datetime
from typing import List
import json

from app.database import get_db
from app.services.scraper_service import scrape_flights, save_flights_to_db
from app.models.flight import Flight

router = APIRouter()

JSON_FILE = Path("app/Data/flights.json")

def load_json_data() -> List[dict]:
    if JSON_FILE.exists():
        with open(JSON_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_json_data(data: List[dict]):
    with open(JSON_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)

def merge_json_data(old_data: List[dict], new_data: List[dict]) -> List[dict]:
    merged = {f["flight_number"]: f for f in old_data}
    for f in new_data:
        merged[f["flight_number"]] = f
    return list(merged.values())

# -------------------------
# POST: Update flights (JSON + DB)
# -------------------------
@router.post("/scraper/update")
def update_flights(db: Session = Depends(get_db)):
    old_data = load_json_data()
    new_data = scrape_flights()
    merged_data = merge_json_data(old_data, new_data)
    flights_processed = save_flights_to_db(db, merged_data)
    save_json_data(merged_data)
    return {
        "message": "Flights updated successfully",
        "flights_in_json": len(merged_data),
        "flights_saved_to_db": flights_processed,
        "last_updated": datetime.now().isoformat()
    }

# -------------------------
# GET: View flights JSON
# -------------------------
@router.get("/scraper/flights")
def get_flights_json():
    data = load_json_data()
    return {"flights_count": len(data), "flights": data}

# -------------------------
# GET: View flights in DB
# -------------------------
@router.get("/scraper/db-flights")
def get_flights_db(db: Session = Depends(get_db)):
    """
    Minimal DB view for testing.
    Just returns all rows as-is so you can see them in Swagger.
    """
    return db.query(Flight).all()



