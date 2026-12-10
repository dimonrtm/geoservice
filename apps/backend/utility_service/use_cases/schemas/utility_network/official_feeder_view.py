from pydantic import Field

from utility_service.use_cases.schemas.utility_network.feeder_out import UtilityFeederOut


class OfficialFeederView(UtilityFeederOut):
    network_revision: int = Field(ge=1, serialization_alias="networkRevision")
