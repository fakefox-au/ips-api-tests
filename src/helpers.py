from pydantic import TypeAdapter

from src.models import AlertResponse

ALERTS_LIST_ADAPTER = TypeAdapter(list[AlertResponse])


def parse_alerts(payload: object) -> list[AlertResponse]:
    return ALERTS_LIST_ADAPTER.validate_python(payload)
