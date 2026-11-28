
"""Flaky clinic - Buoi 4, exercise B4.1."""

import re
from uuid import uuid4

from playwright.sync_api import expect

from conftest import register_user, strong_password
from pages.home_page import HomePage, PRODUCT_LIST


# Patient 1 - Wait for search completion
def test_patient1_search_hammer(page):
    home = HomePage(page).open()
    expect(home.product_names.first).to_be_visible()

    home.search("hammer")
    expect(home.search_completed).to_be_attached()

    names = home.product_names.all_inner_texts()
    assert names and all("hammer" in n.lower() for n in names), names


# Patient 2 - Wait for sorting completion
def test_patient2_sort_price_desc(page):
    home = HomePage(page).open()
    expect(home.product_names.first).to_be_visible()

    home.sort_by("price,desc")
    expect(home.sorting_completed).to_be_attached()

    prices = home.prices()
    assert prices
    assert prices == sorted(prices, reverse=True), prices


# Patient 3 - Independent test data
def test_patient3_a_create_cart(api):
    response = api.post("/carts")
    assert response.ok, response.text()

    cart_id = response.json()["id"]
    assert cart_id


def test_patient3_b_add_product_to_the_same_cart(api):
    cart_response = api.post("/carts")
    assert cart_response.ok, cart_response.text()
    cart_id = cart_response.json()["id"]

    product = api.get(
        "/products", params={"page": 1}
    ).json()["data"][0]

    response = api.post(
        f"/carts/{cart_id}",
        data={
            "product_id": product["id"],
            "quantity": 1
        }
    )

    assert response.ok, response.text()


# Patient 4 - Unique email for every execution
def test_patient4_register_clinic_user(api):
    email = f"qa-clinic-{uuid4().hex}@example.com"

    response = register_user(
        api, email, strong_password()
    )

    assert response.status == 201, response.text()



# Patient 5 - Wait for filtered product list
def test_patient5_price_slider_max_15(page):
    home = HomePage(page).open()
    expect(home.product_names.first).to_be_visible()

    slider = page.get_by_role("slider").nth(1)
    slider.focus()

    with page.expect_response(
        lambda r: PRODUCT_LIST.search(r.url) is not None
    ):
        for _ in range(85):
            page.keyboard.press("ArrowLeft")

    expect(slider).to_have_attribute("aria-valuenow", "15")

    invalid_prices = home.product_prices.filter(
        has_not_text=re.compile(
            r"^\s*\$\s*(?:(?:[0-9]|1[0-4])(?:\.\d{1,2})?|15(?:\.0{1,2})?)\s*$"
        )
    )

    try:
        expect(invalid_prices).to_have_count(0)
    except AssertionError:
        print("ALL PRICES:", home.product_prices.all_inner_texts())
        print("INVALID PRICES:", invalid_prices.all_inner_texts())
        print("SLIDER VALUE:", slider.get_attribute("aria-valuenow"))
        raise

    expect(home.product_prices.first).to_be_visible()

    prices = home.prices()
    assert prices and all(p <= 15 for p in prices), prices

