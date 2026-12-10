from enum import Enum


class AssociationType(str, Enum):
    CONNECTIVITY = "connectivity"
    CONTAINMENT = "containment"
    ATTACHMENT = "attachment"
