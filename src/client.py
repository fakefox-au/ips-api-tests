import allure
import requests

from src.constants import API_PREFIX, BASE_URL, REQUEST_TIMEOUT
from src.models import AlertRequest, TelemetryRequest


class PumpsClient:
    timeout = REQUEST_TIMEOUT

    def __init__(self, base_url: str = BASE_URL) -> None:
        self._base_url = base_url.rstrip("/")
        self._session = requests.Session()

    def close(self) -> None:
        self._session.close()

    def _url(self, pump_id: str, path: str) -> str:
        return f"{self._base_url}{API_PREFIX}/{pump_id}{path}"

    @allure.step("GET /status для помпы {pump_id}")
    def get_status(self, pump_id: str) -> requests.Response:
        return self._session.get(self._url(pump_id, "/status"), timeout=self.timeout)

    @allure.step("GET /alerts для помпы {pump_id}")
    def get_alerts(self, pump_id: str) -> requests.Response:
        return self._session.get(self._url(pump_id, "/alerts"), timeout=self.timeout)

    @allure.step("DELETE /alerts для помпы {pump_id}")
    def delete_alert(self, pump_id: str, alert: AlertRequest | None = None) -> requests.Response:
        payload = alert.model_dump(mode="json") if alert is not None else None

        return self._session.delete(
            self._url(pump_id, "/alerts"),
            json=payload,
            timeout=self.timeout,
        )

    @allure.step("DELETE /alerts для помпы {pump_id} с произвольным телом {payload}")
    def delete_alert_raw(self, pump_id: str, payload: dict) -> requests.Response:
        return self._session.delete(
            self._url(pump_id, "/alerts"),
            json=payload,
            timeout=self.timeout,
        )

    @allure.step("DELETE /alerts/all для помпы {pump_id}")
    def delete_all_alerts(self, pump_id: str) -> requests.Response:
        return self._session.delete(self._url(pump_id, "/alerts/all"), timeout=self.timeout)

    @allure.step("POST /alerts/all для помпы {pump_id}")
    def post_alerts_all(self, pump_id: str) -> requests.Response:
        return self._session.post(self._url(pump_id, "/alerts/all"), timeout=self.timeout)

    @allure.step("POST /block/reset для помпы {pump_id}")
    def reset_block(self, pump_id: str) -> requests.Response:
        return self._session.post(self._url(pump_id, "/block/reset"), timeout=self.timeout)

    @allure.step("POST /telemetry для помпы {pump_id}")
    def post_telemetry(self, pump_id: str, telemetry: TelemetryRequest) -> requests.Response:
        return self._session.post(
            self._url(pump_id, "/telemetry"),
            json=telemetry.model_dump(mode="json"),
            timeout=self.timeout,
        )

    @allure.step("POST /telemetry для помпы {pump_id} с произвольным телом {payload}")
    def post_telemetry_raw(self, pump_id: str, payload: dict) -> requests.Response:
        return self._session.post(
            self._url(pump_id, "/telemetry"),
            json=payload,
            timeout=self.timeout,
        )
