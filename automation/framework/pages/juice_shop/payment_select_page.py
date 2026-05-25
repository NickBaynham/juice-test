"""PaymentSelectPage — third step of checkout (``#/payment/shop``).

Source spec: ``specs/bdd/markdown/checkout_workflow.md`` (CW-308, CW-309).
"""

from __future__ import annotations

import re

from playwright.sync_api import Locator

from framework.pages.base_page import BasePage


class PaymentSelectPage(BasePage):
    URL_PATH = "/#/payment/shop"

    @property
    def heading(self) -> Locator:
        return self.page.get_by_role("heading", name="My Payment Options")

    @property
    def saved_card_rows(self) -> Locator:
        # Juice Shop uses <mat-table> / <mat-row>, NOT <table><tr>. One
        # <mat-row> per saved card.
        return self.page.locator("mat-row")

    @property
    def wallet_balance_text(self) -> Locator:
        return self.page.get_by_text("Wallet Balance")

    @property
    def wallet_pay_button(self) -> Locator:
        # Pay button inside the wallet section; disabled when balance < total.
        # Use a regex anchored to "Pay " to avoid matching "Other payment
        # options" via accessible-name substring match (Playwright's name
        # matcher is fuzzy by default).
        return self.page.get_by_role("button", name=re.compile(r"^Pay\s+\d"))

    def expander(self, label: str) -> Locator:
        # The three named expanders are buttons with accessible names.
        return self.page.get_by_role("button", name=label)

    @property
    def continue_button(self) -> Locator:
        return self.page.get_by_role("button", name="Proceed to review")

    def select_first_saved_card(self) -> None:
        self.saved_card_rows.first.locator("mat-radio-button input[type='radio']").click()
