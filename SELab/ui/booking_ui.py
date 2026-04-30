"""
Boundary: BookingUI
Responsibility: CLI interaction only — collect input, display output.
No business logic lives here; all calls go through BookingController.
"""

from datetime import date, datetime
from typing import Optional

from controller.booking_controller import BookingController

# ──────────────────────────────────────────────
# UI helpers
# ──────────────────────────────────────────────
DATE_FORMAT = "%Y-%m-%d"
DIVIDER = "=" * 40


class BookingUI:
    """
    CLI boundary for the Book-Shipment use case.

    Follows the ECB flow:
        UI.start() → BookingController.create_shipment() → display result
    """

    def __init__(self):
        self._controller = BookingController()

    # ------------------------------------------------------------------
    # Public entry point
    # ------------------------------------------------------------------

    def start(self) -> None:
        """Launch the CLI booking session."""
        print(DIVIDER)
        print("       BOOK SHIPMENT")
        print(DIVIDER)

        # ── Collect inputs ──────────────────────────────────────────
        sender_name = self._prompt("Sender Name")
        receiver_name = self._prompt("Receiver Name")
        weight = self._prompt_float("Weight (kg)")
        dimensions = self._prompt("Dimensions (e.g. 10x10x10)")
        service_type = self._prompt("Service Type (standard/express)")
        delivery_date = self._prompt_date("Delivery Date (YYYY-MM-DD) [optional]")
        package_count = self._prompt_int("Package Count [optional]")

        print(DIVIDER)

        # ── Delegate to controller ──────────────────────────────────
        shipment, error = self._controller.create_shipment(
            sender_name=sender_name,
            receiver_name=receiver_name,
            weight=weight,
            dimensions=dimensions,
            service_type=service_type,
            delivery_date=delivery_date,
            booking_date=date.today(),
            package_count=package_count,
        )

        # ── Display result ──────────────────────────────────────────
        if error:
            self._display_error(error)
        else:
            self._display_success(shipment)

        print(DIVIDER)

    # ------------------------------------------------------------------
    # Display helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _display_error(error: str) -> None:
        print(f"Error: {error}")

    @staticmethod
    def _display_success(shipment) -> None:
        print(shipment.summary())

    # ------------------------------------------------------------------
    # Input helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _prompt(label: str) -> str:
        """Read a stripped string (may be empty)."""
        return input(f"{label}: ").strip()

    @staticmethod
    def _prompt_float(label: str) -> float:
        """Read a float; returns 0.0 on invalid/empty input."""
        raw = input(f"{label}: ").strip()
        try:
            return float(raw)
        except (ValueError, TypeError):
            return 0.0

    @staticmethod
    def _prompt_int(label: str) -> Optional[int]:
        """Read an optional int; returns None if blank."""
        raw = input(f"{label}: ").strip()
        if not raw:
            return None
        try:
            return int(raw)
        except (ValueError, TypeError):
            return None

    @staticmethod
    def _prompt_date(label: str) -> Optional[date]:
        """Read an optional date in YYYY-MM-DD format; returns None if blank."""
        raw = input(f"{label}: ").strip()
        if not raw:
            return None
        try:
            return datetime.strptime(raw, DATE_FORMAT).date()
        except ValueError:
            print(f"  [!] Invalid date format — ignoring delivery date.")
            return None
