import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from datetime import datetime, timezone
from agent import Opportunity, ConnectorGateway, morning_brief, SAMPLE

def test_score_and_band():
    o = Opportunity("x", 1000, 0.5, 5, "2027-01-01T00:00:00+00:00")
    assert o.score() == 100.0 and o.band() == "A"

def test_brief_splits_human_blockers():
    b = morning_brief(SAMPLE, datetime(2026, 12, 26, tzinfo=timezone.utc))
    assert all(r["blocked_on_human"] for r in b["ask_human"])
    assert all(not r["blocked_on_human"] for r in b["do_now"])

def test_connector_never_needs_key_locally():
    r = ConnectorGateway().save_brief({"a": 1})
    assert r["mode"] == "dry_run" and r["sent"] is False
