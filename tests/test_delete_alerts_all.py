import allure
import pytest

from src.models import AlertResponse, PumpStateResponse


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

        alerts = [AlertResponse.model_validate(item) for item in response.json()]

        assert alerts == [], (
            f"После удаления всех оповещений должен вернуться пустой список, "
            f"получен {alerts}"
        )

    @allure.story("Позитивный сценарий: удаление всех оповещений очищает список и счётчик")
    @allure.severity(allure.severity_level.CRITICAL)
    @allure.title("DELETE /alerts/all очищает оповещения и обнуляет alerts_count")
    def test_delete_all_alerts_clears_alerts_and_counter(self, client, blocked_pump):
        with allure.step("Проверяем, что оповещение создано"):
            before = client.get_alerts(blocked_pump)
            alerts_before = [AlertResponse.model_validate(item) for item in before.json()]

        assert len(alerts_before) == 1, (
            f"Перед удалением ожидаётся одно оповещение, получено {len(alerts_before)}: "
            f"{alerts_before}"
        )

        with allure.step("Удаляем все оповещения"):
            response = client.delete_all_alerts(blocked_pump)

        assert response.status_code == 200, (
            f"DELETE /alerts/all должен вернуть 200, "
            f"получен {response.status_code}: {response.text}"
        )

        cleared = [AlertResponse.model_validate(item) for item in response.json()]

        assert cleared == [], (
            f"Ответ DELETE /alerts/all должен содержать пустой список, получен {cleared}"
        )

        with allure.step("Проверяем, что список оповещений пуст"):
            after = client.get_alerts(blocked_pump)
            alerts_after = [AlertResponse.model_validate(item) for item in after.json()]

        assert alerts_after == [], (
            f"После удаления всех оповещений список должен быть пуст, получен {alerts_after}"
        )

        with allure.step("Проверяем счётчик оповещений в статусе"):
            status_response = client.get_status(blocked_pump)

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
