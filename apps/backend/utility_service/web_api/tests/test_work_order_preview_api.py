import pytest
from fastapi.testclient import TestClient

from utility_service.web_api.main import app


@pytest.mark.parametrize(
    "work_order_resource_path",
    ["preview", "sketches/6c13a4d8-8d67-4fb3-a1f9-4ea5ab7f0501/revisions/1"],
)
def test_work_order_preview_and_sketch_revision_require_login(work_order_resource_path):
    work_order_response = TestClient(app).get(
        f"/api/v1/work-orders/6c13a4d8-8d67-4fb3-a1f9-4ea5ab7f0401/{work_order_resource_path}"
    )
    assert work_order_response.status_code == 401
