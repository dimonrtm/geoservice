"""Read the acceptance dataset without starting the assigned work order."""

import asyncio

from sqlalchemy import func, select

from seeds.runners.seed_office_preview import (
    DEMO_SKETCH_PATH,
    verify_sketch_target_coordinate_label,
)
from seeds.specs.seed_utility_dataset_specs import UTILITY_FEEDER_ID
from seeds.specs.seed_work_order_specs import SEED_WORK_ORDER_SPEC
from utility_service.infrastructure.postgresql.models.work_order import EditVersion, WorkOrder
from utility_service.infrastructure.postgresql.session import ConsistentReadSessionFactory
from utility_service.use_cases.deps import (
    get_official_network_read_service,
    get_work_order_preview_service,
)
from utility_service.use_cases.dtos import AuthUserDTO


BASELINE_L003_COORDINATES = [(65.52, 44.82), (65.525, 44.8205), (65.53, 44.82)]


def verify_l003_geometry_and_connections(features, associations):
    features_by_id = {feature.id: feature for feature in features}
    demo_line = next(feature for feature in features if feature.properties["assetCode"] == "L-003")
    connected_asset_codes = {
        features_by_id[endpoint_feature_id].properties["assetCode"]
        for association in associations
        if association.association_type == "connectivity"
        and demo_line.id in (association.from_feature_id, association.to_feature_id)
        for endpoint_feature_id in (association.from_feature_id, association.to_feature_id)
        if endpoint_feature_id != demo_line.id
    }
    line_coordinates = list(map(tuple, demo_line.geometry.coordinates))
    if line_coordinates != BASELINE_L003_COORDINATES or connected_asset_codes != {"D-002", "D-003"}:
        raise ValueError("Геометрия или подключения L-003 отличаются от исходного набора.")


async def verify_demo_work_order_preview():
    async with ConsistentReadSessionFactory.begin() as session:
        work_order = await session.get(WorkOrder, SEED_WORK_ORDER_SPEC.id)
        if work_order is None or work_order.status.value != "assigned":
            raise ValueError("Для свежего показа требуется назначенный WO-001.")
        edit_version_count = await session.scalar(
            select(func.count())
            .select_from(EditVersion)
            .where(EditVersion.work_order_id == work_order.id)
        )
        if edit_version_count:
            raise ValueError("У WO-001 уже есть рабочая версия.")
        assigned_editor = AuthUserDTO(
            work_order.assignee_user_id, SEED_WORK_ORDER_SPEC.assignee_email, "editor", True
        )
        official_feeder = await get_official_network_read_service(session).read_official_feeder(
            assigned_editor, UTILITY_FEEDER_ID
        )
        verify_l003_geometry_and_connections(
            official_feeder.network.features, official_feeder.associations
        )
        work_order_preview_service = get_work_order_preview_service(session)
        work_order_preview = await work_order_preview_service.preview_assigned_work_order(
            assigned_editor, work_order.id
        )
        verify_l003_geometry_and_connections(
            work_order_preview.features.features, work_order_preview.associations
        )
        work_order_sketch = work_order_preview.sketch
        if (
            work_order_sketch is None
            or work_order_sketch.target != (65.525, 44.8215)
            or work_order_sketch.revision != 1
        ):
            raise ValueError("Отсутствует исходная редакция эскиза WO-001.")
        sketch_svg = await work_order_preview_service.open_work_order_sketch_revision(
            assigned_editor, work_order.id, work_order_sketch.id, work_order_sketch.revision
        )
        verify_sketch_target_coordinate_label(sketch_svg, work_order_sketch.target)
        if sketch_svg != DEMO_SKETCH_PATH.read_bytes():
            raise ValueError("Изображение эскиза отличается от учебного основания.")
        print("WO-001: назначен. Рабочих версий: 0. Исходная L-003, обе связи и эскиз проверены.")


if __name__ == "__main__":
    asyncio.run(verify_demo_work_order_preview())
