class NotFoundError(Exception):
    """Raised when a requested resource cannot be found."""


class AIUnavailableError(Exception):
    """Raised when the AI provider is unavailable, rate-limited, or rejects the API key."""


class AIResponseError(Exception):
    """Raised when the AI provider responds, but its response is unusable."""
