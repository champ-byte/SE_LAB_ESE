"""
Control: BookingController
Responsibility: Validates inputs, coordinates entity creation, returns result.
Follows ECB pattern — all business logic lives here, not in UI or entities.
"""

from datetime import date
from typing import Optional, Tuple

from entities.user import User
from entities.shipment import Shipment


# ──────────────────────────────────────────────
# Business constants (single source of truth)
# ──────────────────────────────────────────────
MIN_WEIGHT: float = 0.0          # exclusive lower bound  (weight must be > 0)
MAX_WEIGHT: float = 50.0         # inclusive upper bound   (blackbox TC03/TC05)
MAX_PACKAGE_COUNT: int = 10      # inclusive upper bound   (blackbox TC13/TC14)


class BookingController:
    """
    Coordinates the Book-Shipment use case.

    Public interface
    ----------------
    validate(...)        -> Optional[str]          – returns error string or None
    create_shipment(...) -> Tuple[Shipment|None, str|None]
    """

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------

    def validate(
        self,
        sender_name: str,
        receiver_name: str,
        weight: float,
        dimensions: str,
        service_type: str,
        delivery_date: Optional[date] = None,
        booking_date: Optional[date] = None,
        package_count: Optional[int] = None,
    ) -> Optional[str]:
        """
        Validate all shipment fields in order.

        Returns the first error string found, or None if everything is valid.

        Validation order (mirrors sequence diagram branches):
            1. All mandatory fields empty  → "Mandatory fields missing"
            2. Sender name empty           → "Sender required"
            3. Receiver name empty         → "Receiver required"
            4. Weight <= 0                 → "Invalid weight"
            5. Weight > MAX_WEIGHT         → "Exceeds weight limit"
            6. Dimensions empty            → "Invalid dimensions"
            7. Service type empty          → "Select service type"
            8. Delivery date before today  → "Invalid delivery date"
            9. Package count > max         → "Limit exceeded"
        """

        # 1. All mandatory fields empty
        if (
            not sender_name
            and not receiver_name
            and not dimensions
            and not service_type
        ):
            return "Mandatory fields missing"

        # 2. Sender
        if not sender_name:
            return "Sender required"

        # 3. Receiver
        if not receiver_name:
            return "Receiver required"

        # 4. Weight – below minimum
        if weight <= MIN_WEIGHT:
            return "Invalid weight"

        # 5. Weight – above maximum
        if weight > MAX_WEIGHT:
            return "Exceeds weight limit"

        # 6. Dimensions – must be non-empty AND all values > 0 if LxWxH format
        if not self._validate_dimensions(dimensions):
            return "Invalid dimensions"

        # 7. Service type
        if not service_type:
            return "Select service type"

        # 8. Delivery date (optional field)
        if delivery_date is not None:
            ref = booking_date if booking_date is not None else date.today()
            if delivery_date < ref:
                return "Invalid delivery date"

        # 9. Package count (optional field)
        if package_count is not None and package_count > MAX_PACKAGE_COUNT:
            return "Limit exceeded"

        return None  # all validations passed

    # ------------------------------------------------------------------
    # Dimension validation helper
    # ------------------------------------------------------------------

    @staticmethod
    def _validate_dimensions(dimensions: str) -> bool:
        """
        Return True if dimensions are valid.
        - Must not be empty.
        - If in LxWxH format (e.g. "10x10x10"), all values must be > 0.
        """
        if not dimensions:
            return False

        parts = dimensions.lower().split("x")
        if len(parts) == 3:
            try:
                values = [float(p) for p in parts]
                if any(v <= 0 for v in values):
                    return False
            except ValueError:
                pass  # not numeric LxWxH — treat as free-form label (valid)

        return True

    # ------------------------------------------------------------------
    # Shipment creation
    # ------------------------------------------------------------------

    def create_shipment(
        self,
        sender_name: str,
        receiver_name: str,
        weight: float,
        dimensions: str,
        service_type: str,
        delivery_date: Optional[date] = None,
        booking_date: Optional[date] = None,
        package_count: Optional[int] = None,
    ) -> Tuple[Optional[Shipment], Optional[str]]:
        """
        Validate inputs and, if valid, create and return a Shipment.

        Returns:
            (Shipment, None)  on success
            (None, error_str) on validation failure
        """
        error = self.validate(
            sender_name,
            receiver_name,
            weight,
            dimensions,
            service_type,
            delivery_date,
            booking_date,
            package_count,
        )
        if error:
            return None, error

        sender = User(sender_name)
        receiver = User(receiver_name)

        shipment = Shipment(
            sender=sender,
            receiver=receiver,
            weight=weight,
            dimensions=dimensions,
            service_type=service_type,
            delivery_date=delivery_date,
            package_count=package_count,
        )
        return shipment, None
