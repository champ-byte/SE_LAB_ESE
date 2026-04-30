"""
Entity: User
Responsibility: Stores sender/receiver information.
"""


class User:
    """
    Represents a user (sender or receiver) in the shipment system.

    Attributes:
        name (str): Full name of the user.
    """

    def __init__(self, name: str):
        self.name = name

    def __repr__(self):
        return f"User(name={self.name!r})"
