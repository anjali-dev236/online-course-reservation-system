"""Business-logic layer.  Routes call these services; services talk to the ORM."""


class ServiceError(Exception):
    """Base class for expected, user-facing business-rule violations."""


class ValidationError(ServiceError):
    def __init__(self, errors):
        self.errors = errors if isinstance(errors, list) else [errors]
        super().__init__("; ".join(self.errors))


class AuthenticationError(ServiceError):
    pass


class NotFoundError(ServiceError):
    pass


class DuplicateReservationError(ServiceError):
    pass


class CourseFullError(ServiceError):
    pass


class CourseNotReservableError(ServiceError):
    pass


class InvalidStateError(ServiceError):
    pass
