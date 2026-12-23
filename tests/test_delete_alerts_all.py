import allure
import pytest

from src.helpers import parse_alerts
from src.models import PumpStateResponse


@allure.epic("Pumps")
@allure.feature("Оповещения")
class TestDeleteAllAlerts:
    @allure.story("Позитивный сценарий: у новой помпы удалять нечего")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("DELETE /alerts/all новой помпы возвращает пустой список")
    def test_delete_all_alerts_of_new_pump_returns_empty_list(self, client, pump_id):
        with allure.step("Удаляем все оповещения новой помпы"):
            response = client.delete_all_alerts(pump_id)

        assert response.status_code == 200, (
            f"DELETE /alerts/all новой помпы должен вернуть 200, "
            f"получен {response.status_code}: {response.text}"
        )

        alerts = parse_alerts(response.json())

        assert alerts == [], (
            f"После удаления всех оповещений должен вернуться пустой список, "
            f"получен {alerts}"
        )

    @allure.story("Позитивный сценарий: удаление всех оповещений возвращает пустой список")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("DELETE /alerts/all очищает список оповещений в ответе")
    def test_delete_all_alerts_returns_empty_list_for_pump_with_alerts(
        self,
        client,
        blocked_pump,
    ):
        with allure.step("Удаляем все оповещения помпы с оповещением"):
            response = client.delete_all_alerts(blocked_pump)

        assert response.status_code == 200, (
            f"DELETE /alerts/all должен вернуть 200, "
            f"получен {response.status_code}: {response.text}"
        )

        cleared = parse_alerts(response.json())

        assert cleared == [], (
            f"Ответ DELETE /alerts/all должен содержать пустой список, получен {cleared}"
        )

    @allure.story("Позитивный сценарий: после удаления список оповещений пуст")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("GET /alerts после удаления всех оповещений возвращает пустой список")
    def test_delete_all_alerts_clears_alert_list(self, client, blocked_pump):
        with allure.step("Удаляем все оповещения помпы с оповещением"):
            response = client.delete_all_alerts(blocked_pump)

        assert response.status_code == 200, (
            f"DELETE /alerts/all должен вернуть 200, "
            f"получен {response.status_code}: {response.text}"
        )

        with allure.step("Запрашиваем оповещения после удаления"):
            after = client.get_alerts(blocked_pump)

        assert after.status_code == 200, (
            f"GET /alerts после удаления должен вернуть 200, "
            f"получен {after.status_code}: {after.text}"
        )

        alerts_after = parse_alerts(after.json())

        assert alerts_after == [], (
            f"После удаления всех оповещений список должен быть пуст, получен {alerts_after}"
        )

    @allure.story("Позитивный сценарий: после удаления счётчик оповещений обнулён")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("DELETE /alerts/all обнуляет alerts_count в статусе помпы")
    def test_delete_all_alerts_resets_alerts_counter(self, client, blocked_pump):
        with allure.step("Удаляем все оповещения помпы с оповещением"):
            response = client.delete_all_alerts(blocked_pump)

        assert response.status_code == 200, (
            f"DELETE /alerts/all должен вернуть 200, "
            f"получен {response.status_code}: {response.text}"
        )

        with allure.step("Запрашиваем статус помпы после удаления"):
            status_response = client.get_status(blocked_pump)

        assert status_response.status_code == 200, (
            f"GET /status после удаления должен вернуть 200, "
            f"получен {status_response.status_code}: {status_response.text}"
        )

        status = PumpStateResponse.model_validate(status_response.json())

        assert status.alerts_count == 0, (
            f"После удаления всех оповещений alerts_count должен быть 0, "
            f"получен {status.alerts_count} в статусе {status}"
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
    @allure.title("DELETE /alerts/all с некорректным pump_id возвращает 404")
    def test_delete_all_alerts_with_invalid_pump_id_returns_404(
        self,
        client,
        invalid_pump_id: str,
    ):
        with allure.step(f"Удаляем все оповещения с pump_id {invalid_pump_id!r}"):
            response = client.delete_all_alerts(invalid_pump_id)

        assert response.status_code == 404, (
            f"DELETE /alerts/all с pump_id {invalid_pump_id!r} должен вернуть 404, "
            f"получен {response.status_code}: {response.text}"
        )
