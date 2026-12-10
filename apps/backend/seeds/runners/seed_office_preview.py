"""Install the first revision of the synthetic WO-001 evidence, once."""

import asyncio
from decimal import Decimal
from pathlib import Path
from uuid import UUID
from xml.etree import ElementTree

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from seeds.specs.seed_utility_dataset_specs import UTILITY_EDITABLE_LINE_SPEC
from seeds.specs.seed_work_order_specs import SEED_WORK_ORDER_SPEC
from utility_service.infrastructure.postgresql.models.utility_network import (
    DefaultState,
    DefaultStateFeature,
    FeatureType,
    NetworkEditSettings,
)
from utility_service.infrastructure.postgresql.models.work_order import WorkOrderSketch
from utility_service.infrastructure.postgresql.session import SessionFactory


DEMO_SKETCH_PATH = Path("/run/sprint3/wo-001-l-003-sketch.svg")
DEMO_SKETCH_ID = UUID("6c13a4d8-8d67-4fb3-a1f9-4ea5ab7f0501")
TARGET_VERTEX_COORDINATES = (65.525, 44.8215)


def verify_sketch_target_coordinate_label(
    sketch_svg: bytes, expected_coordinates: tuple[float, float]
) -> None:
    sketch_labels = [
        "".join(text_element.itertext()).strip()
        for text_element in ElementTree.fromstring(sketch_svg).iter(
            "{http://www.w3.org/2000/svg}text"
        )
    ]
    target_coordinate_labels = [
        coordinate_label
        for heading, coordinate_label in zip(sketch_labels, sketch_labels[1:])
        if heading == "Целевая вершина"
    ]
    if len(target_coordinate_labels) != 1 or (
        tuple(float(coordinate) for coordinate in target_coordinate_labels[0].split(","))
        != expected_coordinates
    ):
        raise ValueError("Подписанные координаты целевой вершины расходятся с меткой эскиза.")


async def ensure_demo_sketch_and_network_edit_settings(
    session: AsyncSession, sketch_svg: bytes
) -> None:
    # Serialize competing initializations against the same pinned snapshot.
    work_order_snapshot = (
        await session.scalars(
            select(DefaultState)
            .where(DefaultState.work_order_id == SEED_WORK_ORDER_SPEC.id)
            .with_for_update()
        )
    ).one()
    editable_line_id = (
        await session.scalars(
            select(DefaultStateFeature.feature_id).where(
                DefaultStateFeature.default_state_id == work_order_snapshot.id,
                DefaultStateFeature.asset_code == UTILITY_EDITABLE_LINE_SPEC.asset_code,
                DefaultStateFeature.feature_type == FeatureType.LINE,
            )
        )
    ).one()
    await session.execute(
        insert(NetworkEditSettings)
        .values(
            network_state_id=work_order_snapshot.network_state_id,
            snap_radius_m=Decimal("0.10"),
            position_tolerance_m=Decimal("0.10"),
        )
        .on_conflict_do_nothing(index_elements=["network_state_id"])
    )
    existing_sketch_with_target = (
        await session.execute(
            select(
                WorkOrderSketch,
                func.ST_X(WorkOrderSketch.target),
                func.ST_Y(WorkOrderSketch.target),
            ).where(WorkOrderSketch.id == DEMO_SKETCH_ID, WorkOrderSketch.revision == 1)
        )
    ).one_or_none()
    if existing_sketch_with_target is not None:
        stored_sketch, target_longitude, target_latitude = existing_sketch_with_target
        if (
            stored_sketch.work_order_id,
            stored_sketch.default_state_id,
            stored_sketch.feature_id,
            stored_sketch.vertex_index,
            target_longitude,
            target_latitude,
            stored_sketch.content,
        ) != (
            SEED_WORK_ORDER_SPEC.id,
            work_order_snapshot.id,
            editable_line_id,
            1,
            *TARGET_VERTEX_COORDINATES,
            sketch_svg,
        ):
            raise ValueError("Содержимое существующей редакции учебного эскиза отличается.")
        return
    session.add(
        WorkOrderSketch(
            id=DEMO_SKETCH_ID,
            revision=1,
            work_order_id=SEED_WORK_ORDER_SPEC.id,
            default_state_id=work_order_snapshot.id,
            feature_id=editable_line_id,
            vertex_index=1,
            target=func.ST_SetSRID(func.ST_MakePoint(*TARGET_VERTEX_COORDINATES), 4326),
            content=sketch_svg,
        )
    )
    await session.flush()


async def seed_demo_work_order_preview() -> None:
    sketch_svg = DEMO_SKETCH_PATH.read_bytes()
    verify_sketch_target_coordinate_label(sketch_svg, TARGET_VERTEX_COORDINATES)
    async with SessionFactory.begin() as session:
        await ensure_demo_sketch_and_network_edit_settings(session, sketch_svg)


if __name__ == "__main__":
    asyncio.run(seed_demo_work_order_preview())
