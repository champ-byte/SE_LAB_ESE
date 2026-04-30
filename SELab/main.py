"""
main.py – Entry point for the Book Shipment CLI application.

Run:
    python main.py
"""

import sys
import os

# Ensure the project root is on the path regardless of working directory
sys.path.insert(0, os.path.dirname(__file__))

from ui.booking_ui import BookingUI


def main():
    ui = BookingUI()
    ui.start()


if __name__ == "__main__":
    main()
