from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from utility_service.use_cases.schemas.utility_network.association_type_out import (
    AssociationTypeOut,
)


class UtilityAssociationOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: UUID
    from_feature_id: UUID = Field(serialization_alias="fromFeatureId")
    to_feature_id: UUID = Field(serialization_alias="toFeatureId")
    association_type: AssociationTypeOut = Field(serialization_alias="associationType")
    version: int
