from datetime import datetime, timezone

from src.constants import GLUCOSE_UNIT
from src.models import AlertLevel, AlertRequest, TelemetryRequest


def make_telemetry(glucose_value: float, timestamp: datetime | None = None) -> TelemetryRequest:
    return TelemetryRequest(
        glucose_value=glucose_value,
        glucose_unit=GLUCOSE_UNIT,
        timestamp=timestamp if timestamp is not None else datetime.now(timezone.utc),
    )


def make_alert(level: AlertLevel, timestamp: datetime | None = None) -> AlertRequest:
    return AlertRequest(
        level=level,
        timestamp=timestamp if timestamp is not None else datetime.now(timezone.utc),
    )
