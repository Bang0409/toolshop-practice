# BUG_REPORT - Toolshop BUGGY

A defect counts when: green on PROD, red on BUGGY, evidence attached (trace or screenshot), and you can say what was expected and what happened. Several red tests from one defect = one bug.

Run: `python -m pytest tests/buoi4 --screenshot only-on-failure --tracing retain-on-failure`, DATE_HERE, COMMIT_HERE

Validation result: PROD — 7 passed; BUGGY — 7 failed.

| Code | Feature | Title | Severity | Detected by |
|---|---|---|---|---|
| BUG-001 | Shopping cart | Incorrect toast after adding a product | Medium | B4.a |
| BUG-002 | Shopping cart | Incorrect product line total | High | B4.b |

## BUG-001 - Incorrect toast after adding a product

- **Feature:** Add to cart.
- **Environment:** https://with-bugs.practicesoftwaretesting.com (green on PROD).
- **Steps to reproduce:**
  1. Open the Toolshop BUGGY homepage.
  2. Select the Combination Pliers product.
  3. Keep the quantity at 1.
  4. Click the Add to cart button.
  5. Observe the toast notification.
- **Expected:** The toast displays "Product added to shopping cart."
- **Actual:** The toast displays "Oeps, something went wrong." although the cart badge shows 1.
- **Detected by:** `tests/buoi4/test_b4_loose.py::test_b4_a_add_to_cart_shows_a_toast`
- **Evidence:** `docs/screenshots/BUG-001.png`, `docs/screenshots/BUG-001-trace.zip`.
- **Notes:** The incorrect toast may mislead users into thinking the product was not added successfully. The toast disappears before the assertion timeout, so the trace and assertion call log provide important evidence.

## BUG-002 - Incorrect product line total

- **Feature:** Shopping cart price calculation.
- **Environment:** https://with-bugs.practicesoftwaretesting.com (green on PROD).
- **Steps to reproduce:**
  1. Open the Toolshop BUGGY homepage.
  2. Select the Combination Pliers product.
  3. Observe the unit price of $14.15.
  4. Set the quantity to 2.
  5. Click the Add to cart button.
  6. Open the shopping cart.
  7. Observe the product line total.
- **Expected:** The product line total is $28.30 ($14.15 × 2).
- **Actual:** The product line total is $0.00.
- **Detected by:** `tests/buoi4/test_b4_loose.py::test_b4_b_cart_has_a_total`
- **Evidence:** `docs/screenshots/BUG-002.png`, `docs/screenshots/BUG-002-trace.zip`.
- **Notes:** The incorrect line total affects the accuracy of shopping cart price calculations. The test fails at the line total assertion, before checking the overall cart total.