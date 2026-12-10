from decimal import Decimal
from pathlib import Path

import pytest
from sqlalchemy import text

from tests.integration_tests.network_db_support import run_in_rollback_transaction
from tests.integration_tests.test_work_order_seed_chain_integration import (
    load_work_order,
    run_seed_chain,
)


def test_sketch_rejects_label_with_wrong_target_vertex_coordinates():
    from seeds.runners.seed_office_preview import verify_sketch_target_coordinate_label

    sketch_with_wrong_target = (
        '<svg xmlns="http://www.w3.org/2000/svg">'
        "<text>Целевая вершина</text><text>65.525, 44.8205</text></svg>"
    )
    with pytest.raises(ValueError, match="координат"):
        verify_sketch_target_coordinate_label(sketch_with_wrong_target.encode(), (65.525, 44.8215))


def test_reseeding_preview_preserves_in_progress_work_order_and_edit_version():
    async def reseed_in_progress_work_order(session):
        from seeds.runners.seed_office_preview import ensure_demo_sketch_and_network_edit_settings
        from utility_service.use_cases.deps import get_open_edit_version_service

        await run_seed_chain(session)
        work_order = await load_work_order(session)
        work_order_id, assignee_user_id = work_order.id, work_order.assignee_user_id
        await session.commit()
        await ensure_demo_sketch_and_network_edit_settings(session, b"<svg/>")
        await session.commit()
        open_edit_version_result = await get_open_edit_version_service(session).open_for_work_order(
            work_order_id, assignee_user_id
        )
        edit_version_query = text(
            "SELECT to_jsonb(edit_version) FROM work_order.edit_versions edit_version WHERE id=:id"
        )
        edit_version_params = {"id": open_edit_version_result.edit_version.id}
        edit_version_before_reseed = await session.scalar(edit_version_query, edit_version_params)
        await ensure_demo_sketch_and_network_edit_settings(session, b"<svg/>")
        edit_version_after_reseed = await session.scalar(edit_version_query, edit_version_params)
        assert edit_version_after_reseed == edit_version_before_reseed
        assert (
            await session.scalar(
                text("SELECT status FROM work_order.work_orders WHERE id=:id"),
                {"id": work_order_id},
            )
            == "in_progress"
        )

    run_in_rollback_transaction(reseed_in_progress_work_order)


def test_sketch_foreign_keys_reference_only_the_work_orders_table():
    async def check_sketch_foreign_key_targets(session):
        referenced_tables = (
            await session.scalars(
                text(
                    """
            SELECT confrelid::regclass::text FROM pg_constraint
            WHERE conrelid = 'work_order.work_order_sketches'::regclass AND contype = 'f'
        """
                )
            )
        ).all()
        assert referenced_tables == ["work_order.work_orders"]

    run_in_rollback_transaction(check_sketch_foreign_key_targets)


def test_reseeding_assigned_work_order_preserves_sketch_revision_and_edit_settings():
    async def reseed_assigned_work_order(session):
        from seeds.runners.seed_office_preview import ensure_demo_sketch_and_network_edit_settings

        await run_seed_chain(session)
        demo_sketch_path = Path("/run/sprint3/wo-001-l-003-sketch.svg")
        sketch_svg = (
            demo_sketch_path.read_bytes()
            if demo_sketch_path.exists()
            else b'<svg xmlns="http://www.w3.org/2000/svg"/>'
        )
        await ensure_demo_sketch_and_network_edit_settings(session, sketch_svg)
        await ensure_demo_sketch_and_network_edit_settings(session, sketch_svg)
        seeded_sketch_and_settings = (
            await session.execute(
                text(
                    """
            SELECT ST_X(target), ST_Y(target), vertex_index, content, snap_radius_m,
                   position_tolerance_m, work_order.status, count(*) OVER ()
            FROM work_order.work_order_sketches AS sketch
            JOIN utility_network.default_states AS snapshot ON snapshot.id = sketch.default_state_id
            JOIN utility_network.network_edit_settings USING (network_state_id)
            JOIN work_order.work_orders AS work_order ON work_order.id = snapshot.work_order_id
            WHERE work_order.code = 'WO-001'
        """
                )
            )
        ).one()
        assert tuple(seeded_sketch_and_settings) == (
            65.525,
            44.8215,
            1,
            sketch_svg,
            Decimal("0.10"),
            Decimal("0.10"),
            "assigned",
            1,
        )
        with pytest.raises(ValueError, match="редакц"):
            await ensure_demo_sketch_and_network_edit_settings(session, sketch_svg + b" ")

    run_in_rollback_transaction(reseed_assigned_work_order)
