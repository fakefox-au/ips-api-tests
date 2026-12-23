import allure
import pytest

from src.constants import GLUCOSE_UNIT

VALID_TIMESTAMP = "2026-06-01T12:00:00"


@allure.epic("Pumps")
@allure.feature("Телеметрия")
class TestPostTelemetry:
    @pytest.mark.parametrize(
        ("payload", "invalid_field"),
        [
            pytest.param(
                {"glucose_value": 5.5, "glucose_unit": GLUCOSE_UNIT},
                "timestamp",
                id="missing-timestamp",
            ),
            pytest.param(
                {"glucose_value": 5.5, "timestamp": VALID_TIMESTAMP},
                "glucose_unit",
                id="missing-glucose-unit",
            ),
            pytest.param(
                {"glucose_value": "abc", "glucose_unit": GLUCOSE_UNIT, "timestamp": VALID_TIMESTAMP},
                "glucose_value",
                id="glucose-value-is-not-a-number",
            ),
        ],
    )
    @allure.story("Негативные сценарии: некорректное тело запроса")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("POST /telemetry с некорректным телом возвращает 422")
    def test_post_telemetry_with_invalid_payload_returns_422(
        self,
        client,
        pump_id,
        payload: dict,
        invalid_field: str,
    ):
        with allure.step(f"Отправляем телеметрию с телом {payload}"):
            response = client.post_telemetry_raw(pump_id, payload)

        assert response.status_code == 422, (
            f"POST /telemetry с телом {payload} должен вернуть 422, "
            f"получен {response.status_code}: {response.text}"
        )

        assert invalid_field in response.text, (
            f"Ответ 422 должен указать на некорректное поле {invalid_field!r}, "
            f"получен ответ {response.text}"
        )
