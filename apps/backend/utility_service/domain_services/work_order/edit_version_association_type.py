from enum import Enum


class EditVersionAssociationType(str, Enum):
    CONNECTIVITY = "connectivity"
    CONTAINMENT = "containment"
    ATTACHMENT = "attachment"
