from uuid import uuid4

import httpx
from sqlalchemy import text

from seeds.runners.seed_office_preview import ensure_demo_sketch_and_network_edit_settings
from tests.integration_tests.network_db_support import run_in_rollback_transaction
from tests.integration_tests.test_work_order_seed_chain_integration import (
    run_seed_chain,
    load_work_order,
)
from utility_service.infrastructure.postgresql.session import get_consistent_read_session
from utility_service.web_api.api.auth import get_current_user
from utility_service.web_api.main import api
from utility_service.web_api.tests.auth_user_factory import auth_user


def test_assignee_can_preview_pinned_snapshot_and_open_sketch_without_starting_work_order():
    async def check_assigned_work_order_preview_access(session):
        await run_seed_chain(session)
        work_order = await load_work_order(session)
        requesting_user = auth_user(user_id=work_order.assignee_user_id)
        api.dependency_overrides[get_current_user] = lambda: requesting_user
        api.dependency_overrides[get_consistent_read_session] = lambda: session
        try:
            async with httpx.AsyncClient(
                transport=httpx.ASGITransport(app=api), base_url="http://test"
            ) as api_client:
                work_order_url = f"/api/v1/work-orders/{work_order.id}"
                preview_without_sketch = await api_client.get(work_order_url + "/preview")
                assert preview_without_sketch.status_code == 200, preview_without_sketch.text
                assert preview_without_sketch.json()["sketch"] is None
                await ensure_demo_sketch_and_network_edit_settings(session, b"<svg/>")
                await session.execute(
                    text(
                        """UPDATE utility_network.network_features
                    SET geometry = ST_GeomFromText('LINESTRING(65.52 44.82,65.525 44.822,65.53 44.82)',4326)
                    WHERE asset_code='L-003'"""
                    )
                )
                for _ in range(2):
                    preview_response = await api_client.get(work_order_url + "/preview")
                    assert preview_response.status_code == 200, preview_response.text
                    work_order_preview = preview_response.json()
                    assert work_order_preview["status"] == "assigned"
                    work_order_sketch = work_order_preview["sketch"]
                    assert work_order_sketch["target"] == [65.525, 44.8215]
                    assert work_order_sketch["srid"] == 4326
                    snapshot_line = next(
                        feature
                        for feature in work_order_preview["features"]["features"]
                        if feature["id"] == work_order_sketch["featureId"]
                    )
                    assert snapshot_line["geometry"]["coordinates"][1] == [65.525, 44.8205]
                    sketch_revision_url = (
                        f"{work_order_url}/sketches/{work_order_sketch['id']}/revisions/1"
                    )
                    sketch_response = await api_client.get(sketch_revision_url)
                    assert sketch_response.content == b"<svg/>"
                    assert "no-store" in sketch_response.headers["cache-control"]
                assert (
                    await session.scalar(
                        text(
                            "SELECT count(*) FROM work_order.edit_versions WHERE work_order_id=:id"
                        ),
                        {"id": work_order.id},
                    )
                    == 0
                )
                await session.execute(
                    text(
                        """UPDATE utility_network.default_state_features
                    SET geometry=ST_SetSRID(ST_MakePoint(0,0),4326) WHERE asset_code='D-002'"""
                    )
                )
                preview_in_work_area = (await api_client.get(work_order_url + "/preview")).json()
                visible_feature_ids = {
                    feature["id"] for feature in preview_in_work_area["features"]["features"]
                }
                assert all(
                    association["fromFeatureId"] in visible_feature_ids
                    and association["toFeatureId"] in visible_feature_ids
                    for association in preview_in_work_area["associations"]
                )
                await session.execute(
                    text("UPDATE work_order.work_order_sketches SET default_state_id=:id"),
                    {"id": uuid4()},
                )
                assert (await api_client.get(work_order_url + "/preview")).status_code == 422
                assert (await api_client.get(sketch_revision_url)).status_code == 422
                for unassigned_user_role, expected_status_code in (
                    ("editor", 404),
                    ("reviewer", 403),
                ):
                    requesting_user = auth_user(unassigned_user_role)
                    preview_response = await api_client.get(work_order_url + "/preview")
                    assert preview_response.status_code == expected_status_code
                    sketch_response = await api_client.get(sketch_revision_url)
                    assert sketch_response.status_code == expected_status_code
        finally:
            api.dependency_overrides.pop(get_current_user)
            api.dependency_overrides.pop(get_consistent_read_session)

    run_in_rollback_transaction(check_assigned_work_order_preview_access)
