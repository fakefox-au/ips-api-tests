import allure
import pytest

from src.constants import (
    BLOCK_RESET_OK_MESSAGE,
    BLOCK_RESET_REFUSED_MESSAGE,
    CRITICAL_LOW_GLUCOSE_VALUE,
    NORMAL_GLUCOSE_VALUE,
)
from src.models import PumpStateResponse, ResetBlockResponse


@allure.epic("Pumps")
@allure.feature("Снятие блокировки")
class TestBlockReset:
    @allure.story("Негативный сценарий: снимать блокировку нечего")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("POST /block/reset на новой помпе возвращает 403")
    def test_block_reset_on_new_pump_returns_403(self, client, pump_id):
        with allure.step("Запрашиваем снятие блокировки на новой помпе"):
            response = client.reset_block(pump_id)

        assert response.status_code == 403, (
            f"POST /block/reset на новой помпе (блокировки не было) должен вернуть 403, "
            f"получен {response.status_code}: {response.text}"
        )

        reset = ResetBlockResponse.model_validate(response.json())
        expected = ResetBlockResponse(status="FAILED", message=BLOCK_RESET_REFUSED_MESSAGE)

        assert reset == expected, (
            f"Ответ снятия блокировки на новой помпе должен быть равен {expected}, "
            f"получен {reset}"
        )

    @allure.story("Негативный сценарий: низкая глюкоза запрещает снятие блокировки")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("POST /block/reset при критически низкой глюкозе возвращает 403")
    def test_block_reset_while_glucose_is_low_returns_403(self, client, blocked_pump):
        with allure.step("Запрашиваем снятие блокировки при низкой глюкозе"):
            response = client.reset_block(blocked_pump)

        assert response.status_code == 403, (
            f"POST /block/reset при критически низкой глюкозе должен вернуть 403, "
            f"получен {response.status_code}: {response.text}"
        )

        reset = ResetBlockResponse.model_validate(response.json())
        expected = ResetBlockResponse(status="FAILED", message=BLOCK_RESET_REFUSED_MESSAGE)

        assert reset == expected, (
            f"Ответ снятия блокировки при низкой глюкозе должен быть равен {expected}, "
            f"получен {reset}"
        )

    @allure.story("Позитивный сценарий: после нормализации глюкозы блокировка снимается")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("POST /block/reset после нормализации глюкозы возвращает 200 OK")
    def test_block_reset_after_glucose_normalization_returns_200(
        self,
        client,
        pump_with_glucose,
    ):
        pump_id = pump_with_glucose(CRITICAL_LOW_GLUCOSE_VALUE)
        pump_id = pump_with_glucose(NORMAL_GLUCOSE_VALUE)

        with allure.step("Запрашиваем снятие блокировки после нормализации глюкозы"):
            response = client.reset_block(pump_id)

        assert response.status_code == 200, (
            f"POST /block/reset после нормализации глюкозы должен вернуть 200, "
            f"получен {response.status_code}: {response.text}"
        )

        reset = ResetBlockResponse.model_validate(response.json())
        expected = ResetBlockResponse(status="OK", message=BLOCK_RESET_OK_MESSAGE)

        assert reset == expected, (
            f"Ответ снятия блокировки после нормализации должен быть равен {expected}, "
            f"получен {reset}"
        )

        with allure.step("Проверяем статус помпы после снятия блокировки"):
            status_response = client.get_status(pump_id)

        status = PumpStateResponse.model_validate(status_response.json())

        assert status.manual_action_required is False, (
            f"После снятия блокировки помпа не должна требовать ручного действия, "
            f"получен статус {status}"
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
    @allure.title("POST /block/reset с некорректным pump_id возвращает 404")
    def test_block_reset_with_invalid_pump_id_returns_404(
        self,
        client,
        invalid_pump_id: str,
    ):
        with allure.step(f"Запрашиваем снятие блокировки с pump_id {invalid_pump_id!r}"):
            response = client.reset_block(invalid_pump_id)

        assert response.status_code == 404, (
            f"POST /block/reset с pump_id {invalid_pump_id!r} должен вернуть 404, "
            f"получен {response.status_code}: {response.text}"
        )
