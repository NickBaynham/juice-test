"""AddressSelectPage — first step of checkout (``#/address/select``).

Source spec: ``specs/bdd/markdown/checkout_workflow.md`` (CW-304, CW-305).

NOTE on CW-305: the Continue button's accessible name is
``"Proceed to payment selection"`` but it navigates to ``#/delivery-method``.
Tests reach Continue by accessible name; CW-305 is locked in a separate
needs-clarification lane and is not implemented here.
"""

from __future__ import annotations

from playwright.sync_api import Locator

from framework.pages.base_page import BasePage


class AddressSelectPage(BasePage):
    URL_PATH = "/#/address/select"

    @property
    def heading(self) -> Locator:
        return self.page.get_by_role("heading", name="Select an address")

    @property
    def address_radios(self) -> Locator:
        # One radio per saved-address row.
        return self.page.locator("mat-radio-button input[type='radio']")

    @property
    def continue_button(self) -> Locator:
        return self.page.get_by_role("button", name="Proceed to payment selection")

    def select_first_address(self) -> None:
        self.address_radios.first.click()
