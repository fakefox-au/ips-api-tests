from datetime import datetime
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel


class GlucoseLevel(StrEnum):
    NORMAL = "normal"
    LOW = "low"
    HIGH = "high"


class AlertLevel(StrEnum):
    OFF = "off"
    NOTIFICATION = "notification"
    WARNING = "warning"
    CRITICAL = "critical"


class BolusStatus(StrEnum):
    PUMP_OFF = "pump_off"
    LIMIT_CHECK = "limit_check"
    ALLOWED = "allowed"
    WITH_WARNING = "with_warning"
    SUSPENDED = "suspended"
    BLOCKED = "blocked"


ResetStatus = Literal["OK", "FAILED"]


class TelemetryRequest(BaseModel):
    glucose_value: float
    glucose_unit: str
    timestamp: datetime


class AlertRequest(BaseModel):
    level: AlertLevel
    timestamp: datetime
    level_str: str = ""
    message: str = ""
    action_message: str = ""


class AlertResponse(BaseModel):
    level: AlertLevel
    level_str: str = ""
    message: str = ""
    action_message: str = ""
    timestamp: datetime


class PumpStateResponse(BaseModel):
    is_on: bool
    current_glucose_value: float | None
    glucose_level: GlucoseLevel
    alert_level: AlertLevel
    bolus_status: BolusStatus
    basal_speed_pc: int
    manual_action_required: bool
    message: str
    action_message: str
    alerts_count: int


class ResetBlockResponse(BaseModel):
    status: ResetStatus
    message: str
