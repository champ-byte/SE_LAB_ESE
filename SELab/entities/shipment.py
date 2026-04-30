"""
Entity: Shipment
Responsibility: Stores all shipment data and auto-generates a tracking ID.
"""

import uuid
from datetime import date

from .user import User


class Shipment:
    """
    Represents a shipment booking.

    Attributes:
        sender       (User)  : Sender user object.
        receiver     (User)  : Receiver user object.
        weight       (float) : Package weight in kg.
        dimensions   (str)   : Package dimensions (e.g. "10x10x10").
        service_type (str)   : Service tier (e.g. "standard", "express").
        delivery_date(date|None): Optional requested delivery date.
        package_count(int|None): Number of packages in this booking.
        tracking_id  (str)   : Auto-generated UUID-based tracking ID.
        status       (str)   : Always "Created" on construction.
    """

    def __init__(
        self,
        sender: User,
        receiver: User,
        weight: float,
        dimensions: str,
        service_type: str,
        delivery_date: date = None,
        package_count: int = None,
    ):
        self.sender = sender
        self.receiver = receiver
        self.weight = weight
        self.dimensions = dimensions
        self.service_type = service_type
        self.delivery_date = delivery_date
        self.package_count = package_count
        self.tracking_id = self._generate_tracking_id()
        self.status = "Created"

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _generate_tracking_id() -> str:
        """Generate a unique tracking ID using UUID4."""
        return f"TRK-{uuid.uuid4().hex[:12].upper()}"

    # ------------------------------------------------------------------
    # Public helpers
    # ------------------------------------------------------------------

    def summary(self) -> str:
        """Return a human-readable shipment summary."""
        lines = [
            "Shipment Booked Successfully",
            f"  Tracking ID   : {self.tracking_id}",
            f"  Status        : {self.status}",
            f"  Sender        : {self.sender.name}",
            f"  Receiver      : {self.receiver.name}",
            f"  Weight        : {self.weight} kg",
            f"  Dimensions    : {self.dimensions}",
            f"  Service Type  : {self.service_type}",
        ]
        if self.delivery_date:
            lines.append(f"  Delivery Date : {self.delivery_date}")
        if self.package_count is not None:
            lines.append(f"  Package Count : {self.package_count}")
        return "\n".join(lines)

    def __repr__(self):
        return (
            f"Shipment(tracking_id={self.tracking_id!r}, "
            f"sender={self.sender.name!r}, receiver={self.receiver.name!r})"
        )
