from typing import Any, Mapping
from uuid import UUID

from pydantic import ValidationError

from utility_service.use_cases.domain.exceptions.work_order_api_error import WorkOrderApiError
from utility_service.use_cases.dtos import AuthUserDTO
from utility_service.use_cases.mappers.network_association_mapper import to_utility_associations_out
from utility_service.use_cases.ports.work_order_preview import (
    WorkOrderPreviewReader,
    WorkOrderSnapshotReader,
)
from utility_service.use_cases.schemas.work_order import OrderPreview


class WorkOrderPreviewService:
    def __init__(
        self, preview_reader: WorkOrderPreviewReader, snapshot_reader: WorkOrderSnapshotReader
    ):
        self.preview_reader = preview_reader
        self.snapshot_reader = snapshot_reader

    @staticmethod
    def require_active_editor(current_user: AuthUserDTO) -> None:
        if not current_user.is_active or current_user.role != "editor":
            raise WorkOrderApiError(403, "ROLE_NOT_ALLOWED", "Просмотр наряда недоступен.")

    async def preview_assigned_work_order(
        self, current_user: AuthUserDTO, work_order_id: UUID
    ) -> OrderPreview:
        self.require_active_editor(current_user)
        assigned_work_order = await self.preview_reader.find_assigned_work_order_with_sketch(
            current_user.id, work_order_id
        )
        if assigned_work_order is None:
            raise WorkOrderApiError(404, "WORK_ORDER_NOT_FOUND", "Наряд не найден.")
        return await self._build_validated_work_order_preview(work_order_id, assigned_work_order)

    async def _build_validated_work_order_preview(
        self, work_order_id: UUID, assigned_work_order: Mapping[str, Any]
    ) -> OrderPreview:
        try:
            work_order_fields = dict(assigned_work_order)
            work_order_fields.pop("sketch_content")
            sketch_default_state_id = work_order_fields.pop("sketch_default_state_id")
            work_area_snapshot = await self.snapshot_reader.read_work_area_from_pinned_snapshot(
                work_order_id, work_order_fields["aoi"]
            )
            if work_area_snapshot is None or (
                work_order_fields["sketch"]
                and sketch_default_state_id != work_area_snapshot["default_state_id"]
            ):
                raise ValueError("Исходный снимок не соответствует основанию.")
            work_order_preview = OrderPreview.model_validate(
                {
                    **work_order_fields,
                    **work_area_snapshot,
                    "associations": to_utility_associations_out(
                        work_area_snapshot.get("associations")
                    ),
                }
            )
            sketch = work_order_preview.sketch
            if sketch is not None:
                referenced_feature = next(
                    (
                        feature
                        for feature in work_order_preview.features.features
                        if feature.id == sketch.feature_id
                    ),
                    None,
                )
                if (
                    referenced_feature is None
                    or referenced_feature.properties.get("featureType") != "line"
                    or referenced_feature.geometry.type != "LineString"
                    or sketch.vertex_index >= len(referenced_feature.geometry.coordinates) - 1
                ):
                    raise ValueError("Линия эскиза отсутствует в исходном участке.")
            return work_order_preview
        except (ValueError, ValidationError) as validation_error:
            raise WorkOrderApiError(
                422, "WORKSPACE_CONTEXT_INVALID", "Исходные данные наряда не согласованы."
            ) from validation_error

    async def open_work_order_sketch_revision(
        self, current_user: AuthUserDTO, work_order_id: UUID, sketch_id: UUID, sketch_revision: int
    ) -> bytes:
        self.require_active_editor(current_user)
        assigned_work_order = await self.preview_reader.find_assigned_work_order_with_sketch(
            current_user.id, work_order_id, sketch_id, sketch_revision
        )
        if assigned_work_order is None or assigned_work_order["sketch_content"] is None:
            raise WorkOrderApiError(404, "SKETCH_NOT_FOUND", "Эскиз не найден.")
        await self._build_validated_work_order_preview(work_order_id, assigned_work_order)
        return assigned_work_order["sketch_content"]
