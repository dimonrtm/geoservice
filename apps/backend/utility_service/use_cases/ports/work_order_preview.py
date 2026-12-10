from typing import Any, Mapping, Protocol
from uuid import UUID


class WorkOrderPreviewReader(Protocol):
    async def find_assigned_work_order_with_sketch(
        self,
        assignee_user_id: UUID,
        work_order_id: UUID,
        sketch_id: UUID | None = None,
        sketch_revision: int | None = None,
    ) -> Mapping[str, Any] | None: ...


class WorkOrderSnapshotReader(Protocol):
    async def read_work_area_from_pinned_snapshot(
        self, work_order_id: UUID, work_area_geometry: dict
    ) -> Mapping[str, Any] | None: ...
