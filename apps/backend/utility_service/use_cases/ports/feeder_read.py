from typing import Any, Protocol
from uuid import UUID


class CurrentFeederNetwork(Protocol):
    id: UUID
    code: str
    name: str
    is_active: bool
    features_data: list[dict[str, Any]]
    associations_data: list[dict[str, Any]]
    network_revision: int | None


class FeederNetworkReader(Protocol):
    async def get_feeder_aggregate(self, feeder_id: UUID) -> CurrentFeederNetwork | None: ...
