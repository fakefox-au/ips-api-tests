from uuid import uuid4

import pytest

from src.client import PumpsClient
from src.constants import CRITICAL_LOW_GLUCOSE_VALUE
from src.generators import make_telemetry


@pytest.fixture
def client():
    api = PumpsClient()
    yield api
    api.close()


@pytest.fixture
def pump_id() -> str:
    return str(uuid4())


@pytest.fixture
def pump_with_glucose(client, pump_id):
    def _pump_with_glucose(glucose_value: float) -> str:
        response = client.post_telemetry(pump_id, make_telemetry(glucose_value))
        if response.status_code != 200:
            raise RuntimeError(
                f"Не удалось отправить телеметрию со значением {glucose_value}: "
                f"получен HTTP {response.status_code} {response.text}"
            )

        return pump_id

    return _pump_with_glucose


@pytest.fixture
def blocked_pump(pump_with_glucose) -> str:
    return pump_with_glucose(CRITICAL_LOW_GLUCOSE_VALUE)
