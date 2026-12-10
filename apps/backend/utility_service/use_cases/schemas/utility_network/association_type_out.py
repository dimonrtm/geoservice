from enum import Enum


class AssociationTypeOut(str, Enum):
    CONNECTIVITY = "connectivity"
    CONTAINMENT = "containment"
    ATTACHMENT = "attachment"
