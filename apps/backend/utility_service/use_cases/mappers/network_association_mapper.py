from utility_service.domain_services.utility_network.association_type import AssociationType
from utility_service.use_cases.schemas.utility_network import (
    AssociationTypeOut,
    UtilityAssociationOut,
)


def to_utility_associations_out(associations: object) -> list[UtilityAssociationOut]:
    if not isinstance(associations, list):
        raise ValueError("Ожидался список связей сети.")

    associations_out = []
    for association in associations:
        if not isinstance(association, dict):
            raise ValueError("Ожидалась запись связи сети.")
        association_type = AssociationType(association.get("association_type"))
        associations_out.append(
            UtilityAssociationOut.model_validate(
                {**association, "association_type": AssociationTypeOut(association_type.value)}
            )
        )
    return associations_out
