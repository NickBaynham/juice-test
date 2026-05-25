"""Anonymous product browsing tests for OWASP Juice Shop.

Source spec: ``specs/bdd/markdown/anonymous_product_browsing.md``
Gherkin: ``specs/bdd/features/anonymous_product_browsing.feature``
Predecessor session: ``sessions/mcp-exploration/juice-shop/anonymous-product-browsing_session.md``

Only scenarios that are all of: High priority, ``@automatable``, NOT
``@needs-clarification``, NOT ``Do Not Automate`` are implemented here.
That selects APB-101, 102, 103, 104, 105, 107, 108, 109, 110.

Skipped (deliberately):
* APB-106, APB-112, APB-113, APB-117 — ``@needs-clarification``.
* APB-111 — High but ``@needs-clarification`` (Q4 pending).
* APB-114, APB-115 — Medium priority.
* APB-116 — ``Do Not Automate`` (pending Q5).
"""

from __future__ import annotations

import re

import pytest
from playwright.sync_api import expect

from framework.components.juice_shop.header_search import HeaderSearch
from framework.pages.juice_shop.landing_page import LandingPage
from framework.pages.juice_shop.product_detail_dialog import ProductDetailDialog


# --- APB-101 ----------------------------------------------------------------


@pytest.mark.ui
@pytest.mark.smoke
def test_apb_101_anonymous_catalog_initial_state(
    juice_shop_landing_page: LandingPage,
    juice_shop_catalog_data: dict,
) -> None:
    """APB-101 — Anonymous catalog initial state.

    Source: specs/bdd/markdown/anonymous_product_browsing.md#scenario-anonymous-catalog-initial-state
    Scenario ID: APB-101
    """
    expected_total = juice_shop_catalog_data["expected_total"]
    default_page_size = juice_shop_catalog_data["default_page_size"]

    juice_shop_landing_page.open()

    expect(juice_shop_landing_page.product_articles).to_have_count(default_page_size)
    expect(juice_shop_landing_page.paginator_range_label).to_have_text(
        f"1 – {default_page_size} of {expected_total}"
    )
    assert juice_shop_landing_page.is_previous_page_aria_disabled() is True, (
        "Expected Previous-page to be aria-disabled on page 1"
    )
    assert juice_shop_landing_page.is_next_page_aria_disabled() is False, (
        "Expected Next-page to be enabled on page 1"
    )


# --- APB-102 ----------------------------------------------------------------


@pytest.mark.ui
def test_apb_102_next_page_advances_paginator_and_content(
    juice_shop_landing_page: LandingPage,
    juice_shop_catalog_data: dict,
) -> None:
    """APB-102 — Next page advances paginator and content.

    Source: specs/bdd/markdown/anonymous_product_browsing.md#scenario-next-page-advances-paginator-and-content
    Scenario ID: APB-102
    """
    expected_total = juice_shop_catalog_data["expected_total"]
    default_page_size = juice_shop_catalog_data["default_page_size"]

    juice_shop_landing_page.open()
    expect(juice_shop_landing_page.paginator_range_label).to_have_text(
        f"1 – {default_page_size} of {expected_total}"
    )

    juice_shop_landing_page.click_next_page()

    expect(juice_shop_landing_page.paginator_range_label).to_have_text(
        f"{default_page_size + 1} – {default_page_size * 2} of {expected_total}"
    )
    expect(juice_shop_landing_page.product_articles).to_have_count(default_page_size)


# --- APB-103 ----------------------------------------------------------------


