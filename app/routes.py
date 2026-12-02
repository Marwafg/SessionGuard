import re
from datetime import datetime
from flask import Blueprint, jsonify, request
from .models import db, Event, Alert
from .detection.rules import evaluate

bp = Blueprint("api", __name__)

REQUIRED = ["session_ref", "timestamp", "event_type", "source_ip", "device_label", "session_status"]
EVENT_TYPES = {"login_success", "login_failed", "protected_access", "logout"}
STATUSES = {"active", "expired", "unknown"}
# Only pseudonymous references are accepted. Raw 32-character session IDs are rejected.
REF_PATTERN = re.compile(r"^SESSION-[A-Za-z0-9]{1,16}$")


@bp.post("/api/events")
def add_event():
    data = request.get_json(silent=True) or {}

    missing = [f for f in REQUIRED if not data.get(f)]
    if missing:
        return jsonify(error="missing fields", fields=missing), 400
    if not REF_PATTERN.match(data["session_ref"]):
        return jsonify(error="session_ref must look like SESSION-A12 (never a raw cookie)"), 400
    if data["event_type"] not in EVENT_TYPES:
        return jsonify(error="invalid event_type", allowed=sorted(EVENT_TYPES)), 400
    if data["session_status"] not in STATUSES:
        return jsonify(error="invalid session_status", allowed=sorted(STATUSES)), 400
    try:
        ts = datetime.fromisoformat(data["timestamp"])
    except ValueError:
        return jsonify(error="timestamp must be ISO format, e.g. 2026-11-27T12:30:00"), 400

    history = [e.as_dict() for e in Event.query.all()]

    event = Event(
        session_ref=data["session_ref"], timestamp=ts, event_type=data["event_type"],
        source_ip=data["source_ip"], device_label=data["device_label"],
        session_status=data["session_status"],
    )
    db.session.add(event)
    db.session.flush()

    alerts = evaluate(event.as_dict(), history)
    for a in alerts:
        db.session.add(Alert(event_id=event.id, **a))
    db.session.commit()

    return jsonify(event_id=event.id, alerts=alerts), 201


@bp.get("/api/events")
def list_events():
    rows = Event.query.order_by(Event.timestamp.desc()).all()
    return jsonify([{**e.as_dict(), "timestamp": e.timestamp.isoformat()} for e in rows])


@bp.get("/api/alerts")
def list_alerts():
    rows = Alert.query.order_by(Alert.id.desc()).all()
    return jsonify([
        {"id": a.id, "event_id": a.event_id, "severity": a.severity,
         "rule_name": a.rule_name, "description": a.description}
        for a in rows
    ])
