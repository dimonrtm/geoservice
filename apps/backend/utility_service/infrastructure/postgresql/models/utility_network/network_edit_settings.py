from decimal import Decimal
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column

from ..base import Base


class NetworkEditSettings(Base):
    __tablename__ = "network_edit_settings"
    __table_args__ = (
        CheckConstraint(
            "snap_radius_m > 0 AND position_tolerance_m > 0", name="ck_edit_settings_positive"
        ),
        {"schema": "utility_network"},
    )

    network_state_id: Mapped[UUID] = mapped_column(
        ForeignKey("utility_network.network_states.id"), primary_key=True
    )
    snap_radius_m: Mapped[Decimal] = mapped_column(Numeric(10, 4))
    position_tolerance_m: Mapped[Decimal] = mapped_column(Numeric(10, 4))
