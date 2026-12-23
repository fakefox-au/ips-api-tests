import allure
import pytest

from src.constants import (
    AUTO_SLOWDOWN_ACTION,
    AUTO_SPEEDUP_ACTION,
    CRITICAL_HIGH_GLUCOSE_VALUE,
    CRITICAL_HIGH_MESSAGE,
    CRITICAL_LOW_GLUCOSE_VALUE,
    CRITICAL_LOW_MESSAGE,
    INSULIN_BLOCKED_ACTION,
    MAX_INSULIN_ACTION,
    MINIMAL_INSULIN_ACTION,
    NORMAL_ACTION,
    NORMAL_GLUCOSE_VALUE,
    NORMAL_MESSAGE,
    NOTIFICATION_HIGH_GLUCOSE_VALUE,
    NOTIFICATION_HIGH_MESSAGE,
    NOTIFICATION_LOW_GLUCOSE_VALUE,
    NOTIFICATION_LOW_MESSAGE,
    WARNING_HIGH_MESSAGE,
    WARNING_LOW_GLUCOSE_VALUE,
    WARNING_LOW_MESSAGE,
)
from src.models import AlertLevel, BolusStatus, GlucoseLevel, PumpStateResponse


def assert_status(response, expected: PumpStateResponse, context: str) -> None:
    assert response.status_code == 200, (
        f"GET /status для {context} должен вернуть 200, "
        f"получен {response.status_code}: {response.text}"
    )

    status = PumpStateResponse.model_validate(response.json())

    assert status == expected, (
        f"Статус помпы {context} должен быть равен {expected}, получен {status}"
    )


