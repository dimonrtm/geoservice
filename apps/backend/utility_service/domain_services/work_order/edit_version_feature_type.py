from enum import Enum


class EditVersionFeatureType(str, Enum):
    JUNCTION = "junction"
    LINE = "line"
    DEVICE = "device"
