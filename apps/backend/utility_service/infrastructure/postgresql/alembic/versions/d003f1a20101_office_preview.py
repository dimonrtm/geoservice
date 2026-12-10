"""Add immutable order sketches and network editing tolerances."""

from alembic import op
import sqlalchemy as sa
from geoalchemy2 import Geometry

revision = "d003f1a20101"
down_revision = "e9f1a2b3c4d5"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "network_edit_settings",
        sa.Column(
            "network_state_id",
            sa.Uuid,
            sa.ForeignKey("utility_network.network_states.id"),
            primary_key=True,
        ),
        sa.Column("snap_radius_m", sa.Numeric(10, 4), nullable=False),
        sa.Column("position_tolerance_m", sa.Numeric(10, 4), nullable=False),
        sa.CheckConstraint(
            "snap_radius_m > 0 AND position_tolerance_m > 0", name="ck_edit_settings_positive"
        ),
        schema="utility_network",
    )
    op.create_table(
        "work_order_sketches",
        sa.Column("id", sa.Uuid, primary_key=True),
        sa.Column("revision", sa.Integer, primary_key=True, autoincrement=False),
        sa.Column(
            "work_order_id", sa.Uuid, sa.ForeignKey("work_order.work_orders.id"), nullable=False
        ),
        sa.Column("default_state_id", sa.Uuid, nullable=False),
        sa.Column("feature_id", sa.Uuid, nullable=False),
        sa.Column("vertex_index", sa.Integer, nullable=False),
        sa.Column("target", Geometry("POINT", srid=4326, spatial_index=False), nullable=False),
        sa.Column("content", sa.LargeBinary, nullable=False),
        sa.UniqueConstraint(
            "work_order_id", "feature_id", "revision", name="uq_order_sketch_revision"
        ),
        sa.CheckConstraint(
            "vertex_index > 0 AND revision > 0", name="ck_order_sketch_index_revision"
        ),
        schema="work_order",
    )


def downgrade():
    op.drop_table("work_order_sketches", schema="work_order")
    op.drop_table("network_edit_settings", schema="utility_network")
