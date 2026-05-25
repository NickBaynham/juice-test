"""OrderSummaryPage — checkout review (``#/order-summary``).

Source spec: ``specs/bdd/markdown/checkout_workflow.md`` (CW-310, CW-311).

The Order Summary sub-table on this page has four rows in this order:
Items, Delivery, Promotion, Total Price. The "Place your order and pay"
button commits the order; see :class:`OrderCompletionPage` for the
post-submit observations.
"""

from __future__ import annotations

from playwright.sync_api import Locator

from framework.pages.base_page import BasePage


class OrderSummaryPage(BasePage):
    URL_PATH = "/#/order-summary"

    @property
    def address_panel(self) -> Locator:
        # The page has nested mat-cards: an outer wrapper that contains
        # ALL summary content (so it has "Delivery Address" too) and an
        # inner card scoped to the address only. Exclude the outer by
        # filtering OUT cards that also contain "Payment Method".
        return (
            self.page.locator("mat-card")
            .filter(has_text="Delivery Address")
            .filter(has_not_text="Payment Method")
        )

    @property
    def payment_method_panel(self) -> Locator:
        return (
            self.page.locator("mat-card")
            .filter(has_text="Payment Method")
            .filter(has_not_text="Delivery Address")
        )

    @property
    def order_summary_table(self) -> Locator:
        # Inside the Order Summary card, the breakdown is a real HTML
        # <table class="mat-table"> with <tr class="mat-row">. Distinct
        # from the basket/payment pages which use the Material web-component
        # <mat-table> / <mat-row>.
        return self.page.locator("table.mat-table").filter(has_text="Total Price")

    @property
    def order_summary_rows(self) -> Locator:
        return self.order_summary_table.locator("tr.mat-row")

    @property
    def place_order_button(self) -> Locator:
        # aria-label is "Complete your purchase"; visible text is
        # "Place your order and pay".
        return self.page.get_by_role("button", name="Complete your purchase")
