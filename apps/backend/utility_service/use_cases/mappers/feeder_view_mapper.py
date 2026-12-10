from typing import Any
from uuid import UUID

from pydantic import ValidationError

from utility_service.use_cases.domain.exceptions.utility_network_api_error import (
    UtilityNetworkApiError,
    invalid_feeder_network_error,
)
from utility_service.use_cases.mappers.network_association_mapper import to_utility_associations_out
from utility_service.use_cases.ports.feeder_read import CurrentFeederNetwork
from utility_service.use_cases.schemas.utility_network import (
    UtilityFeatureCollectionOut,
    UtilityFeederOut,
    UtilityGeoJSONFeatureOut,
)


def build_feeder_view(feeder_network: CurrentFeederNetwork | None) -> UtilityFeederOut:
    if feeder_network is None:
        raise UtilityNetworkApiError(
            404,
            "FEEDER_NOT_FOUND",
            "Фидер не найден.",
        )

    try:
        feeder_feature_ids = {UUID(str(feature["id"])) for feature in feeder_network.features_data}
        if any(
            UUID(str(association["from_feature_id"])) not in feeder_feature_ids
            or UUID(str(association["to_feature_id"])) not in feeder_feature_ids
            for association in feeder_network.associations_data
        ):
            raise invalid_feeder_network_error()

        geojson_features = [
            UtilityGeoJSONFeatureOut(
                id=feature["id"],
                geometry=feature["geometry_data"],
                properties=_build_geojson_feature_properties(feature),
            )
            for feature in feeder_network.features_data
        ]
        return UtilityFeederOut(
            id=feeder_network.id,
            code=feeder_network.code,
            name=feeder_network.name,
            is_active=feeder_network.is_active,
            network=UtilityFeatureCollectionOut(features=geojson_features),
            associations=to_utility_associations_out(feeder_network.associations_data),
        )
    except UtilityNetworkApiError:
        raise
    except (KeyError, TypeError, ValueError, ValidationError) as feeder_data_error:
        raise invalid_feeder_network_error() from feeder_data_error


def _build_geojson_feature_properties(feature: dict[str, Any]) -> dict[str, Any]:
    stored_properties = dict(feature["properties"])
    return {
        **stored_properties,
        "assetCode": feature["asset_code"],
        "featureType": feature["feature_type"],
        "name": feature["name"],
        "description": feature["description"],
        "version": feature["version"],
    }
