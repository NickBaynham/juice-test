"""Checkout workflow tests for OWASP Juice Shop.

Source spec: ``specs/bdd/markdown/checkout_workflow.md``
Gherkin: ``specs/bdd/features/checkout_workflow.feature``
Predecessor session: ``sessions/mcp-exploration/juice-shop/checkout-workflow_session.md``

Only scenarios that are all of: High priority, ``@automatable``, NOT
``@needs-clarification``, NOT ``Do Not Automate`` are implemented here.
That selects CW-301, 302, 304, 306, 308, 310, 312, 313, 314.

CW-312/313/314 are observations on the same post-place-order state. They
are implemented as a SINGLE test function that places exactly one order
per run and asserts each observation in turn. Splitting them would either
require placing three orders per run (state accumulation) or sharing the
order id across function-scoped pytest contexts (fragile). The combined
test's docstring lists all three source scenario IDs.

Skipped (deliberately):
* CW-303, CW-319 — ``@needs-clarification``.
* CW-305, CW-307, CW-311, CW-315, CW-318 — Medium priority and/or potential-defect.
* CW-309 — Medium priority.
* CW-316, CW-317, CW-320 — ``Do Not Automate`` (defect investigation or intentional CTF surface).

IMPORTANT — re-seed requirement. CW-312/313/314 mutates bender's basket
(clears it on order placement). Subsequent runs of CW-302 require a
re-seeded local Juice Shop instance. See the implementation report's
"Re-seed requirement" section.
"""

from __future__ import annotations

import re

import pytest
from playwright.sync_api import Page, expect

from framework.pages.juice_shop.address_select_page import AddressSelectPage
from framework.pages.juice_shop.basket_page import BasketPage
from framework.pages.juice_shop.delivery_method_page import DeliveryMethodPage
from framework.pages.juice_shop.order_completion_page import OrderCompletionPage
from framework.pages.juice_shop.order_summary_page import OrderSummaryPage
from framework.pages.juice_shop.payment_select_page import PaymentSelectPage


# --- CW-301 -----------------------------------------------------------------


@pytest.mark.ui
@pytest.mark.smoke
@pytest.mark.login
@pytest.mark.checkout
def test_cw_301_successful_login_redirects_and_basket_badge(
    juice_shop_authenticated_page: Page,
    juice_shop_checkout_data: dict,
) -> None:
    """CW-301 — Successful login redirects to /search and surfaces basket badge.

    Source: specs/bdd/markdown/checkout_workflow.md#scenario-successful-login-redirects-to-search-and-surfaces-basket-badge
    Scenario ID: CW-301
    """
    expected_items = juice_shop_checkout_data["basket"]["expected_total_items"]
    page = juice_shop_authenticated_page

    # The fixture has already logged in and waited for #/search.
    assert page.url.endswith("#/search"), (
        f"Expected URL ending with #/search, got {page.url!r}"
    )
    token = page.evaluate("() => window.localStorage.getItem('token')")
    assert token, "Expected a JWT token in localStorage after login"
    badge = page.locator(
        'button[aria-label="Show the shopping cart"] .fa-layers-counter'
    )
    expect(badge).to_have_text(str(expected_items))


# --- CW-302 -----------------------------------------------------------------


@pytest.mark.ui
@pytest.mark.checkout
def test_cw_302_basket_page_route_owner_heading_and_contents(
    juice_shop_basket_page: BasketPage,
    juice_shop_checkout_data: dict,
    juice_shop_bender_credential,
) -> None:
    """CW-302 — Basket page route, owner heading, and contents table.

    Source: specs/bdd/markdown/checkout_workflow.md#scenario-basket-page-route-owner-heading-and-contents-table
    Scenario ID: CW-302
    """
    expected_items = juice_shop_checkout_data["basket"]["expected_total_items"]

    juice_shop_basket_page.open()

    assert juice_shop_basket_page.page.url.endswith("#/basket"), (
        f"Expected URL ending with #/basket, got {juice_shop_basket_page.page.url!r}"
    )
    expect(juice_shop_basket_page.heading).to_contain_text(
        juice_shop_bender_credential.email
    )
    expect(juice_shop_basket_page.basket_rows).to_have_count(expected_items)
    expect(juice_shop_basket_page.basket_badge).to_have_text(str(expected_items))


# --- CW-304 -----------------------------------------------------------------


