"""Exceptions for the Pironman REST API."""


class PironmanError(Exception):
    """Base exception for Pironman errors."""


class PironmanConnectionError(PironmanError):
    """Unable to communicate with the Pironman API."""


class PironmanTimeoutError(PironmanConnectionError):
    """The API request timed out."""


class PironmanAPIError(PironmanError):
    """The API rejected a request."""


class PironmanResponseError(PironmanError):
    """The API returned an invalid response."""
