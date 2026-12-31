import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ["DATABASE_PATH"] = "/tmp/first30-test.db"
from fastapi.testclient import TestClient
from app.main import app
c = TestClient(app)

def test_health(): assert c.get("/health").json()["status"] == "ok"
def test_plan_job_search():
    r = c.post("/api/plan", json={"arrival":"2026-12-30","city":"Abu Dhabi","purpose":"job search","budget":"budget","visa_expiry":"2027-01-29"})
    assert r.status_code == 200
    titles = [t["title"] for t in r.json()["tasks"]]
    assert any("Hafilat" in t for t in titles) and any("CV" in t for t in titles)
def test_costs():
    r = c.get("/api/costs/Dubai?level=comfortable&housing=rent_studio").json()
    assert r["total_aed"] == sum(r["breakdown_aed"].values()) and r["total_aed"] > 0
def test_areas(): assert len(c.get("/api/areas").json()["areas"]) >= 7
def test_ask_yas_dubai():
    r = c.post("/api/ask", json={"question":"How do I travel Yas Island to Dubai?"}).json()
    assert "Hafilat" in r["answer"] and r["official_link"].startswith("http")
def test_state_roundtrip():
    c.post("/api/state", json={"device_id":"t1","data":{"done":["a"]}})
    assert c.get("/api/state/t1").json()["data"]["done"] == ["a"]
