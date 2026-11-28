
"""Flaky clinic - Buoi 4, exercise B4.1."""

import pytest
from playwright.sync_api import expect

from conftest import register_user, strong_password, new_email
from pages.home_page import HomePage, PRODUCT_LIST


# Patient 1 - Wait for search completion
def test_patient1_search_hammer(page):
    home = HomePage(page).open()
    expect(home.product_names.first).to_be_visible()

    home.search("hammer")
    expect(home.search_completed).to_be_attached()

    names = home.product_names.all_inner_texts()
    assert names and all("hammer" in n.lower() for n in names), names


# Patient 2 - Wait for sorting response and completion
def test_patient2_sort_price_desc(page):
    home = HomePage(page).open()
    expect(home.product_names.first).to_be_visible()

    with page.expect_response(
        lambda r: PRODUCT_LIST.search(r.url) is not None
    ):
        home.sort_by("price,desc")

    expect(home.sorting_completed).to_be_attached()

    prices = home.prices()
    assert prices
    assert prices == sorted(prices, reverse=True), prices


# Patient 3 - Independent cart fixture
@pytest.fixture
def cart_id(api):
    response = api.post("/carts")
    assert response.ok, response.text()
    return response.json()["id"]


def test_patient3_a_create_cart(cart_id):
    assert cart_id


def test_patient3_b_add_product_to_the_same_cart(api, cart_id):
    product_response = api.get(
        "/products", params={"page": 1}
    )
    assert product_response.ok, product_response.text()

    product = product_response.json()["data"][0]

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
    email = new_email()

    response = register_user(
        api, email, strong_password()
    )

    assert response.status == 201, response.text()


# Patient 5 - Wait for each slider response
def test_patient5_price_slider_max_20(page):
    home = HomePage(page).open()
    expect(home.product_names.first).to_be_visible()

    for _ in range(4):
        with page.expect_response(
            lambda r: PRODUCT_LIST.search(r.url) is not None
        ) as last:
            home.price_slider_max.press("PageDown")

    expect(home.price_slider_max).to_have_attribute(
        "aria-valuenow", "20"
    )

    products = last.value.json()["data"]
    expected_names = [p["name"] for p in products]

    expect(home.product_names).to_have_text(expected_names)

    prices = home.prices()
    assert prices and all(p <= 20 for p in prices), prices
