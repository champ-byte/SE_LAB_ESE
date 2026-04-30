# 📦 Book Shipment – User Guide

## Project Structure

```
SELab/
├── main.py                    ← Run this to book a shipment
├── test_whitebox.py           ← Run this for white-box testing
├── test_blackbox.py           ← Run this for black-box testing
├── test_runner_utils.py       ← Shared test utilities (do not run directly)
├── entities/
│   ├── user.py                ← User entity
│   └── shipment.py            ← Shipment entity
├── controller/
│   └── booking_controller.py  ← All business logic & validation
├── ui/
│   └── booking_ui.py          ← CLI interface
├── whitebox.csv               ← White-box test cases (input)
├── blackbox.csv               ← Black-box test cases (input)
├── whitebox_results.csv       ← Generated after running test_whitebox.py
└── blackbox_results.csv       ← Generated after running test_blackbox.py
```

---

## 1. Running the Application

```bash
cd /path/to/SELab
python3 main.py
```

You will be prompted to fill in the following fields:

| Field | Required | Example |
|-------|----------|---------|
| Sender Name | ✅ Yes | `John` |
| Receiver Name | ✅ Yes | `Alice` |
| Weight (kg) | ✅ Yes | `5` |
| Dimensions (LxWxH) | ✅ Yes | `10x10x10` |
| Service Type | ✅ Yes | `standard` or `express` |
| Delivery Date | ❌ Optional | `2025-12-31` |
| Package Count | ❌ Optional | `3` |

### Sample Valid Session

```
========================================
       BOOK SHIPMENT
========================================
Sender Name: John
Receiver Name: Alice
Weight (kg): 5
Dimensions (e.g. 10x10x10): 10x10x10
Service Type (standard/express): standard
Delivery Date (YYYY-MM-DD) [optional]: 
Package Count [optional]: 
========================================
Shipment Booked Successfully
  Tracking ID   : TRK-4A2B1C3D4E5F
  Status        : Created
  Sender        : John
  Receiver      : Alice
  Weight        : 5.0 kg
  Dimensions    : 10x10x10
  Service Type  : standard
========================================
```

### Sample Invalid Session

```
Sender Name: 
Receiver Name: Alice
...
========================================
Error: Sender required
========================================
```

---

## 2. Running the Automated Tests

### White-Box Tests
Tests all internal code paths (branch coverage).

```bash
python3 test_whitebox.py
```

- Reads test cases from `whitebox.csv`
- Prints results table to terminal
- Saves output to `whitebox_results.csv`

### Black-Box Tests
Tests boundary values and equivalence classes.

```bash
python3 test_blackbox.py
```

- Reads test cases from `blackbox.csv`
- Prints results table to terminal
- Saves output to `blackbox_results.csv`

### Code Coverage
Measures the percentage of code executed by the white-box and black-box tests.

```bash
python3 run_coverage.py
```

- Runs both test suites automatically.
- Prints a terminal summary of line/branch coverage per file.
- Generates a detailed HTML report in `coverage_html/index.html`.
- To view the HTML report, open `coverage_html/index.html` in your web browser.

---

## 3. Validation Rules

| Field | Rule | Error Message |
|-------|------|--------------|
| All mandatory fields | At least one must be filled | `Mandatory fields missing` |
| Sender Name | Must not be empty | `Sender required` |
| Receiver Name | Must not be empty | `Receiver required` |
| Weight | Must be **greater than 0** | `Invalid weight` |
| Weight | Must be **≤ 50 kg** | `Exceeds weight limit` |
| Dimensions | Must not be empty | `Invalid dimensions` |
| Dimensions | If LxWxH format, all values must be **> 0** | `Invalid dimensions` |
| Service Type | Must not be empty | `Select service type` |
| Delivery Date | Must be **on or after** today's date | `Invalid delivery date` |
| Package Count | Must be **≤ 10** | `Limit exceeded` |

---

## 4. Edge Cases to Be Aware Of

### ⚠️ Weight
- `0 kg` → **rejected** (must be strictly greater than 0)
- `50 kg` → **accepted** (maximum boundary)
- `51 kg` → **rejected** (exceeds limit)
- Negative values → **rejected**

### ⚠️ Dimensions
- Empty string → **rejected**
- `0x0x0` → **rejected** (all values must be > 0)
- `0x10x10` → **rejected** (any zero value is invalid)
- `10x10x10` → **accepted**
- Free-form text like `"large"` → **accepted** (not in LxWxH format, treated as a label)

### ⚠️ Service Type
- `standard` and `express` are both **treated identically** — there is no functional difference between them in the system. Any non-empty string is accepted.

### ⚠️ Delivery Date (Optional)
- Leave blank to skip
- Format must be `YYYY-MM-DD` — any other format is silently ignored
- Same-day delivery (delivery date = today) is **accepted**
- Past dates → **rejected**

### ⚠️ Package Count (Optional)
- Leave blank to skip
- `10` (max limit) → **accepted**
- `11` or more → **rejected**

### ⚠️ All Fields Empty
- Submitting everything blank returns `Mandatory fields missing` (not individual field errors)

### ⚠️ Invalid Weight Input (Non-Numeric)
- Typing letters instead of a number for weight defaults to `0.0`, which is then rejected as `Invalid weight`

---

## 5. Business Constants (editable in `booking_controller.py`)

```python
MIN_WEIGHT      = 0.0   # exclusive (weight must be strictly > 0)
MAX_WEIGHT      = 50.0  # inclusive
MAX_PACKAGE_COUNT = 10  # inclusive
```

To change limits, edit these three values — no other code changes needed.

---

## 6. Output Files

| File | Contents |
|------|----------|
| `whitebox_results.csv` | Original whitebox columns + `ActualOutput` + `Result` (PASS/FAIL) |
| `blackbox_results.csv` | Original blackbox columns + `ActualOutput` + `Result` (PASS/FAIL) |

Pass rate summary is printed at the bottom of each test run.
