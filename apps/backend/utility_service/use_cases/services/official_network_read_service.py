from uuid import UUID

from utility_service.use_cases.domain.exceptions.utility_network_api_error import (
    UtilityNetworkApiError,
    invalid_feeder_network_error,
)
from utility_service.use_cases.dtos import AuthUserDTO
from utility_service.use_cases.mappers.feeder_view_mapper import build_feeder_view
from utility_service.use_cases.ports.feeder_read import FeederNetworkReader
from utility_service.use_cases.schemas.utility_network import OfficialFeederView


class OfficialNetworkReadService:
    def __init__(self, feeder_network_reader: FeederNetworkReader):
        self.feeder_network_reader = feeder_network_reader

    async def read_official_feeder(
        self, current_user: AuthUserDTO, feeder_id: UUID
    ) -> OfficialFeederView:
        if not current_user.is_active or current_user.role not in ("editor", "reviewer"):
            raise UtilityNetworkApiError(403, "ROLE_NOT_ALLOWED", "Просмотр сети недоступен.")
        feeder_network = await self.feeder_network_reader.get_feeder_aggregate(feeder_id)
        feeder_view = build_feeder_view(feeder_network)
        if feeder_network is None or feeder_network.network_revision is None:
            raise invalid_feeder_network_error()
        return OfficialFeederView(
            **feeder_view.model_dump(), network_revision=feeder_network.network_revision
        )
