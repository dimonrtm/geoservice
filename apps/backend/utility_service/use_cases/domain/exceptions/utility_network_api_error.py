class UtilityNetworkApiError(Exception):
    def __init__(self, status_code: int, code: str, message: str):
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.message = message


def invalid_feeder_network_error() -> UtilityNetworkApiError:
    return UtilityNetworkApiError(
        500,
        "UTILITY_DATASET_INVALID",
        "Utility dataset поврежден и не может быть прочитан.",
    )
