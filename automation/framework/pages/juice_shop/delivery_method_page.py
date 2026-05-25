"""DeliveryMethodPage — second step of checkout (``#/delivery-method``).

Source spec: ``specs/bdd/markdown/checkout_workflow.md`` (CW-306, CW-307).

NOTE on CW-307: the Continue button's accessible name is
``"Proceed to delivery method selection"`` but it navigates to
``#/payment/shop``. CW-307 is locked in a separate needs-clarification
lane and is not implemented here.
"""

from __future__ import annotations

from playwright.sync_api import Locator

from framework.pages.base_page import BasePage


class DeliveryMethodPage(BasePage):
    URL_PATH = "/#/delivery-method"

    @property
    def heading(self) -> Locator:
        return self.page.get_by_role("heading", name="Choose a delivery speed")

    @property
    def delivery_option_rows(self) -> Locator:
        # Juice Shop uses Angular Material's <mat-table>, which renders
        # to <mat-row>, NOT <table><tr>. One <mat-row> per delivery speed.
        return self.page.locator("mat-row")

    @property
    def continue_button(self) -> Locator:
        return self.page.get_by_role(
            "button", name="Proceed to delivery method selection"
        )

    def delivery_option_radio(self, label: str) -> Locator:
        # Scope by the row that contains the label text.
        return self.page.locator("mat-row").filter(has_text=label).locator(
            "mat-radio-button input[type='radio']"
        )

    def select_delivery_option(self, label: str) -> None:
        self.delivery_option_radio(label).click()
