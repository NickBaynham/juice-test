"""BasketPage — Juice Shop basket route (``#/basket``).

Source spec: ``specs/bdd/markdown/checkout_workflow.md`` (CW-302).

The basket is a dedicated route, NOT a modal or drawer. Header chrome
(account menu, search, basket button) lives on every Juice Shop route;
this page object scopes its locators to the basket-specific content.
"""

from __future__ import annotations

from playwright.sync_api import Locator

from framework.pages.base_page import BasePage


class BasketPage(BasePage):
    URL_PATH = "/#/basket"

    @property
    def heading(self) -> Locator:
        return self.page.get_by_role("heading", level=1)

    @property
    def basket_rows(self) -> Locator:
        # Juice Shop uses Angular Material's <mat-table> which renders to
        # <mat-row> elements, NOT to standard <table><tr>. One <mat-row>
        # per product line.
        return self.page.locator("mat-row")

    @property
    def basket_badge(self) -> Locator:
        # The cart-button count is in a FontAwesome layered counter span,
        # NOT in a standard mat-badge-content (the header doesn't use
        # mat-badge here).
        return self.page.locator(
            'button[aria-label="Show the shopping cart"] .fa-layers-counter'
        )

    @property
    def checkout_button(self) -> Locator:
        return self.page.get_by_role("button", name="Checkout")
