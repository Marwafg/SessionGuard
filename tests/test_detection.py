from datetime import datetime
from app.detection.rules import evaluate


def ev(**kw):
    base = {"session_ref": "SESSION-T1", "timestamp": datetime(2026, 11, 27, 12, 0, 0),
            "event_type": "protected_access", "source_ip": "10.0.0.1",
            "device_label": "Firefox", "session_status": "active"}
    base.update(kw)
    return base


def rules(alerts):
    return {a["rule_name"] for a in alerts}


def test_normal_login_is_informational():
    assert rules(evaluate(ev(event_type="login_success"), [])) == {"R6"}


def test_normal_active_session_no_alert():
    assert evaluate(ev(), []) == []


def test_expired_session_high():
    assert "R1" in rules(evaluate(ev(session_status="expired"), []))


def test_unknown_session_high():
    assert "R2" in rules(evaluate(ev(session_status="unknown"), []))


def test_ip_and_device_change():
    prior = [ev(timestamp=datetime(2026, 11, 27, 11, 59, 0))]
    found = rules(evaluate(ev(source_ip="10.0.0.9", device_label="Chrome"), prior))
    assert {"R3", "R4"} <= found


def test_repeated_failures_high():
    prior = [ev(event_type="login_failed", timestamp=datetime(2026, 11, 27, 11, 58, i)) for i in range(2)]
    assert "R5" in rules(evaluate(ev(event_type="login_failed"), prior))