@pytest.mark.ui
def test_apb_103_last_page_disables_next_and_shows_remainder(
    juice_shop_landing_page: LandingPage,
    juice_shop_catalog_data: dict,
) -> None:
    """APB-103 — Last page disables Next and shows the remainder.

    Source: specs/bdd/markdown/anonymous_product_browsing.md#scenario-last-page-disables-next-and-shows-the-remainder
    Scenario ID: APB-103
    """
    expected_total = juice_shop_catalog_data["expected_total"]
    default_page_size = juice_shop_catalog_data["default_page_size"]
    expected_remainder = expected_total - (
        (expected_total // default_page_size) * default_page_size
    )
    if expected_remainder == 0:
        # If total is a multiple of page size, the last page is full.
        expected_remainder = default_page_size

    juice_shop_landing_page.open()

    # Advance until Next is aria-disabled. Bounded loop so a future seed
    # growth does not cause a runaway.
    max_clicks = 20
    for _ in range(max_clicks):
        if juice_shop_landing_page.is_next_page_aria_disabled():
            break
        juice_shop_landing_page.click_next_page()
    else:
        pytest.fail(
            f"Next button never became aria-disabled after {max_clicks} clicks; "
            "seed may have grown beyond the bounded loop."
        )

    expect(juice_shop_landing_page.paginator_range_label).to_have_text(
        f"{expected_total - expected_remainder + 1} – {expected_total} of {expected_total}"
    )
    expect(juice_shop_landing_page.product_articles).to_have_count(expected_remainder)


# --- APB-104 ----------------------------------------------------------------


@pytest.mark.ui
def test_apb_104_previous_page_reverses_the_paginator(
    juice_shop_landing_page: LandingPage,
    juice_shop_catalog_data: dict,
) -> None:
    """APB-104 — Previous page reverses the paginator.

    Source: specs/bdd/markdown/anonymous_product_browsing.md#scenario-previous-page-reverses-the-paginator
    Scenario ID: APB-104
    """
    expected_total = juice_shop_catalog_data["expected_total"]
    default_page_size = juice_shop_catalog_data["default_page_size"]

    juice_shop_landing_page.open()
    juice_shop_landing_page.click_next_page()
    expect(juice_shop_landing_page.paginator_range_label).to_have_text(
        f"{default_page_size + 1} – {default_page_size * 2} of {expected_total}"
    )

    juice_shop_landing_page.click_previous_page()

    expect(juice_shop_landing_page.paginator_range_label).to_have_text(
        f"1 – {default_page_size} of {expected_total}"
    )


# --- APB-105 ----------------------------------------------------------------


@pytest.mark.ui
def test_apb_105_items_per_page_options_are_15_30_45_60(
    juice_shop_landing_page: LandingPage,
    juice_shop_catalog_data: dict,
) -> None:
    """APB-105 — Items-per-page options are 15, 30, 45, 60.

    Source: specs/bdd/markdown/anonymous_product_browsing.md#scenario-items-per-page-options-are-15-30-45-60
    Scenario ID: APB-105

    NOTE: opening the items-per-page combobox uses a JavaScript click on the
    mat-paginator touch-target, per predecessor session anomaly B-01. The
    LandingPage page object encapsulates that workaround.
    """
    expected_options = juice_shop_catalog_data["items_per_page_options"]

    juice_shop_landing_page.open()
    juice_shop_landing_page.open_items_per_page_menu()

    options = juice_shop_landing_page.items_per_page_options()
    expect(options).to_have_count(len(expected_options))
    actual_texts = [opt.inner_text().strip() for opt in options.all()]
    assert actual_texts == expected_options, (
        f"Expected items-per-page options in this order: {expected_options!r}, "
        f"got {actual_texts!r}"
    )


# --- APB-107 ----------------------------------------------------------------


@pytest.mark.ui
def test_apb_107_product_card_click_opens_modal_not_route(
    juice_shop_landing_page: LandingPage,
    juice_shop_product_detail_dialog: ProductDetailDialog,
    juice_shop_catalog_data: dict,
) -> None:
    """APB-107 — Product card click opens a modal, not a route.

    Source: specs/bdd/markdown/anonymous_product_browsing.md#scenario-product-card-click-opens-a-modal-not-a-route
    Scenario ID: APB-107
    """
    product_name = juice_shop_catalog_data["known_product"]["name"]

    juice_shop_landing_page.open()
    url_before = juice_shop_landing_page.page.url

    juice_shop_landing_page.open_product_detail(product_name)

    expect(juice_shop_product_detail_dialog.container).to_be_visible()
    assert juice_shop_landing_page.page.url == url_before, (
        f"Expected URL unchanged after opening detail dialog. Before: "
        f"{url_before!r}, after: {juice_shop_landing_page.page.url!r}"
    )


# --- APB-108 ----------------------------------------------------------------


@pytest.mark.ui
def test_apb_108_product_detail_dialog_content_for_known_product(
    juice_shop_landing_page: LandingPage,
    juice_shop_product_detail_dialog: ProductDetailDialog,
    juice_shop_catalog_data: dict,
) -> None:
    """APB-108 — Product detail dialog content for a known product.

    Source: specs/bdd/markdown/anonymous_product_browsing.md#scenario-product-detail-dialog-content-for-a-known-product
    Scenario ID: APB-108
    """
    product = juice_shop_catalog_data["known_product"]

    juice_shop_landing_page.open()
    juice_shop_landing_page.open_product_detail(product["name"])

    expect(juice_shop_product_detail_dialog.heading).to_have_text(product["name"])
    expect(
        juice_shop_product_detail_dialog.contains_text(product["price_text"])
    ).to_be_visible()
    expect(
        juice_shop_product_detail_dialog.contains_text(product["description"])
    ).to_be_visible()
    expect(
        juice_shop_product_detail_dialog.container.get_by_role(
            "button", name=f"Reviews ({product['reviews_count']})"
        )
    ).to_be_visible()
    expect(juice_shop_product_detail_dialog.close_button).to_be_visible()


# --- APB-109 ----------------------------------------------------------------


@pytest.mark.ui
def test_apb_109_closing_the_product_detail_dialog(
    juice_shop_landing_page: LandingPage,
    juice_shop_product_detail_dialog: ProductDetailDialog,
    juice_shop_catalog_data: dict,
) -> None:
    """APB-109 — Closing the product detail dialog.

    Source: specs/bdd/markdown/anonymous_product_browsing.md#scenario-closing-the-product-detail-dialog
    Scenario ID: APB-109
    """
    product_name = juice_shop_catalog_data["known_product"]["name"]

    juice_shop_landing_page.open()
    juice_shop_landing_page.open_product_detail(product_name)
    expect(juice_shop_product_detail_dialog.container).to_be_visible()

    juice_shop_product_detail_dialog.close()

    expect(juice_shop_product_detail_dialog.container).to_have_count(0)
    expect(juice_shop_landing_page.product_articles.first).to_be_visible()


# --- APB-110 ----------------------------------------------------------------


@pytest.mark.ui
def test_apb_110_header_search_routes_and_renders_results(
    juice_shop_landing_page: LandingPage,
    juice_shop_header_search: HeaderSearch,
    juice_shop_catalog_data: dict,
) -> None:
    """APB-110 — Header search routes and renders results.

    Source: specs/bdd/markdown/anonymous_product_browsing.md#scenario-header-search-routes-and-renders-results
    Scenario ID: APB-110
    """
    search = juice_shop_catalog_data["search"]
    query = search["query"]
    expected_total = search["expected_total"]

    juice_shop_landing_page.open()

    juice_shop_header_search.submit(query)

    # URL pattern assertion via regex — avoids coupling to base URL.
    expect(juice_shop_landing_page.page).to_have_url(
        re.compile(rf"#/search\?q={re.escape(query)}$")
    )
    expect(juice_shop_landing_page.paginator_range_label).to_have_text(
        f"1 – {expected_total} of {expected_total}"
    )
    # Heading echoes the query: "Search Results - apple".
    expect(
        juice_shop_landing_page.page.locator("main").get_by_text(
            f"Search Results - {query}", exact=False
        )
    ).to_be_visible()
