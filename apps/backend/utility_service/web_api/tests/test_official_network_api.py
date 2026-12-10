from fastapi.testclient import TestClient

from utility_service.web_api.main import app


def test_reading_official_feeder_requires_login():
    feeder_response = TestClient(app).get(
        "/api/v1/official-network/feeders/6c13a4d8-8d67-4fb3-a1f9-4ea5ab7f0101"
    )
    assert feeder_response.status_code == 401
    assert feeder_response.json()["code"] == "AUTH_REQUIRED"
