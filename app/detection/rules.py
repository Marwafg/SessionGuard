from datetime import timedelta

WINDOW = timedelta(minutes=5)
FAILED_LIMIT = 3


def _alert(rule, severity, description):
    return {"rule_name": rule, "severity": severity, "description": description}


def evaluate(event, history):
    """event: dict for the new event. history: dicts of earlier events."""
    alerts = []

    if event["event_type"] == "login_success":
        alerts.append(_alert("R6", "Informational", "Normal login event"))

    if event["event_type"] == "protected_access" and event["session_status"] == "expired":
        alerts.append(_alert("R1", "High", "Protected request with an expired session"))

    if event["session_status"] == "unknown":
        alerts.append(_alert("R2", "High", "Unknown session reference"))

    same_session = [h for h in history if h["session_ref"] == event["session_ref"]]

    recent = [h for h in same_session if abs(event["timestamp"] - h["timestamp"]) <= WINDOW]
    if any(h["source_ip"] != event["source_ip"] for h in recent):
        alerts.append(_alert("R3", "Medium", "Same session active from a different IP within 5 minutes"))

    if any(h["device_label"] != event["device_label"] for h in same_session):
        alerts.append(_alert("R4", "Medium", "Unexpected device change for this session"))

    if event["event_type"] == "login_failed":
        failures = [
            h for h in history
            if h["event_type"] == "login_failed"
            and h["source_ip"] == event["source_ip"]
            and abs(event["timestamp"] - h["timestamp"]) <= WINDOW
        ]
        if len(failures) + 1 >= FAILED_LIMIT:
            alerts.append(_alert("R5", "High", "Repeated failed authentication from the same IP"))

    return alerts