@pytest.mark.ui
@pytest.mark.checkout
def test_cw_304_address_selection_enables_continue(
    juice_shop_basket_page: BasketPage,
    juice_shop_address_select_page: AddressSelectPage,
) -> None:
    """CW-304 — Address selection enables Continue.

    Source: specs/bdd/markdown/checkout_workflow.md#scenario-address-selection-enables-continue
    Scenario ID: CW-304
    """
    juice_shop_basket_page.open()
    juice_shop_basket_page.checkout_button.click()

    expect(juice_shop_address_select_page.heading).to_be_visible()
    expect(juice_shop_address_select_page.continue_button).to_be_disabled()

    juice_shop_address_select_page.select_first_address()

    expect(juice_shop_address_select_page.continue_button).to_be_enabled()


# --- CW-306 -----------------------------------------------------------------


@pytest.mark.ui
@pytest.mark.checkout
def test_cw_306_delivery_options_expose_three_speeds(
    juice_shop_basket_page: BasketPage,
    juice_shop_address_select_page: AddressSelectPage,
    juice_shop_delivery_method_page: DeliveryMethodPage,
    juice_shop_checkout_data: dict,
) -> None:
    """CW-306 — Delivery options expose three speeds with prices and durations.

    Source: specs/bdd/markdown/checkout_workflow.md#scenario-delivery-options-expose-three-speeds-with-prices-and-durations
    Scenario ID: CW-306
    """
    expected_options = juice_shop_checkout_data["delivery_options"]

    juice_shop_basket_page.open()
    juice_shop_basket_page.checkout_button.click()
    juice_shop_address_select_page.select_first_address()
    juice_shop_address_select_page.continue_button.click()

    expect(juice_shop_delivery_method_page.heading).to_be_visible()
    rows = juice_shop_delivery_method_page.delivery_option_rows
    expect(rows).to_have_count(len(expected_options))
    for index, option in enumerate(expected_options):
        row = rows.nth(index)
        expect(row).to_contain_text(option["name"])
        expect(row).to_contain_text(option["price_text"])
        expect(row).to_contain_text(option["duration"])


# --- CW-308 -----------------------------------------------------------------


@pytest.mark.ui
@pytest.mark.checkout
def test_cw_308_payment_screen_exposes_card_wallet_and_expanders(
    juice_shop_basket_page: BasketPage,
    juice_shop_address_select_page: AddressSelectPage,
    juice_shop_delivery_method_page: DeliveryMethodPage,
    juice_shop_payment_select_page: PaymentSelectPage,
    juice_shop_checkout_data: dict,
) -> None:
    """CW-308 — Payment screen exposes saved card, wallet section, and three expanders.

    Source: specs/bdd/markdown/checkout_workflow.md#scenario-payment-screen-exposes-saved-card-wallet-section-and-three-expanders
    Scenario ID: CW-308
    """
    card = juice_shop_checkout_data["card"]
    expanders = juice_shop_checkout_data["payment_expanders"]

    juice_shop_basket_page.open()
    juice_shop_basket_page.checkout_button.click()
    juice_shop_address_select_page.select_first_address()
    juice_shop_address_select_page.continue_button.click()
    juice_shop_delivery_method_page.select_delivery_option("Standard Delivery")
    juice_shop_delivery_method_page.continue_button.click()

    expect(juice_shop_payment_select_page.heading).to_be_visible()
    rows = juice_shop_payment_select_page.saved_card_rows
    expect(rows).to_have_count(1)
    saved_card_row = rows.first
    expect(saved_card_row).to_contain_text(card["masked"])
    expect(saved_card_row).to_contain_text(card["cardholder"])
    expect(saved_card_row).to_contain_text(card["expiry"])
    expect(juice_shop_payment_select_page.wallet_balance_text).to_be_visible()
    expect(juice_shop_payment_select_page.wallet_pay_button).to_be_visible()
    for label in expanders:
        expect(juice_shop_payment_select_page.expander(label)).to_be_visible()


# --- CW-310 -----------------------------------------------------------------


@pytest.mark.ui
@pytest.mark.checkout
def test_cw_310_order_summary_review_screen_contents(
    juice_shop_basket_page: BasketPage,
    juice_shop_address_select_page: AddressSelectPage,
    juice_shop_delivery_method_page: DeliveryMethodPage,
    juice_shop_payment_select_page: PaymentSelectPage,
    juice_shop_order_summary_page: OrderSummaryPage,
    juice_shop_checkout_data: dict,
) -> None:
    """CW-310 — Order summary review screen contents.

    Source: specs/bdd/markdown/checkout_workflow.md#scenario-order-summary-review-screen-contents
    Scenario ID: CW-310
    """
    card_masked_last4 = juice_shop_checkout_data["card"]["masked"][-4:]
    summary_rows = juice_shop_checkout_data["order_summary"]

    juice_shop_basket_page.open()
    juice_shop_basket_page.checkout_button.click()
    juice_shop_address_select_page.select_first_address()
    juice_shop_address_select_page.continue_button.click()
    juice_shop_delivery_method_page.select_delivery_option("Standard Delivery")
    juice_shop_delivery_method_page.continue_button.click()
    juice_shop_payment_select_page.select_first_saved_card()
    juice_shop_payment_select_page.continue_button.click()

    # Address + payment panels present.
    expect(juice_shop_order_summary_page.address_panel).to_be_visible()
    expect(juice_shop_order_summary_page.payment_method_panel).to_contain_text(
        f"Card ending in {card_masked_last4}"
    )

    # Order Summary sub-table has the four expected rows in order.
    rows = juice_shop_order_summary_page.order_summary_rows
    expect(rows).to_have_count(len(summary_rows))
    for index, row_data in enumerate(summary_rows):
        row = rows.nth(index)
        expect(row).to_contain_text(row_data["row"])
        expect(row).to_contain_text(row_data["value"])

    expect(juice_shop_order_summary_page.place_order_button).to_be_enabled()


