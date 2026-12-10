from uuid import uuid4

import httpx
from sqlalchemy import text

from seeds.specs.seed_utility_dataset_specs import UTILITY_FEEDER_ID
from tests.integration_tests.network_db_support import run_in_rollback_transaction
from tests.integration_tests.test_work_order_seed_chain_integration import (
    run_seed_chain,
    load_work_order,
)
from utility_service.infrastructure.postgresql.session import get_session
from utility_service.web_api.api.auth import get_current_user
from utility_service.web_api.main import api
from utility_service.web_api.tests.auth_user_factory import auth_user


def test_editor_and_reviewer_can_read_current_feeder_geometry_and_connections():
    async def check_official_feeder_access(session):
        await run_seed_chain(session)
        work_order = await load_work_order(session)
        await session.execute(
            text(
                """UPDATE utility_network.network_features
            SET geometry = ST_GeomFromText('LINESTRING(65.52 44.82, 65.525 44.822, 65.53 44.82)',4326)
            WHERE asset_code = 'L-003'"""
            )
        )
        api.dependency_overrides[get_session] = lambda: session
        try:
            async with httpx.AsyncClient(
                transport=httpx.ASGITransport(app=api), base_url="http://test"
            ) as api_client:
                for reader_role in ("editor", "reviewer"):
                    feeder_reader = auth_user(reader_role, user_id=work_order.assignee_user_id)
                    api.dependency_overrides[get_current_user] = lambda: feeder_reader
                    feeder_response = await api_client.get(
                        f"/api/v1/official-network/feeders/{UTILITY_FEEDER_ID}"
                    )
                    assert feeder_response.status_code == 200, feeder_response.text
                    official_feeder = feeder_response.json()
                    features_by_id = {
                        feature["id"]: feature for feature in official_feeder["network"]["features"]
                    }
                    official_line = next(
                        feature
                        for feature in features_by_id.values()
                        if feature["properties"]["assetCode"] == "L-003"
                    )
                    assert official_line["geometry"]["coordinates"][1] == [65.525, 44.822]
                    assert official_feeder["networkRevision"] == 1
                    assert "sketch" not in official_feeder
                    connected_asset_codes = {
                        features_by_id[association["fromFeatureId"]]["properties"]["assetCode"]
                        for association in official_feeder["associations"]
                        if association["toFeatureId"] == official_line["id"]
                    }
                    assert connected_asset_codes == {"D-002", "D-003"}
                assert (
                    await api_client.get(f"/api/v1/official-network/feeders/{uuid4()}")
                ).status_code == 404
                api.dependency_overrides[get_current_user] = lambda: auth_user(is_active=False)
                assert (
                    await api_client.get(f"/api/v1/official-network/feeders/{UTILITY_FEEDER_ID}")
                ).status_code == 403
        finally:
            api.dependency_overrides.pop(get_current_user)
            api.dependency_overrides.pop(get_session)

    run_in_rollback_transaction(check_official_feeder_access)
