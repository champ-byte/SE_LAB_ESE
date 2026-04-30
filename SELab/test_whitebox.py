"""
test_whitebox.py
================
Automated white-box test runner for whitebox.csv.

Each test case is mapped to a direct BookingController call.
Results are printed as a table and saved to whitebox_results.csv.

Run:
    python3 test_whitebox.py
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from controller.booking_controller import BookingController
from test_runner_utils import match_result, read_csv, write_results_csv, print_results_table

# ──────────────────────────────────────────────────────────
# Paths
# ──────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(__file__)
INPUT_CSV = os.path.join(BASE_DIR, "whitebox.csv")
OUTPUT_CSV = os.path.join(BASE_DIR, "whitebox_results.csv")

# ──────────────────────────────────────────────────────────
# Hardcoded test scenarios (keyed by TestCaseID)
# Input data is derived from the "Input" column description.
# ──────────────────────────────────────────────────────────

def run_scenario(tc_id: str, controller: BookingController):
    """
    Execute the controller call for the given test case ID.
    Returns (shipment_or_None, error_or_None).
    """
    c = controller

    scenarios = {
        # TC01: All valid details
        "TC01": lambda: c.create_shipment(
            "John", "Alice", 5.0, "10x10x10", "standard"
        ),
        # TC02: Sender name empty
        "TC02": lambda: c.create_shipment(
            "", "Alice", 5.0, "10x10x10", "standard"
        ),
        # TC03: Receiver name empty
        "TC03": lambda: c.create_shipment(
            "John", "", 5.0, "10x10x10", "standard"
        ),
        # TC04: Negative weight
        "TC04": lambda: c.create_shipment(
            "John", "Alice", -5.0, "10x10x10", "standard"
        ),
        # TC05: Zero weight
        "TC05": lambda: c.create_shipment(
            "John", "Alice", 0.0, "10x10x10", "standard"
        ),
        # TC06: Service type empty
        "TC06": lambda: c.create_shipment(
            "John", "Alice", 5.0, "10x10x10", ""
        ),
        # TC07: Dimensions empty
        "TC07": lambda: c.create_shipment(
            "John", "Alice", 5.0, "", "standard"
        ),
        # TC08: Sender valid, receiver missing
        "TC08": lambda: c.create_shipment(
            "John", "", 5.0, "10x10x10", "standard"
        ),
        # TC09: All fields empty
        "TC09": lambda: c.create_shipment(
            "", "", 0.0, "", ""
        ),
        # TC10: Valid inputs – full path
        "TC10": lambda: c.create_shipment(
            "John", "Alice", 5.0, "10x10x10", "standard"
        ),
        # TC11: Valid inputs – tracking ID generation
        "TC11": lambda: c.create_shipment(
            "John", "Alice", 5.0, "10x10x10", "standard"
        ),
        # TC12: Repeated booking – handled specially below
        "TC12": None,
        # TC13: Boundary min weight (just above 0)
        "TC13": lambda: c.create_shipment(
            "John", "Alice", 1.0, "10x10x10", "standard"
        ),
        # TC14: Boundary max weight (50 kg)
        "TC14": lambda: c.create_shipment(
            "John", "Alice", 50.0, "10x10x10", "standard"
        ),
        # TC15: Multiple invalid fields
        "TC15": lambda: c.create_shipment(
            "", "", -1.0, "", ""
        ),
    }

    fn = scenarios.get(tc_id)

    # TC12 – special: run twice and verify unique IDs
    if tc_id == "TC12":
        s1, e1 = c.create_shipment("John", "Alice", 5.0, "10x10x10", "standard")
        s2, e2 = c.create_shipment("John", "Alice", 5.0, "10x10x10", "standard")
        if e1 or e2:
            return None, e1 or e2
        if s1.tracking_id == s2.tracking_id:
            return None, "IDs were not unique"
        # Return a fake "shipment" with summary info
        class _Two:
            tracking_id = f"{s1.tracking_id} & {s2.tracking_id}"
        return _Two(), None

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
    print_results_table(result_fieldnames, result_rows, "WHITE-BOX TEST RESULTS")

    # Write CSV
    write_results_csv(OUTPUT_CSV, result_fieldnames, result_rows)
    print(f"  Results saved → {OUTPUT_CSV}\n")


if __name__ == "__main__":
    main()
