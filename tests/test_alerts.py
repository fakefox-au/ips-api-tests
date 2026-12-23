from datetime import datetime

import allure
import pytest

from src.constants import (
    AUTO_SLOWDOWN_ACTION,
    CRITICAL_LEVEL_STR,
    CRITICAL_LOW_GLUCOSE_VALUE,
    CRITICAL_LOW_MESSAGE,
    INSULIN_BLOCKED_ACTION,
    MINIMAL_INSULIN_ACTION,
    NOTIFICATION_LEVEL_STR,
    NOTIFICATION_LOW_GLUCOSE_VALUE,
    NOTIFICATION_LOW_MESSAGE,
    WARNING_LEVEL_STR,
    WARNING_LOW_GLUCOSE_VALUE,
    WARNING_LOW_MESSAGE,
)
from src.models import AlertLevel, AlertResponse


@allure.epic("Pumps")
@allure.feature("Оповещения")
class TestGetAlerts:
    @allure.story("Позитивный сценарий: у новой помпы оповещений нет")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("GET /alerts новой помпы возвращает пустой список")
    def test_get_alerts_of_new_pump_returns_empty_list(self, client, pump_id):
        with allure.step(f"Запрашиваем оповещения новой помпы {pump_id}"):
            response = client.get_alerts(pump_id)

        assert response.status_code == 200, (
            f"GET /alerts новой помпы должен вернуть 200, "
            f"получен {response.status_code}: {response.text}"
        )

        alerts = [AlertResponse.model_validate(item) for item in response.json()]

        assert alerts == [], (
            f"У новой помпы не должно быть оповещений, получен список {alerts}"
        )

    @pytest.mark.parametrize(
        ("glucose_value", "level", "level_str", "message", "action_message"),
        [
            pytest.param(
                CRITICAL_LOW_GLUCOSE_VALUE,
                AlertLevel.CRITICAL,
                CRITICAL_LEVEL_STR,
                CRITICAL_LOW_MESSAGE,
                INSULIN_BLOCKED_ACTION,
                id="critical-alert-on-deep-low-glucose",
            ),
            pytest.param(
                WARNING_LOW_GLUCOSE_VALUE,
                AlertLevel.WARNING,
                WARNING_LEVEL_STR,
                WARNING_LOW_MESSAGE,
                MINIMAL_INSULIN_ACTION,
                id="warning-alert-on-warning-low-glucose",
            ),
            pytest.param(
                NOTIFICATION_LOW_GLUCOSE_VALUE,
                AlertLevel.NOTIFICATION,
                NOTIFICATION_LEVEL_STR,
                NOTIFICATION_LOW_MESSAGE,
                AUTO_SLOWDOWN_ACTION,
                id="notification-alert-on-notification-low-glucose",
            ),
        ],
    )
    @allure.story("Позитивные сценарии: оповещение создаётся при отклонении глюкозы")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("GET /alerts возвращает созданное оповещение уровня {level}")
    def test_get_alerts_returns_created_alert(
        self,
        client,
        pump_with_glucose,
        glucose_value: float,
        level: AlertLevel,
        level_str: str,
        message: str,
        action_message: str,
    ):
        pump_id = pump_with_glucose(glucose_value)

        with allure.step(f"Запрашиваем оповещения помпы с глюкозой {glucose_value} ммоль/л"):
            response = client.get_alerts(pump_id)

        assert response.status_code == 200, (
            f"GET /alerts должен вернуть 200, "
            f"получен {response.status_code}: {response.text}"
        )

        alerts = [AlertResponse.model_validate(item) for item in response.json()]

        assert len(alerts) == 1, (
            f"После одного отклонения глюкозы {glucose_value} ожидаётся одно оповещение, "
            f"получено {len(alerts)}: {alerts}"
        )

        alert = alerts[0]

        assert isinstance(alert.timestamp, datetime), (
            f"timestamp оповещения должен быть датой, получен {alert.timestamp!r}"
        )

        expected = AlertResponse(
            level=level,
            level_str=level_str,
            message=message,
            action_message=action_message,
            timestamp=alert.timestamp,
        )

        assert alert == expected, (
            f"Оповещение при глюкозе {glucose_value} ммоль/л должно быть равено {expected}, "
            f"получено {alert}"
        )

    @pytest.mark.parametrize(
        "invalid_pump_id",
        [
            pytest.param("", id="empty-pump-id"),
            pytest.param("a%2Fb", id="pump-id-with-encoded-slash"),
        ],
    )
    @allure.story("Негативные сценарии: некорректный идентификатор помпы")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("GET /alerts с некорректным pump_id возвращает 404")
    def test_get_alerts_with_invalid_pump_id_returns_404(self, client, invalid_pump_id: str):
        with allure.step(f"Запрашиваем оповещения с pump_id {invalid_pump_id!r}"):
            response = client.get_alerts(invalid_pump_id)

        assert response.status_code == 404, (
            f"GET /alerts с pump_id {invalid_pump_id!r} должен вернуть 404, "
            f"получен {response.status_code}: {response.text}"
        )
