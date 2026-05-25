"""ProductDetailDialog — Juice Shop product detail modal.

The detail view is a Material ``mat-dialog-container`` overlay, NOT a route;
URL does not change when it opens. Scope all locators to the dialog
container to avoid catalog-card name collisions.

Source spec: ``specs/bdd/markdown/anonymous_product_browsing.md`` (APB-107
through APB-109).
"""

from __future__ import annotations

from playwright.sync_api import Locator, Page


class ProductDetailDialog:
    """Wraps an already-opened mat-dialog. Constructed from a Page; does not
    perform full-page navigation.
    """

    def __init__(self, page: Page) -> None:
        self.page = page

    # --- Locators ---------------------------------------------------------

    @property
    def container(self) -> Locator:
        return self.page.locator("mat-dialog-container")

    @property
    def heading(self) -> Locator:
        return self.container.locator("h1").first

    @property
    def close_button(self) -> Locator:
        return self.container.get_by_role("button", name="Close Dialog")

    @property
    def reviews_button(self) -> Locator:
        # Reviews button label is "Reviews (N)" where N is the review count.
        return self.container.get_by_role("button", name="Reviews")

    # --- Actions ---------------------------------------------------------

    def close(self) -> None:
        self.close_button.click()

    # --- Content predicates ----------------------------------------------

    def contains_text(self, value: str) -> Locator:
        return self.container.get_by_text(value, exact=False)
