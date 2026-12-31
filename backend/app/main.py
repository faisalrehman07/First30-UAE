"""First30 UAE API — planning engine, costs, documents, grounded Q&A, saved state."""
import json, os, sqlite3
from datetime import date, timedelta
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

app = FastAPI(title="First30 UAE API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
DB = os.environ.get("DATABASE_PATH", str(Path(__file__).parent.parent / "first30.db"))

def db():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    c.execute("CREATE TABLE IF NOT EXISTS state(device_id TEXT PRIMARY KEY, data TEXT)")
    return c

AREAS = [
 {"name":"Yas Island","city":"Abu Dhabi","rent":[3500,6500],"vibe":"Modern, leisure, F1 circuit","transport":"Bus + taxi; no metro","suits":"Families, professionals"},
 {"name":"Corniche","city":"Abu Dhabi","rent":[3000,6000],"vibe":"Waterfront, parks, central","transport":"Bus, walkable","suits":"Everyone"},
 {"name":"Al Reem Island","city":"Abu Dhabi","rent":[3200,5800],"vibe":"Towers, malls, young professionals","transport":"Bus + taxi","suits":"Professionals"},
 {"name":"Khalifa City","city":"Abu Dhabi","rent":[2800,5200],"vibe":"Quiet, villas, schools","transport":"Car/bus","suits":"Families"},
 {"name":"Dubai Marina","city":"Dubai","rent":[4500,9000],"vibe":"Waterfront towers, nightlife","transport":"Metro + tram","suits":"Professionals"},
 {"name":"Deira","city":"Dubai","rent":[2200,4500],"vibe":"Old Dubai, souks, value","transport":"Metro","suits":"Budget newcomers"},
 {"name":"Al Barsha","city":"Dubai","rent":[3000,6000],"vibe":"Residential, Mall of Emirates","transport":"Metro","suits":"Families, professionals"},
]
COSTS = {  # AED/month estimate ranges [budget, comfortable]
 "Dubai": {"rent_shared":[1200,2500],"rent_studio":[3000,5500],"food":[900,2200],"transport":[300,900],"sim_data":[100,300],"utilities":[250,700]},
 "Abu Dhabi": {"rent_shared":[1000,2200],"rent_studio":[2800,5000],"food":[850,2000],"transport":[250,800],"sim_data":[100,300],"utilities":[220,650]},
}
KB = [
 (["emirates id","eid","identity card"], "Emirates ID is issued by ICP after your residence visa/medical. Book via ICP smart services, visit a typing centre, then fingerprinting at an ICP centre. Keep your passport and visa copy ready.", "https://icp.gov.ae/en/"),
 (["sim","mobile","data","etisalat","du ","virgin"], "Buy a SIM at the airport or a mall kiosk (e&/du/Virgin Mobile) with your passport. Tourist SIMs start around AED 50–100 (estimate); resident plans need Emirates ID.", "https://u.ae/en/information-and-services/transportation"),
 (["yas","dubai","bus","intercity","travel between"], "Yas Island to Dubai: intercity bus from Abu Dhabi Central Bus Station to Ibn Battuta/Al Ghubaiba, about AED 25 (estimate), ~1.5–2 hours. Abu Dhabi uses Hafilat card; Dubai uses nol card — they are not interchangeable.", "https://www.rta.ae/wps/portal/rta/ae/home"),
 (["nol","hafilat","metro","card"], "Dubai transport uses the nol card (metro, tram, bus). Abu Dhabi buses use the Hafilat card. Buy and top up at stations/kiosks.", "https://www.rta.ae/wps/portal/rta/ae/home"),
 (["bank","account"], "Opening a bank account usually needs passport, residence visa and Emirates ID; some digital banks (e.g. Wio, Liv.) onboard faster. Salary accounts are often arranged by employers.", "https://u.ae/en/information-and-services/finance-and-investment"),
 (["visa","overstay","expiry","extend"], "Track your visa expiry in the Documents tab and never overstay — fines apply per day. Extensions/changes are handled via ICP or GDRFA Dubai; always confirm on official portals.", "https://icp.gov.ae/en/"),
 (["rent","housing","ejari","apartment","room"], "Start with shared/bed-space or a monthly studio, view in person, and ensure an Ejari-registered contract in Dubai. Budget ranges are in the Costs tab (estimates).", "https://dubailand.gov.ae/en/"),
 (["job","work","career","interview"], "Job search: keep CV + UAE number ready, apply on LinkedIn/Bayt/GulfTalent and company career pages, attend walk-ins where advertised, and never pay anyone for a job offer.", "https://u.ae/en/information-and-services/jobs"),
 (["dewa","addc","utilities","electricity","water"], "Utilities: DEWA in Dubai, ADDC in Abu Dhabi. You need a tenancy contract (Ejari in Dubai) to activate; chiller fees may be separate in some buildings.", "https://www.dewa.gov.ae/en/"),
]

class Profile(BaseModel):
    arrival: str; city: str; purpose: str; budget: str = "budget"
    nationality: str = ""; visa_expiry: str = ""

def build_plan(p: Profile):
    start = date.fromisoformat(p.arrival)
    card = "nol card" if p.city == "Dubai" else "Hafilat card"
    base = [
      (1,"Buy SIM + data","Passport at airport/mall kiosk"),(1,f"Get {card}","For metro/bus travel"),
      (1,"Exchange/load money","Keep small AED notes"),(2,"Explore your area","Groceries, pharmacy, bus stops"),
      (3,"Set up maps + transport apps","Save home/work locations"),(4,"Documents folder","Passport, visa, photos — digital + copies"),
      (5,"Emirates ID steps","Check ICP requirements for your visa type"),(7,"Bank account research","Compare digital vs traditional banks"),
      (8,"Housing shortlist","View rooms/studios in person"),(10,"Utilities setup","DEWA (Dubai) / ADDC (Abu Dhabi) if renting"),
      (12,"Health basics","Nearest clinic, insurance check"),(14,"Budget review","Compare spend vs Costs estimate"),
      (18,"Local essentials","Laundry, barber/salon, worship/community"),(21,"Document check","Visa days remaining, renewals"),
      (25,"Plan next month","Housing, budget, goals"),(30,"Day 30 review","Celebrate + set next 30-day goals"),
    ]
    extra = {
      "job search":[(2,"UAE-format CV ready","UAE number + location on top"),(3,"Apply to 10 roles","LinkedIn, Bayt, company pages"),(6,"Walk-in/interview prep","Print CVs, formal outfit"),(9,"Follow up applications","Polite message to recruiters"),(15,"Mock interview practice","Tell-me-about-yourself ready"),(22,"Networking","Meetups, community groups")],
      "tourism":[(2,"Top sights list","Book popular tickets early"),(4,"Day trip planning","Check transport timings"),(9,"Souks + old town","Bargain politely"),(16,"Beach/park day","Sun protection + water")],
      "relocation":[(3,"Residence visa steps","Medical + Emirates ID"),(6,"Tenancy + Ejari","Register contract"),(11,"Driving licence check","Conversion eligibility"),(17,"Family essentials","Schools/clinics if needed")],
      "study":[(2,"University check-in","Student ID + timetable"),(5,"Student transport card","Discounts where available"),(10,"Study routine + library","Set weekly schedule")],
    }.get(p.purpose, [])
    tasks = [{"day":d,"date":str(start+timedelta(days=d-1)),"title":t,"detail":x,"id":f"{d}-{t}"} for d,t,x in sorted(base+extra)]
    return tasks

@app.get("/health")
def health(): return {"status":"ok","service":"first30-uae"}

@app.post("/api/plan")
def plan(p: Profile):
    if p.city not in COSTS: raise HTTPException(400,"city must be Dubai or Abu Dhabi")
    tasks = build_plan(p)
    visa_days = None
    if p.visa_expiry: visa_days = (date.fromisoformat(p.visa_expiry)-date.today()).days
    return {"profile":p.model_dump(),"tasks":tasks,"visa_days_left":visa_days,
            "disclaimer":"Estimates and summaries only — not legal advice. Confirm on official UAE portals."}

@app.get("/api/costs/{city}")
def costs(city:str, level:str="budget", housing:str="rent_shared"):
    if city not in COSTS: raise HTTPException(400,"unknown city")
    idx = 0 if level=="budget" else 1
    items = {k:(v[idx] if k.startswith("rent") and k!=housing else None) for k,v in COSTS[city].items()}
    breakdown = {housing:COSTS[city][housing][idx]}
    for k,v in COSTS[city].items():
        if not k.startswith("rent"): breakdown[k]=v[idx]
    return {"city":city,"level":level,"housing":housing,"breakdown_aed":breakdown,
            "total_aed":sum(breakdown.values()),"note":"Estimate ranges for planning only."}

@app.get("/api/areas")
def areas(): return {"areas":AREAS,"note":"Rent figures are monthly AED estimate ranges."}

class Ask(BaseModel): question:str
@app.post("/api/ask")
def ask(a:Ask):
    q=a.question.lower()
    for keys,answer,link in KB:
        if any(k in q for k in keys):
            return {"answer":answer,"official_link":link,"disclaimer":"Summary only — confirm on the official portal."}
    return {"answer":"I can help with Emirates ID, SIM, nol/Hafilat cards, Yas Island to Dubai travel, bank accounts, visa expiry, housing/Ejari, jobs and utilities. Try one of those topics.",
            "official_link":"https://u.ae/en","disclaimer":"Summary only — confirm on the official portal."}

class State(BaseModel): device_id:str; data:dict
@app.post("/api/state")
def save_state(s:State):
    c=db(); c.execute("INSERT OR REPLACE INTO state VALUES(?,?)",(s.device_id,json.dumps(s.data))); c.commit()
    return {"saved":True}
@app.get("/api/state/{device_id}")
def load_state(device_id:str):
    row=db().execute("SELECT data FROM state WHERE device_id=?",(device_id,)).fetchone()
    return {"data": json.loads(row["data"]) if row else None}

_static = Path(__file__).parent.parent.parent / "frontend" / "dist"
if _static.exists():
    app.mount("/", StaticFiles(directory=str(_static), html=True), name="static")