@allure.epic("Pumps")
@allure.feature("Статус помпы")
class TestGetStatus:
    @allure.story("Позитивный сценарий: новая помпа создаётся со значениями по умолчанию")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("Статус новой помпы содержит значения по умолчанию")
    def test_status_of_new_pump_returns_default_state(self, client, pump_id):
        expected = PumpStateResponse(
            is_on=True,
            current_glucose_value=None,
            glucose_level=GlucoseLevel.NORMAL,
            alert_level=AlertLevel.OFF,
            bolus_status=BolusStatus.ALLOWED,
            basal_speed_pc=100,
            manual_action_required=False,
            message="",
            action_message="",
            alerts_count=0,
        )

        with allure.step(f"Запрашиваем статус новой помпы {pump_id}"):
            response = client.get_status(pump_id)

        assert_status(response, expected, f"новой помпе {pump_id}")

    @pytest.mark.parametrize(
        (
            "glucose_value",
            "glucose_level",
            "alert_level",
            "bolus_status",
            "basal_speed_pc",
            "manual_action_required",
            "alerts_count",
            "message",
            "action_message",
        ),
        [
            # глубина критического понижения: помпа блокируется полностью
            pytest.param(
                CRITICAL_LOW_GLUCOSE_VALUE,
                GlucoseLevel.LOW,
                AlertLevel.CRITICAL,
                BolusStatus.BLOCKED,
                0,
                True,
                1,
                CRITICAL_LOW_MESSAGE,
                INSULIN_BLOCKED_ACTION,
                id="2_0-deep-critical-low-blocks-pump",
            ),
            # граница критического понижения: 2.8 ещё критично, 2.85 уже нет
            pytest.param(
                2.8,
                GlucoseLevel.LOW,
                AlertLevel.CRITICAL,
                BolusStatus.BLOCKED,
                0,
                True,
                1,
                CRITICAL_LOW_MESSAGE,
                INSULIN_BLOCKED_ACTION,
                id="2_8-on-critical-low-boundary",
            ),
            pytest.param(
                2.85,
                GlucoseLevel.LOW,
                AlertLevel.WARNING,
                BolusStatus.SUSPENDED,
                20,
                False,
                1,
                WARNING_LOW_MESSAGE,
                MINIMAL_INSULIN_ACTION,
                id="2_85-just-above-critical-low-boundary",
            ),
            # глубина предупреждения о понижении
            pytest.param(
                WARNING_LOW_GLUCOSE_VALUE,
                GlucoseLevel.LOW,
                AlertLevel.WARNING,
                BolusStatus.SUSPENDED,
                20,
                False,
                1,
                WARNING_LOW_MESSAGE,
                MINIMAL_INSULIN_ACTION,
                id="3_0-typical-warning-low",
            ),
            # граница оповещения о понижении: 3.9 warning, 4.0 notification
            pytest.param(
                3.9,
                GlucoseLevel.LOW,
                AlertLevel.WARNING,
                BolusStatus.SUSPENDED,
                20,
                False,
                1,
                WARNING_LOW_MESSAGE,
                MINIMAL_INSULIN_ACTION,
                id="3_9-just-below-notification-boundary",
            ),
            pytest.param(
                NOTIFICATION_LOW_GLUCOSE_VALUE,
                GlucoseLevel.LOW,
                AlertLevel.NOTIFICATION,
                BolusStatus.WITH_WARNING,
                50,
                False,
                1,
                NOTIFICATION_LOW_MESSAGE,
                AUTO_SLOWDOWN_ACTION,
                id="4_0-on-notification-low-boundary",
            ),
            # граница low/normal: 4.5 ещё low, 4.55 уже normal
            pytest.param(
                4.5,
                GlucoseLevel.LOW,
                AlertLevel.NOTIFICATION,
                BolusStatus.WITH_WARNING,
                50,
                False,
                1,
                NOTIFICATION_LOW_MESSAGE,
                AUTO_SLOWDOWN_ACTION,
                id="4_5-on-low-upper-boundary",
            ),
            pytest.param(
                4.55,
                GlucoseLevel.NORMAL,
                AlertLevel.OFF,
                BolusStatus.ALLOWED,
                100,
                False,
                0,
                NORMAL_MESSAGE,
                NORMAL_ACTION,
                id="4_55-just-above-low-upper-boundary",
            ),
            # типичное нормальное значение
            pytest.param(
                NORMAL_GLUCOSE_VALUE,
                GlucoseLevel.NORMAL,
                AlertLevel.OFF,
                BolusStatus.ALLOWED,
                100,
                False,
                0,
                NORMAL_MESSAGE,
                NORMAL_ACTION,
                id="5_5-typical-normal-glucose",
            ),
            # граница normal/high: 9.9 ещё normal, 10.0 уже high
            pytest.param(
                9.9,
                GlucoseLevel.NORMAL,
                AlertLevel.OFF,
                BolusStatus.ALLOWED,
                100,
                False,
                0,
                NORMAL_MESSAGE,
                NORMAL_ACTION,
                id="9_9-just-below-high-lower-boundary",
            ),
            pytest.param(
                NOTIFICATION_HIGH_GLUCOSE_VALUE,
                GlucoseLevel.HIGH,
                AlertLevel.NOTIFICATION,
                BolusStatus.ALLOWED,
                120,
                False,
                1,
                NOTIFICATION_HIGH_MESSAGE,
                AUTO_SPEEDUP_ACTION,
                id="10_0-on-high-lower-boundary",
            ),
            # граница notification/warning на повышении: 13.5 notification, 13.9 warning
            pytest.param(
                13.5,
                GlucoseLevel.HIGH,
                AlertLevel.NOTIFICATION,
                BolusStatus.ALLOWED,
                120,
                False,
                1,
                NOTIFICATION_HIGH_MESSAGE,
                AUTO_SPEEDUP_ACTION,
                id="13_5-on-high-notification-boundary",
            ),
            pytest.param(
                13.9,
                GlucoseLevel.HIGH,
                AlertLevel.WARNING,
                BolusStatus.ALLOWED,
                180,
                False,
                1,
                WARNING_HIGH_MESSAGE,
                MAX_INSULIN_ACTION,
                id="13_9-just-above-high-notification-boundary",
            ),
            # граница warning/critical на повышении: 16.5 warning, 16.9 critical
            pytest.param(
                16.5,
                GlucoseLevel.HIGH,
                AlertLevel.WARNING,
                BolusStatus.ALLOWED,
                180,
                False,
                1,
                WARNING_HIGH_MESSAGE,
                MAX_INSULIN_ACTION,
                id="16_5-on-high-warning-boundary",
            ),
            pytest.param(
                16.9,
                GlucoseLevel.HIGH,
                AlertLevel.CRITICAL,
                BolusStatus.LIMIT_CHECK,
                250,
                False,
                1,
                CRITICAL_HIGH_MESSAGE,
                MAX_INSULIN_ACTION,
                id="16_9-just-above-high-warning-boundary",
            ),
            # глубина критического повышения
            pytest.param(
                CRITICAL_HIGH_GLUCOSE_VALUE,
                GlucoseLevel.HIGH,
                AlertLevel.CRITICAL,
                BolusStatus.LIMIT_CHECK,
                250,
                False,
                1,
                CRITICAL_HIGH_MESSAGE,
                MAX_INSULIN_ACTION,
                id="20_0-deep-critical-high",
            ),
        ],
    )
    @allure.story("Граничные и эквивалентные значения глюкозы в статусе помпы")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("Статус помпы при глюкозе {glucose_value} ммоль/л")
    def test_status_reflects_glucose_value(
        self,
        client,
        pump_with_glucose,
        glucose_value: float,
        glucose_level: GlucoseLevel,
        alert_level: AlertLevel,
        bolus_status: BolusStatus,
        basal_speed_pc: int,
        manual_action_required: bool,
        alerts_count: int,
        message: str,
        action_message: str,
    ):
        pump_id = pump_with_glucose(glucose_value)

        expected = PumpStateResponse(
            is_on=True,
            current_glucose_value=glucose_value,
            glucose_level=glucose_level,
            alert_level=alert_level,
            bolus_status=bolus_status,
            basal_speed_pc=basal_speed_pc,
            manual_action_required=manual_action_required,
            message=message,
            action_message=action_message,
            alerts_count=alerts_count,
        )

        with allure.step(f"Запрашиваем статус помпы с глюкозой {glucose_value} ммоль/л"):
            response = client.get_status(pump_id)

        assert_status(response, expected, f"помпе с глюкозой {glucose_value} ммоль/л")

    @pytest.mark.parametrize(
        "invalid_pump_id",
        [
            pytest.param("", id="empty-pump-id"),
            pytest.param("a%2Fb", id="pump-id-with-encoded-slash"),
        ],
    )
    @allure.story("Негативные сценарии: некорректный идентификатор помпы")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("GET /status с некорректным pump_id возвращает 404")
    def test_status_with_invalid_pump_id_returns_404(self, client, invalid_pump_id: str):
        with allure.step(f"Запрашиваем статус с pump_id {invalid_pump_id!r}"):
            response = client.get_status(invalid_pump_id)

        assert response.status_code == 404, (
            f"GET /status с pump_id {invalid_pump_id!r} должен вернуть 404, "
            f"получен {response.status_code}: {response.text}"
        )
