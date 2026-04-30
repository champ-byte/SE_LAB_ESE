"""
test_blackbox.py
================
Automated black-box test runner for blackbox.csv.

Each test case is mapped to a direct BookingController call based on
the described input (ECP / BVA scenarios).
Results are printed as a table and saved to blackbox_results.csv.

Run:
    python3 test_blackbox.py
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from datetime import date, timedelta
from controller.booking_controller import BookingController
from test_runner_utils import match_result, read_csv, write_results_csv, print_results_table

# ──────────────────────────────────────────────────────────
# Paths
# ──────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(__file__)
INPUT_CSV = os.path.join(BASE_DIR, "blackbox.csv")
OUTPUT_CSV = os.path.join(BASE_DIR, "blackbox_results.csv")

TODAY = date.today()

# ──────────────────────────────────────────────────────────
# Hardcoded test scenarios (keyed by TestCaseID)
# Inputs derived from ECP / BVA descriptions in blackbox.csv
# ──────────────────────────────────────────────────────────

def run_scenario(tc_id: str, controller: BookingController):
    """
    Execute the controller call for the given test case ID.
    Returns (shipment_or_None, error_or_None).
    """
    c = controller

    scenarios = {
        # TC01: Valid sender/receiver, weight=5kg, service=standard
        "TC01": lambda: c.create_shipment(
            "John", "Alice", 5.0, "10x10x10", "standard"
        ),
        # TC02: Minimum valid weight = 1 kg
        "TC02": lambda: c.create_shipment(
            "John", "Alice", 1.0, "10x10x10", "standard"
        ),
        # TC03: Maximum valid weight = 50 kg
        "TC03": lambda: c.create_shipment(
            "John", "Alice", 50.0, "10x10x10", "standard"
        ),
        # TC04: Below minimum weight = 0 kg
        "TC04": lambda: c.create_shipment(
            "John", "Alice", 0.0, "10x10x10", "standard"
        ),
        # TC05: Above maximum weight = 51 kg
        "TC05": lambda: c.create_shipment(
            "John", "Alice", 51.0, "10x10x10", "standard"
        ),
        # TC06: Sender fields empty
        "TC06": lambda: c.create_shipment(
            "", "Alice", 5.0, "10x10x10", "standard"
        ),
        # TC07: Receiver fields empty
        "TC07": lambda: c.create_shipment(
            "John", "", 5.0, "10x10x10", "standard"
        ),
        # TC08: Service = null/invalid (empty service type)
        "TC08": lambda: c.create_shipment(
            "John", "Alice", 5.0, "10x10x10", ""
        ),
        # TC09: Valid express service
        "TC09": lambda: c.create_shipment(
            "John", "Alice", 5.0, "10x10x10", "express"
        ),
        # TC10: Delivery date BEFORE booking date (invalid)
        "TC10": lambda: c.create_shipment(
            "John", "Alice", 5.0, "10x10x10", "standard",
            delivery_date=TODAY - timedelta(days=1),
            booking_date=TODAY,
        ),
        # TC11: Delivery date AFTER booking date (valid)
        "TC11": lambda: c.create_shipment(
            "John", "Alice", 5.0, "10x10x10", "standard",
            delivery_date=TODAY + timedelta(days=3),
            booking_date=TODAY,
        ),
        # TC12: Delivery date = booking date (boundary — should be accepted)
        "TC12": lambda: c.create_shipment(
            "John", "Alice", 5.0, "10x10x10", "standard",
            delivery_date=TODAY,
            booking_date=TODAY,
        ),
        # TC13: Package count at max limit (10)
        "TC13": lambda: c.create_shipment(
            "John", "Alice", 5.0, "10x10x10", "standard",
            package_count=10,
        ),
        # TC14: Package count exceeds max limit (11)
        "TC14": lambda: c.create_shipment(
            "John", "Alice", 5.0, "10x10x10", "standard",
            package_count=11,
        ),
        # TC15: All fields empty
        "TC15": lambda: c.create_shipment(
            "", "", 0.0, "", ""
        ),
    }

    fn = scenarios.get(tc_id)
    if fn is None:
        return None, f"No scenario defined for {tc_id}"
    return fn()


# ──────────────────────────────────────────────────────────
# Main runner
# ──────────────────────────────────────────────────────────

def main():
    fieldnames, rows = read_csv(INPUT_CSV)
    controller = BookingController()

    result_fieldnames = list(fieldnames) + ["ActualOutput", "Result"]
    result_rows = []

    for row in rows:
        tc_id = row.get("TestCaseID", "").strip()
        expected = row.get("ExpectedOutput", "").strip()

        shipment, error = run_scenario(tc_id, controller)
        actual_str, verdict = match_result(error, shipment, expected)

        result_row = dict(row)
        result_row["ActualOutput"] = actual_str
        result_row["Result"] = verdict
        result_rows.append(result_row)

    # Print table
    print_results_table(result_fieldnames, result_rows, "BLACK-BOX TEST RESULTS")

    # Write CSV
    write_results_csv(OUTPUT_CSV, result_fieldnames, result_rows)
    print(f"  Results saved → {OUTPUT_CSV}\n")


if __name__ == "__main__":
    main()
