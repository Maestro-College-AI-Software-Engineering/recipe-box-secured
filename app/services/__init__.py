class ServiceError(Exception):
    """A business rule said no. The app turns it into {"error": message}, status."""

    def __init__(self, message, status):
        super().__init__(message)
        self.message = message
        self.status = status
