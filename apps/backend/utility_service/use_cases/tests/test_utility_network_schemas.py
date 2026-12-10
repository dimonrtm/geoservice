from uuid import UUID

import pytest

from utility_service.domain_services.utility_network.association_type import AssociationType
from utility_service.use_cases.mappers.network_association_mapper import to_utility_associations_out
from utility_service.use_cases.schemas.utility_network import (
    AssociationTypeOut,
    UtilityFeatureCollectionOut,
    UtilityFeederOut,
)


def test_public_association_type_codes_match_domain_values() -> None:
    assert {code.value for code in AssociationTypeOut} == {code.value for code in AssociationType}


@pytest.mark.parametrize("association_type", list(AssociationType))
def test_utility_schema_package_exports_and_serializes_wire_aliases(
    association_type: AssociationType,
) -> None:
    feeder_id = UUID("6c13a4d8-8d67-4fb3-a1f9-4ea5ab7f0101")
    from_id = UUID("6c13a4d8-8d67-4fb3-a1f9-4ea5ab7f0221")
    to_id = UUID("6c13a4d8-8d67-4fb3-a1f9-4ea5ab7f0211")
    associations = to_utility_associations_out(
        [
            {
                "id": UUID("6c13a4d8-8d67-4fb3-a1f9-4ea5ab7f0301"),
                "from_feature_id": from_id,
                "to_feature_id": to_id,
                "association_type": association_type,
                "version": 1,
            }
        ]
    )
    response = UtilityFeederOut(
        id=feeder_id,
        code="synthetic_utility_feeder_01",
        name="Демонстрационный фидер 10 кВ",
        is_active=True,
        network=UtilityFeatureCollectionOut(features=[]),
        associations=associations,
    )

    payload = response.model_dump(mode="json", by_alias=True)

    assert payload["isActive"] is True
    assert payload["associations"][0]["fromFeatureId"] == str(from_id)
    assert payload["associations"][0]["toFeatureId"] == str(to_id)
    assert associations[0].association_type is AssociationTypeOut(association_type.value)
    assert payload["associations"][0]["associationType"] == association_type.value
