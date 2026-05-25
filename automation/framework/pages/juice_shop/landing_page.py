"""LandingPage — OWASP Juice Shop catalog landing view.

Also serves the search-results view at ``#/search?q=<query>`` because the
catalog grid, paginator, and product-card affordances are identical. Tests
choose the route by calling :meth:`open` (lands on ``#/``) or by submitting
a header search and asserting on the resulting URL/heading.

Source spec: ``specs/bdd/markdown/anonymous_product_browsing.md``.

Locator notes:
* The "Click for more information" affordance on each product card is a
  ``<section role="button">``, not a ``<button>``. Tests open a specific
  product by filtering the section locator by its visible card text.
* The mat-paginator nav buttons reflect their disabled state via
  ``aria-disabled``, NOT via the DOM ``disabled`` property (anomaly B-08
  in the predecessor anonymous-product-browsing session).
* The mat-paginator items-per-page combobox is overlaid by a
  ``<div class="mat-mdc-paginator-touch-target">`` that intercepts pointer
  events; opening it requires clicking the touch-target div via JavaScript
  (Tool Workaround per anomaly B-01 in the predecessor session).
"""

from __future__ import annotations

import re

from playwright.sync_api import Locator, expect

from framework.pages.base_page import BasePage


class LandingPage(BasePage):
    URL_PATH = "/#/"

    def open(self) -> None:
        """Navigate to the catalog and wait for the data to render.

        Without this wait, the paginator surfaces a transient ``0 of 0``
        state before Angular finishes loading the product list. Subsequent
        reads of ``aria-disabled`` on the nav buttons during that window
        return their initial (empty-data) values rather than the real
        page-1 values, which breaks any test that immediately inspects
        paginator state after open().
        """
        super().open()
        # Wait for the paginator range label to show a non-zero total,
        # which is the most reliable signal that the catalog data arrived.
        expect(self.paginator_range_label).to_have_text(
            re.compile(r"\d+\s+–\s+\d+\s+of\s+\d+")
        )

    # --- Catalog ----------------------------------------------------------

    @property
    def main_heading(self) -> Locator:
        # Both "All Products" (default) and "Search Results - <query>"
        # surface as the first heading inside main; the actual heading is a
        # generic with class label rather than an <h1>, so we match its text
        # via the role region.
        return self.page.locator("main").locator("text=All Products, text=Search Results -").first

    @property
    def product_articles(self) -> Locator:
        return self.page.locator("main article")

    def product_card_open_button(self, product_name: str) -> Locator:
        """The "Click for more information" affordance for a specific product.

        Filter by the visible card text so we hit only the one product card.
        """
        return (
            self.page.locator(
                'section[aria-label="Click for more information about the product"]'
            ).filter(has_text=product_name)
        )

    # --- Paginator --------------------------------------------------------

    @property
    def paginator_range_label(self) -> Locator:
        return self.page.locator("mat-paginator .mat-mdc-paginator-range-label")

    @property
    def paginator_previous_button(self) -> Locator:
        return self.page.locator("button.mat-mdc-paginator-navigation-previous")

    @property
    def paginator_next_button(self) -> Locator:
        return self.page.locator("button.mat-mdc-paginator-navigation-next")

    @property
    def paginator_items_per_page_trigger(self) -> Locator:
        # The visible mat-select trigger showing the current page size.
        return self.page.locator(
            "mat-paginator mat-select .mat-mdc-select-trigger"
        )

    # --- Catalog actions --------------------------------------------------

    def click_next_page(self) -> None:
        self.paginator_next_button.click()

    def click_previous_page(self) -> None:
        self.paginator_previous_button.click()

    def is_next_page_aria_disabled(self) -> bool:
        return self.paginator_next_button.get_attribute("aria-disabled") == "true"

    def is_previous_page_aria_disabled(self) -> bool:
        return self.paginator_previous_button.get_attribute("aria-disabled") == "true"

    @property
    def _paginator_touch_target(self) -> Locator:
        return self.page.locator("mat-paginator .mat-mdc-paginator-touch-target")

    def open_items_per_page_menu(self) -> None:
        # TOOL WORKAROUND: clicking the <mat-select> directly is blocked by
        # the overlay touch-target. Click the touch-target itself via a
        # locator-scoped JS click so Playwright auto-waits for the element
        # to exist (raw page.evaluate(querySelector...click) hits a null
        # before Angular finishes rendering the paginator). See predecessor
        # session anomaly B-01.
        self._paginator_touch_target.evaluate("el => el.click()")

    def items_per_page_options(self) -> Locator:
        # Listbox options rendered into the CDK overlay container.
        return self.page.locator("mat-option")

    def open_product_detail(self, product_name: str) -> None:
        self.product_card_open_button(product_name).click()
