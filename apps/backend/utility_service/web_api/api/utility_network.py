from uuid import UUID

from fastapi import APIRouter, Depends

from utility_service.use_cases.deps import (
    get_official_network_read_service,
    get_utility_network_service,
)
from utility_service.use_cases.dtos import AuthUserDTO
from utility_service.use_cases.schemas.utility_network import OfficialFeederView, UtilityFeederOut
from utility_service.use_cases.services.official_network_read_service import (
    OfficialNetworkReadService,
)
from utility_service.use_cases.services.utility_network_service import UtilityNetworkService
from utility_service.web_api.api.auth import require_editor, get_current_user


official_network_router = APIRouter(prefix="/api/v1/official-network", tags=["official-network"])


@official_network_router.get("/feeders/{feederId}", response_model=OfficialFeederView)
async def read_official_feeder(
    feederId: UUID,
    current_user: AuthUserDTO = Depends(get_current_user),
    official_network_read_service: OfficialNetworkReadService = Depends(
        get_official_network_read_service
    ),
) -> OfficialFeederView:
    return await official_network_read_service.read_official_feeder(current_user, feederId)


utility_network_router = APIRouter(
    prefix="/api/v1/utility-network",
    tags=["utility-network"],
)


@utility_network_router.get(
    "/feeders/{feederId}",
    response_model=UtilityFeederOut,
)
async def get_feeder(
    feederId: UUID,
    _: AuthUserDTO = Depends(require_editor),
    service: UtilityNetworkService = Depends(get_utility_network_service),
) -> UtilityFeederOut:
    feeder_id = feederId
    return await service.get_feeder(feeder_id)
