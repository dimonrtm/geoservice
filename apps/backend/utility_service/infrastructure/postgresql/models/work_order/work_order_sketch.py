from uuid import UUID

from geoalchemy2 import Geometry
from sqlalchemy import CheckConstraint, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from ..base import Base


class WorkOrderSketch(Base):
    __tablename__ = "work_order_sketches"
    __table_args__ = (
        UniqueConstraint(
            "work_order_id", "feature_id", "revision", name="uq_order_sketch_revision"
        ),
        CheckConstraint("vertex_index > 0 AND revision > 0", name="ck_order_sketch_index_revision"),
        {"schema": "work_order"},
    )

    id: Mapped[UUID] = mapped_column(primary_key=True)
    revision: Mapped[int] = mapped_column(primary_key=True)
    work_order_id: Mapped[UUID] = mapped_column(ForeignKey("work_order.work_orders.id"))
    default_state_id: Mapped[UUID] = mapped_column()
    feature_id: Mapped[UUID] = mapped_column()
    vertex_index: Mapped[int]
    target: Mapped[object] = mapped_column(Geometry("POINT", srid=4326, spatial_index=False))
    content: Mapped[bytes]
