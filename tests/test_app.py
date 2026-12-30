import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from datetime import datetime, timezone
import app

def test_official_deadline():
    assert app.DEADLINE == datetime(2027, 1, 2, 7, 59, tzinfo=timezone.utc)

def test_plan_shape(monkeypatch):
    monkeypatch.setattr(app, "connector_check", lambda: {"connector": "Fly Machines", "http": 200, "total_apps": 0})
    result = app.plan("Ship", 48, datetime(2026, 12, 28, tzinfo=timezone.utc))
    assert result["agent"] == "Deadline Elf"
    assert len(result["plan"]) == 4
    assert result["live"]["http"] == 200
