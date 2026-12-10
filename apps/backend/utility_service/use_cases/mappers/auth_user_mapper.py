from __future__ import annotations

from typing import TYPE_CHECKING, cast

from utility_service.use_cases.dtos import AuthRole, AuthUserDTO

if TYPE_CHECKING:
    from utility_service.infrastructure.postgresql.models.user import User


def to_auth_user_dto(user: User) -> AuthUserDTO:
    return AuthUserDTO(
        id=user.id,
        email=user.email,
        role=cast(AuthRole, user.role.value),
        is_active=user.is_active,
    )
