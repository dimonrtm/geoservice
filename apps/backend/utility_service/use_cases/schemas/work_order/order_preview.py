from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

from utility_service.use_cases.schemas.geojson.geojson import (
    GeoJSONPolygon,
    GeoJSONMultiPolygon,
    Position2D,
)
from utility_service.use_cases.schemas.utility_network import (
    UtilityAssociationOut,
    UtilityFeatureCollectionOut,
)


class WorkOrderPreviewModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, extra="forbid")


class SketchReference(WorkOrderPreviewModel):
    id: UUID
    revision: int = Field(ge=1)
    feature_id: UUID
    vertex_index: int = Field(ge=1)
    target: Position2D
    srid: Literal[4326]


class OrderPreview(WorkOrderPreviewModel):
    work_order_id: UUID
    status: Literal["assigned", "in_progress"]
    default_state_id: UUID
    base_network_revision: int = Field(ge=1)
    aoi: GeoJSONPolygon | GeoJSONMultiPolygon
    features: UtilityFeatureCollectionOut
    associations: list[UtilityAssociationOut]
    sketch: SketchReference | None
