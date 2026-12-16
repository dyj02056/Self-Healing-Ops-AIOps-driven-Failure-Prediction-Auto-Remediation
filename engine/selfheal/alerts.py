"""Alert model and Alertmanager (webhook v4) payload builder."""
from __future__ import annotations

from dataclasses import dataclass, field, asdict


@dataclass
class Alert:
    alertname: str
    severity: str
    instance: str
    domain: str
    t: int  # minute the alert fires
    summary: str
    value: float | None = None
    labels: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


def to_alertmanager_payload(alert: Alert, ts: str = "2026-01-01T00:00:00Z") -> dict:
    """Shape matches Alertmanager webhook receiver (version 4) so EDA's alertmanager source can consume it."""
    labels = {"alertname": alert.alertname, "severity": alert.severity,
              "instance": alert.instance, "domain": alert.domain, **alert.labels}
    return {
        "version": "4", "groupKey": f'{{}}:{{alertname="{alert.alertname}"}}', "status": "firing",
        "receiver": "eda-webhook", "groupLabels": {"alertname": alert.alertname},
        "commonLabels": labels, "commonAnnotations": {"summary": alert.summary},
        "externalURL": "http://alertmanager:9093",
        "alerts": [{"status": "firing", "labels": labels,
                    "annotations": {"summary": alert.summary, "value": str(alert.value)},
                    "startsAt": ts, "endsAt": "0001-01-01T00:00:00Z"}],
    }
