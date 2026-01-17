import json
import re
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from typing import List, Dict

from sqlalchemy.orm import Session
from app.models.flight import Flight
from app.services.reliability_service import compute_delay

URL = "https://www.tunisair.com/fr/vols-en-cours"
JSON_FILE = "app/data/flights.json"

# -------------------- Helpers --------------------
def clean_time(text: str) -> str:
    match = re.search(r'\d{2}:\d{2}', text)
    return match.group(0) if match else text.strip()

def clean_airport(text: str) -> str:
    text = text.strip().replace('\n', '').replace('\t', '')
    match = re.search(r'(.*)\((\w+)\)', text)
    if match:
        city = match.group(1).strip()
        code = match.group(2).strip()
        return f"{city} ({code})"
    return text

# -------------------- JSON --------------------
def load_json() -> List[Dict]:
    try:
        with open(JSON_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def save_json(flights: List[Dict]):
    with open(JSON_FILE, "w", encoding="utf-8") as f:
        json.dump(flights, f, ensure_ascii=False, indent=2, default=str)

# -------------------- Scraping --------------------
def scrape_flights() -> List[Dict]:
    response = requests.get(URL)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    flights = []
    for box in soup.select(".row.flight-card"):
        flight_number = box.select_one(".num-vol").text.strip() if box.select_one(".num-vol") else "Unknown"
        status = box.select_one(".etat-vol").text.strip() if box.select_one(".etat-vol") else "Unknown"
        date_prog_tags = box.select(".date-prog")
        date_est_tags = box.select(".date-estime")

        sched_departure = clean_time(date_prog_tags[0].text) if len(date_prog_tags) > 0 else ""
        sched_arrival = clean_time(date_prog_tags[1].text) if len(date_prog_tags) > 1 else ""
        est_departure = clean_time(date_est_tags[0].text) if len(date_est_tags) > 0 else sched_departure
        est_arrival = clean_time(date_est_tags[1].text) if len(date_est_tags) > 1 else sched_arrival

        places = box.select(".place")
        departure_airport = clean_airport(places[0].text) if len(places) > 0 else ""
        arrival_airport = clean_airport(places[1].text) if len(places) > 1 else ""

        try:
            fmt = "%H:%M"
            sched_dt = datetime.strptime(sched_departure, fmt)
            est_dt = datetime.strptime(est_departure, fmt)
            delay_minutes = int((est_dt - sched_dt).total_seconds() / 60)
        except:
            delay_minutes = 0

        flights.append({
            "flight_number": flight_number,
            "status": status,
            "scheduled_departure": sched_departure,
            "estimated_departure": est_departure,
            "scheduled_arrival": sched_arrival,
            "estimated_arrival": est_arrival,
            "departure_airport": departure_airport,
            "arrival_airport": arrival_airport,
            "delay_minutes": delay_minutes,
            "scrape_timestamp": datetime.now().isoformat()
        })

    return flights

# -------------------- Merge & DB --------------------
def merge_flights(old: List[Dict], new: List[Dict]) -> List[Dict]:
    merged = {f["flight_number"]: f for f in old}
    for f in new:
        merged[f["flight_number"]] = f
    return list(merged.values())

def save_flights_to_db(db: Session, flights: List[Dict]) -> int:
    count = 0
    for flight_data in flights:
        existing_flight = db.query(Flight).filter(Flight.flight_number == flight_data["flight_number"]).first()
        if existing_flight:
            updated = False
            for key, value in flight_data.items():
                if getattr(existing_flight, key) != value:
                    setattr(existing_flight, key, value)
                    updated = True
            if updated:
                db.add(existing_flight)
        else:
            db.add(Flight(**flight_data))
        count += 1
    db.commit()
    return count

def run_full_scraper(db: Session) -> int:
    old_data = load_json()
    new_data = scrape_flights()
    merged_data = merge_flights(old_data, new_data)
    save_json(merged_data)
    count = save_flights_to_db(db, merged_data)
    return count


