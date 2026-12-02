from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    session_ref = db.Column(db.String(32), nullable=False)
    timestamp = db.Column(db.DateTime, nullable=False)
    event_type = db.Column(db.String(32), nullable=False)
    source_ip = db.Column(db.String(45), nullable=False)
    device_label = db.Column(db.String(64), nullable=False)
    session_status = db.Column(db.String(16), nullable=False)

    def as_dict(self):
        return {
            "id": self.id,
            "session_ref": self.session_ref,
            "timestamp": self.timestamp,
            "event_type": self.event_type,
            "source_ip": self.source_ip,
            "device_label": self.device_label,
            "session_status": self.session_status,
        }


class Alert(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey("event.id"), nullable=False)
    severity = db.Column(db.String(16), nullable=False)
    rule_name = db.Column(db.String(8), nullable=False)
    description = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
