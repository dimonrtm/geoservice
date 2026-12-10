from __future__ import annotations

from collections.abc import Awaitable, Callable
from uuid import UUID

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from utility_service.infrastructure.postgresql.repositories.edit_version_repository import (
    EditVersionRepository,
)
from utility_service.domain_services.edit_geometry.policy import GeometryPolicy
from utility_service.utils.settings import settings

from utility_service.infrastructure.postgresql.repositories.auth_session_repository import (
    AuthSessionRepository,
)
from utility_service.infrastructure.postgresql.repositories.browser_auth_session_repository import (
    BrowserAuthSessionRepository,
)
from utility_service.infrastructure.postgresql.repositories.layer_repository import LayerRepository
from utility_service.infrastructure.postgresql.repositories.default_state_repository import (
    DefaultStateRepository,
)
from utility_service.infrastructure.postgresql.repositories.user_repository import UserRepository
from utility_service.infrastructure.postgresql.repositories.utility_network_repository import (
    UtilityNetworkRepository,
)
from utility_service.infrastructure.postgresql.repositories.websocket_ticket_repository import (
    WebSocketTicketRepository,
)
from utility_service.infrastructure.postgresql.repositories.work_order_repository import (
    WorkOrderRepository,
)
from utility_service.infrastructure.postgresql.session import (
    SessionFactory,
    engine,
    get_consistent_read_session,
    get_session,
)
from utility_service.use_cases.services.auth_session_service import AuthSessionService
from utility_service.use_cases.services.auth_session_access_service import AuthSessionAccessService
from utility_service.use_cases.services.auth_service import AuthService
from utility_service.infrastructure.postgresql.open_edit_version import (
    PostgresOpenEditVersionTransactions,
)
from utility_service.use_cases.services.open_edit_version import OpenEditVersionService
from utility_service.use_cases.services.edit_version_service import EditVersionService
from utility_service.use_cases.services.layer_service import LayerService
from utility_service.use_cases.services.utility_network_service import UtilityNetworkService
from utility_service.use_cases.services.official_network_read_service import (
    OfficialNetworkReadService,
)
from utility_service.use_cases.services.work_order_preview_service import WorkOrderPreviewService
from utility_service.use_cases.services.websocket_ticket_service import WebSocketTicketService
from utility_service.use_cases.services.work_order_service import WorkOrderService
from utility_service.use_cases.services.edit_version_read_service import EditVersionReadService


def get_auth_service(session: AsyncSession = Depends(get_session)) -> AuthService:
    return AuthService(session, UserRepository(session))


def get_auth_session_access_service(
    session: AsyncSession = Depends(get_session),
) -> AuthSessionAccessService:
    return AuthSessionAccessService(
        session,
        BrowserAuthSessionRepository(session),
        AuthSessionRepository(session),
        UserRepository(session),
    )


def get_auth_session_service(
    session: AsyncSession = Depends(get_session),
) -> AuthSessionService:
    return AuthSessionService(
        session,
        AuthSessionRepository(session),
        UserRepository(session),
        BrowserAuthSessionRepository(session),
    )


def get_session_factory() -> async_sessionmaker[AsyncSession]:
    return SessionFactory


def get_layer_service(session: AsyncSession = Depends(get_session)) -> LayerService:
    return LayerService(session, LayerRepository(session))


def get_websocket_ticket_service(
    session: AsyncSession = Depends(get_session),
) -> WebSocketTicketService:
    return WebSocketTicketService(
        session,
        WebSocketTicketRepository(session),
        LayerRepository(session),
        UserRepository(session),
    )


def get_utility_network_service(
    session: AsyncSession = Depends(get_session),
) -> UtilityNetworkService:
    return UtilityNetworkService(
        session,
        UtilityNetworkRepository(session),
    )


def get_official_network_read_service(
    session: AsyncSession = Depends(get_session),
) -> OfficialNetworkReadService:
    return OfficialNetworkReadService(UtilityNetworkRepository(session))


def get_work_order_preview_service(
    session: AsyncSession = Depends(get_consistent_read_session),
) -> WorkOrderPreviewService:
    return WorkOrderPreviewService(WorkOrderRepository(session), DefaultStateRepository(session))


def get_work_order_service(
    session: AsyncSession = Depends(get_session),
) -> WorkOrderService:
    return WorkOrderService(
        session,
        WorkOrderRepository(session),
        UserRepository(session),
    )


def get_open_edit_version_service(
    session: AsyncSession = Depends(get_session),
) -> OpenEditVersionService:
    policy = GeometryPolicy(
        xy_resolution=settings.utility_geometry_xy_resolution,
        rounding_mode=settings.utility_geometry_rounding_mode.value,
    )
    return OpenEditVersionService(PostgresOpenEditVersionTransactions(session, policy))


def get_edit_version_service(
    session: AsyncSession = Depends(get_session),
) -> EditVersionService:
    return EditVersionService(
        session,
        UserRepository(session),
        DefaultStateRepository(session),
        edit_version_repository=EditVersionRepository(session),
    )


def get_edit_version_read_service(
    session: AsyncSession = Depends(get_session),
) -> EditVersionReadService:
    return EditVersionReadService(
        UserRepository(session),
        WorkOrderRepository(session),
        DefaultStateRepository(session),
    )


def get_realtime_session_checker(
    session_factory=SessionFactory,
) -> Callable[[UUID], Awaitable[bool]]:
    async def is_session_active(session_id: UUID) -> bool:
        async with session_factory() as session:
            return await get_auth_session_access_service(session).is_session_active(session_id)

    return is_session_active


async def close_runtime_resources() -> None:
    await engine.dispose()
