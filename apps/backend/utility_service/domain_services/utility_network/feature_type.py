from enum import Enum


class FeatureType(str, Enum):
    JUNCTION = "junction"
    LINE = "line"
    DEVICE = "device"
