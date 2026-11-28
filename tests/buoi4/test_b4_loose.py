"""Buoi 4 - LOOSE assertions. Every test here is green on PROD *and* on BUGGY.

That is the problem: BUGGY has real defects in exactly these features, and this suite misses all of them.

Exercise B4.4: for each test, tighten the assertion so that it
  - stays green on PROD,
  - turns red on BUGGY,
  - and the failure message tells a developer what is wrong.
Do NOT add new tests to reach a number. Strengthen the expectation.

Run on BUGGY:
  BASE_URL=https://with-bugs.practicesoftwaretesting.com API_URL=https://api-with-bugs.practicesoftwaretesting.com ROUTE_PREFIX=/# pytest tests/buoi4 -v
"""
import re

import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage
from pages.login_page import LoginPage


@pytest.mark.regression
@pytest.mark.ui
def test_b4_a_add_to_cart_shows_a_toast(page):
    """Goal: user gets feedback after add-to-cart. Precondition: none. Expected: a toast appears."""
    product = HomePage(page).open().open_product("Combination Pliers").add_to_cart()
    expect(product.toast.first).to_have_text("Product added to shopping cart.")



@pytest.mark.regression
@pytest.mark.ui
def test_b4_b_cart_has_a_total(page):
    """Verify product quantity, line price and cart total."""
    product = HomePage(page).open().open_product("Combination Pliers")

    expect(product.unit_price).to_be_visible()
    unit_price = product.price()
    quantity = 2
    expected_total = round(unit_price * quantity, 2)

    cart = product.add_to_cart(quantity=quantity).go_to_cart()

    expect(cart.product_titles.first).to_have_text("Combination Pliers")
    expect(cart.quantities.first).to_have_value(str(quantity))
    expect(cart.line_prices.first).to_be_visible()

    line_totals = cart.line_totals()

    assert line_totals == pytest.approx([expected_total]), (
        f"Wrong line totals: expected {[expected_total]}, got {line_totals}"
    )

    expect(cart.total).to_be_visible()
    actual_total = cart.total_value()

    assert actual_total == pytest.approx(expected_total), (
        f"Wrong cart total: expected {expected_total}, got {actual_total}"
    )




@pytest.mark.regression
@pytest.mark.ui
def test_b4_c_search_without_results_counts_zero(page):
    """Verify the empty search result message."""
    home = HomePage(page).open().search("zzz-no-such-tool")

    expect(home.search_completed).to_be_attached()
    expect(home.search_result_count).to_have_text(
    "0 products found for 'zzz-no-such-tool'"
)
    expect(home.no_results).to_be_visible()
    expect(home.no_results).to_have_text("There are no products found.")




@pytest.mark.regression
@pytest.mark.ui
def test_b4_d_login_empty_form_stays_on_login(page):
    """Verify validation messages for empty email and password."""
    login = LoginPage(page).open()
    login.submit_button.click()

    expect(page).to_have_url(re.compile(r"/auth/login$"))
    expect(login.email_error).to_have_text("Email is required")
    expect(login.password_error).to_have_text("Password is required")



@pytest.mark.regression
@pytest.mark.ui
def test_b4_e_header_has_contact_and_search(page):
    """Verify the Contact menu and Search button labels."""
    home = HomePage(page).open()

    expect(home.nav_contact).to_have_text("Contact")
    expect(home.search_button).to_have_text("Search")




@pytest.mark.regression
@pytest.mark.ui
def test_b4_f_home_lists_products(page, api):
    """Verify pagination when products exceed one page."""
    home = HomePage(page).open()
    expect(home.product_names.first).to_be_visible()

    meta = api.get("/products", params={"page": 1}).json()

    if meta["total"] > meta["per_page"]:
        expect(home.pagination_next).to_be_visible()




@pytest.mark.regression
@pytest.mark.api
def test_b4_g_search_api_finds_wrench(api):
    """Verify that all search results match the keyword wrench."""
    names = [
        p["name"]
        for p in api.get(
            "/products/search",
            params={"q": "wrench"}
        ).json()["data"]
    ]

    assert len(names) > 0, "Search returned no products"

    wrong_names = [
        name for name in names
        if "wrench" not in name.lower()
    ]

    assert not wrong_names, (
        f"Search for 'wrench' returned unrelated products: {wrong_names}"
    )

