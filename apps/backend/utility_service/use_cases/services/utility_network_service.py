from uuid import UUID

from utility_service.use_cases.mappers.feeder_view_mapper import build_feeder_view
from utility_service.use_cases.ports.feeder_read import FeederNetworkReader
from utility_service.use_cases.schemas.utility_network import UtilityFeederOut


class UtilityNetworkService:
    def __init__(self, session: object, repository: FeederNetworkReader):
        self.session = session
        self.repository = repository

    async def get_feeder(self, feeder_id: UUID) -> UtilityFeederOut:
        return build_feeder_view(await self.repository.get_feeder_aggregate(feeder_id))
