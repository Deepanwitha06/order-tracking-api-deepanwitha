""" Module: errors
    Description: Custom domain exceptions for order management.
"""


class OrderNotFound(Exception):
    """Raised when the requested order does not exist."""

    pass


class InvalidOrderState(Exception):
    """ Raised when an operation is not allowed because of the current order state."""

    pass
