from flask import Blueprint, render_template
from .models import Event, Alert

dash = Blueprint("dash", __name__)


@dash.get("/")
def index():
    events = Event.query.order_by(Event.timestamp.desc()).all()
    alerts = Alert.query.order_by(Alert.id.desc()).all()

    flagged = {}
    for a in alerts:
        if a.severity in ("High", "Medium"):
            flagged.setdefault(a.event_id, []).append(a.rule_name)

    rows = [{
        "e": e,
        "status": "Suspicious" if e.id in flagged else "Normal",
        "rules": ", ".join(flagged.get(e.id, [])),
    } for e in events]

    sev = {"High": 0, "Medium": 0, "Informational": 0}
    for a in alerts:
        sev[a.severity] = sev.get(a.severity, 0) + 1

    suspicious = len(flagged)
    stats = {
        "total": len(events),
        "suspicious": suspicious,
        "normal": len(events) - suspicious,
        "high": sev["High"],
    }
    return render_template("dashboard.html", rows=rows, alerts=alerts, stats=stats, sev=sev)