# --- CW-312 + CW-313 + CW-314 (combined) -----------------------------------


@pytest.mark.ui
@pytest.mark.checkout
@pytest.mark.api
def test_cw_312_313_314_place_order_and_completion_state(
    juice_shop_basket_page: BasketPage,
    juice_shop_address_select_page: AddressSelectPage,
    juice_shop_delivery_method_page: DeliveryMethodPage,
    juice_shop_payment_select_page: PaymentSelectPage,
    juice_shop_order_summary_page: OrderSummaryPage,
    juice_shop_order_completion_page: OrderCompletionPage,
    juice_shop_checkout_data: dict,
) -> None:
    """CW-312 + CW-313 + CW-314 — Place order, basket cleared, Track Orders link with matching id.

    Source: specs/bdd/markdown/checkout_workflow.md
        * CW-312 — Order placement returns 200 and navigates to completion
        * CW-313 — Post-order basket badge is zero
        * CW-314 — Order completion page contains a Track Orders link with matching id

    NOTE: this single test makes the suite place exactly one order per run.
    Splitting into three tests would either place three orders per run
    (accumulating state) or require sharing order-id across function-scoped
    contexts. See the implementation report's "Re-seed requirement" section.
    """
    page = juice_shop_basket_page.page
    order_id_pattern = juice_shop_checkout_data["order_id_pattern"]

    juice_shop_basket_page.open()
    juice_shop_basket_page.checkout_button.click()
    juice_shop_address_select_page.select_first_address()
    juice_shop_address_select_page.continue_button.click()
    juice_shop_delivery_method_page.select_delivery_option("Standard Delivery")
    juice_shop_delivery_method_page.continue_button.click()
    juice_shop_payment_select_page.select_first_saved_card()
    juice_shop_payment_select_page.continue_button.click()

    # CW-312 — Listen for the checkout POST while clicking Place Order.
    checkout_url_re = re.compile(r"/rest/basket/\d+/checkout$")
    checkout_requests: list[dict] = []

    def _record(response):
        if response.request.method == "POST" and checkout_url_re.search(response.url):
            checkout_requests.append(
                {"url": response.url, "status": response.status}
            )

    page.on("response", _record)

    with page.expect_response(
        lambda r: r.request.method == "POST" and checkout_url_re.search(r.url) is not None
    ) as response_info:
        juice_shop_order_summary_page.place_order_button.click()
    response = response_info.value

    # CW-312 assertions
    assert response.status == 200, (
        f"Expected 200 from {response.url!r}, got {response.status}"
    )
    assert len(checkout_requests) == 1, (
        f"Expected exactly one POST to /rest/basket/<id>/checkout, "
        f"got {len(checkout_requests)}: {checkout_requests!r}"
    )
    page.wait_for_url(re.compile(r"#/order-completion/[0-9a-f]+-[0-9a-f]+$"))
    order_id = juice_shop_order_completion_page.order_id_from_url()
    assert re.match(order_id_pattern, order_id), (
        f"Order id {order_id!r} does not match pattern {order_id_pattern!r}"
    )

    # CW-313 assertion — post-order basket badge reads "0".
    # Juice Shop keeps the badge element present and updates its text to
    # "0" (with a short refresh lag, so the expect's auto-wait is
    # important). This matches the BDD spec literal: "the header basket
    # badge reads `0`."
    expect(juice_shop_order_completion_page.heading).to_be_visible()
    expect(juice_shop_order_completion_page.basket_badge).to_have_text(
        "0", timeout=5000
    )

    # CW-314 assertion — Track Orders link's id matches the URL path id.
    href = juice_shop_order_completion_page.track_orders_link.get_attribute("href")
    assert href is not None, "Track Orders link missing href"
    assert href.endswith(f"?id={order_id}"), (
        f"Expected Track Orders href to end with '?id={order_id}', got {href!r}"
    )
