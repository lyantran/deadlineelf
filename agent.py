"""Deadline Elf: a tiny personal agent for hackathon builders.

Runs anywhere Python 3.10+ runs, including a Fly.io Sprite.
The connector boundary is deliberate: this process never receives a
service API key. On a Sprite, calls go through the Sprites connector
gateway, which holds the key outside the box. Locally, the connector
runs in dry run mode and returns the exact payload it would send.
"""
from __future__ import annotations
import json, math
from dataclasses import dataclass, asdict
from datetime import datetime, timezone

@dataclass
class Opportunity:
    title: str
    reward_usd: float
    win_probability: float
    effort_hours: float
    deadline: str  # ISO 8601 with timezone
    needs_approval: bool = False
    next_step: str = ""

    def score(self) -> float:
        if self.effort_hours <= 0:
            raise ValueError("effort_hours must be positive")
        return round(self.reward_usd * self.win_probability / self.effort_hours, 1)

    def band(self) -> str:
        s = self.score()
        return "S" if s >= 200 else "A" if s >= 80 else "B" if s >= 30 else "C" if s >= 10 else "D"

    def hours_left(self, now: datetime) -> float:
        return round((datetime.fromisoformat(self.deadline) - now).total_seconds() / 3600, 1)

class ConnectorGateway:
    """Keyless connector client. The gateway injects credentials."""
    def __init__(self, gateway_url: str | None = None):
        self.gateway_url = gateway_url
    def save_brief(self, brief: dict) -> dict:
        payload = {"action": "save_brief", "brief": brief}
        if not self.gateway_url:
            return {"mode": "dry_run", "sent": False, "payload": payload,
                    "note": "Set SPRITES_CONNECTOR_GATEWAY on the Sprite to send for real. No key lives in this process."}
        import urllib.request
        req = urllib.request.Request(self.gateway_url, data=json.dumps(payload).encode(),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=15) as r:
            return {"mode": "gateway", "sent": True, "response": json.loads(r.read() or b"{}")}

def morning_brief(opps: list[Opportunity], now: datetime | None = None) -> dict:
    now = now or datetime.now(timezone.utc)
    ranked = sorted(opps, key=lambda o: (o.hours_left(now) < 0, -o.score()))
    rows = []
    for o in ranked:
        h = o.hours_left(now)
        rows.append({**asdict(o), "score": o.score(), "band": o.band(), "hours_left": h,
                     "urgency": "overdue" if h < 0 else "today" if h <= 24 else "this_week" if h <= 168 else "later",
                     "blocked_on_human": o.needs_approval})
    do_now = [r for r in rows if r["hours_left"] >= 0 and not r["blocked_on_human"] and r["band"] in "SAB"]
    ask_human = [r for r in rows if r["hours_left"] >= 0 and r["blocked_on_human"]]
    return {"generated_at": now.isoformat(), "ranked": rows,
            "do_now": do_now[:3], "ask_human": ask_human,
            "rule": "Agent does every safe step itself. Human only approves posts, money, wallet signing and API keys."}

SAMPLE = [
    Opportunity("Fly.io Hack-mas", 6500, 0.08, 6, "2027-01-02T14:59:00+07:00", True, "Approve Fly account, connector and share post"),
    Opportunity("Telegraph Season II Part 2", 3000, 0.15, 8, "2027-01-02T06:59:00+07:00", True, "Retry Publish after bond check"),
    Opportunity("BNB Privacy Zama track", 10000, 0.25, 6, "2027-01-16T06:59:00+07:00", False, "Push local upgrade, refresh demo"),
]

if __name__ == "__main__":
    import os
    brief = morning_brief(SAMPLE)
    print(json.dumps(brief, indent=2, ensure_ascii=False))
    print(json.dumps(ConnectorGateway(os.environ.get("SPRITES_CONNECTOR_GATEWAY")).save_brief(brief), indent=2)[:600])
