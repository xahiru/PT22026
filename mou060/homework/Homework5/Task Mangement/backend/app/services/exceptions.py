"""Domain errors translated into HTTP responses by the API layer."""


class AuthError(Exception):
    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class NotFoundError(Exception):
    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class BusinessError(Exception):
    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)
