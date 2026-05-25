"""OrderCompletionPage — post-place-order confirmation (``#/order-completion/<id>``).

Source spec: ``specs/bdd/markdown/checkout_workflow.md`` (CW-312, CW-313,
CW-314, CW-315).

The order ID is in the URL path and is also propagated to the Track Orders
link's ``?id=`` query parameter. The header basket badge resets to ``0``
after a successful order placement.
"""

from __future__ import annotations

import re

from playwright.sync_api import Locator

from framework.pages.base_page import BasePage


# Match against the full URL string. Python's urlparse treats `#/...` as
# the fragment (without the leading `#`), so matching against `.fragment`
# alone would miss URLs that include the literal `#` separator.
_ORDER_PATH_RE = re.compile(r"/order-completion/([0-9a-f]+-[0-9a-f]+)$")


class OrderCompletionPage(BasePage):
    # No fixed URL_PATH — the path includes a server-generated order id.

    @property
    def heading(self) -> Locator:
        return self.page.get_by_role("heading", name="Thank you for your purchase!")

    @property
    def track_orders_link(self) -> Locator:
        return self.page.get_by_role("link", name="Track Orders")

    @property
    def basket_badge(self) -> Locator:
        # FontAwesome layered counter; absent entirely when count is 0.
        return self.page.locator(
            'button[aria-label="Show the shopping cart"] .fa-layers-counter'
        )

    def order_id_from_url(self) -> str:
        """Return the ``<hex>-<hex>`` order id from the current URL path."""
        match = _ORDER_PATH_RE.search(self.page.url)
        if not match:
            raise AssertionError(
                f"Current URL {self.page.url!r} does not match the expected "
                "/order-completion/<hex>-<hex> pattern"
            )
        return match.group(1)
