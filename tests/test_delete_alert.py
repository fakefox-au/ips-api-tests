import allure
import pytest

from src.generators import make_alert
from src.models import AlertLevel


@allure.epic("Pumps")
@allure.feature("Оповещения")
class TestDeleteAlert:
    @allure.story("Негативный сценарий: запрос без тела")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("DELETE /alerts без тела возвращает 422")
    def test_delete_alert_without_body_returns_422(self, client, blocked_pump):
        with allure.step("Удаляем оповещение без тела запроса"):
            response = client.delete_alert(blocked_pump)

        assert response.status_code == 422, (
            f"DELETE /alerts без тела должен вернуть 422, "
            f"получен {response.status_code}: {response.text}"
        )

    @pytest.mark.parametrize(
        ("payload", "invalid_field"),
        [
            pytest.param(
                {"level": "unknown", "timestamp": "2026-01-01T00:00:00"},
                "level",
                id="level-not-in-enum",
            ),
            pytest.param(
                {"level": 123, "timestamp": "2026-01-01T00:00:00"},
                "level",
                id="level-is-not-a-string",
            ),
            pytest.param(
                {"level": "critical", "timestamp": "not-a-date"},
                "timestamp",
                id="timestamp-is-not-a-datetime",
            ),
        ],
    )
    @allure.story("Негативные сценарии: некорректное тело запроса")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("DELETE /alerts с некорректным телом возвращает 422")
    def test_delete_alert_with_invalid_body_returns_422(
        self,
        client,
        pump_id,
        payload: dict,
        invalid_field: str,
    ):
        with allure.step(f"Удаляем оповещение с некорректным телом {payload}"):
            response = client.delete_alert_raw(pump_id, payload)

        assert response.status_code == 422, (
            f"DELETE /alerts с телом {payload} должен вернуть 422, "
            f"получен {response.status_code}: {response.text}"
        )

        assert invalid_field in response.text, (
            f"Ответ 422 должен указать на некорректное поле {invalid_field!r}, "
            f"получен ответ {response.text}"
        )

    @pytest.mark.parametrize(
        "alert_level",
        [
            pytest.param(AlertLevel.CRITICAL, id="delete-critical-alert"),
            pytest.param(AlertLevel.WARNING, id="delete-warning-alert"),
            pytest.param(AlertLevel.NOTIFICATION, id="delete-notification-alert"),
        ],
    )
    @allure.story("Позитивный сценарий: удаление оповещения по уровню и timestamp")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("DELETE /alerts с валидным телом удаляет оповещение")
    def test_delete_alert_with_valid_body_returns_200(
        self,
        client,
        blocked_pump,
        alert_level: AlertLevel,
    ):
        alert = make_alert(alert_level)

        with allure.step(f"Удаляем оповещение уровня {alert_level} с валидным телом"):
            response = client.delete_alert(blocked_pump, alert)

        assert response.status_code == 200, (
            f"DELETE /alerts с валидным телом {alert} должен вернуть 200, "
            f"получен {response.status_code}: {response.text}. "
            f"(тестовый баг)"
        )
