import allure
import pytest

from src.constants import METHOD_NOT_ALLOWED_DETAIL


@allure.epic("Pumps")
@allure.feature("Оповещения")
class TestPostAlertsAll:
    @allure.story("Негативный сценарий: метод отсутствует в спецификации")
    @allure.severity(allure.severity_level.NORMAL)
    @allure.title("POST /alerts/all возвращает 405 Method Not Allowed")
    def test_post_alerts_all_returns_405(self, client, pump_id):
        with allure.step("Отправляем POST /alerts/all"):
            response = client.post_alerts_all(pump_id)

        assert response.status_code == 405, (
            f"POST /alerts/all должен вернуть 405 (метод отсутствует в OpenAPI-спецификации), "
            f"получен {response.status_code}: {response.text}"
        )

        detail = response.json().get("detail")

        assert detail == METHOD_NOT_ALLOWED_DETAIL, (
            f"Тело ответа POST /alerts/all должно содержать detail "
            f"{METHOD_NOT_ALLOWED_DETAIL!r}, получен {detail!r}"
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
    @allure.title("POST /alerts/all с некорректным pump_id возвращает 404")
    def test_post_alerts_all_with_invalid_pump_id_returns_404(
        self,
        client,
        invalid_pump_id: str,
    ):
        with allure.step(f"Отправляем POST /alerts/all с pump_id {invalid_pump_id!r}"):
            response = client.post_alerts_all(invalid_pump_id)

        assert response.status_code == 404, (
            f"POST /alerts/all с pump_id {invalid_pump_id!r} должен вернуть 404, "
            f"получен {response.status_code}: {response.text}"
        )
