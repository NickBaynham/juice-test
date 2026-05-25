"""HeaderSearch — Juice Shop header search affordance.

A component because the header is shared across every Juice Shop route.
The component does not assert on anything itself; tests assert on the
resulting URL, heading, or result set after :meth:`submit` is called.

Source spec: ``specs/bdd/markdown/anonymous_product_browsing.md`` (APB-110).
"""

from __future__ import annotations

from playwright.sync_api import Locator, Page


class HeaderSearch:
    def __init__(self, page: Page) -> None:
        self.page = page

    # --- Locators ---------------------------------------------------------

    @property
    def open_button(self) -> Locator:
        return self.page.get_by_role("button", name="Open search")

    @property
    def input(self) -> Locator:
        # The only visible <input type="text"> on the page once the search is
        # opened. Juice Shop's header search input has no id or aria-label;
        # this is the smallest cut that picks it out without depending on
        # CSS classes.
        return self.page.locator('input[type="text"]').first

    @property
    def close_button(self) -> Locator:
        return self.page.get_by_role("button", name="Close search")

    # --- Actions ---------------------------------------------------------

    def open(self) -> None:
        self.open_button.click()

    def submit(self, query: str) -> None:
        """Open search if necessary, type the query, press Enter."""
        self.open()
        self.input.fill(query)
        self.input.press("Enter")
