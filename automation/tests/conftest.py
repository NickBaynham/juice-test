"""Root conftest for the SauceDemo automation suite.

Fixtures here are intentionally shallow. Page-object fixtures construct
their page from the pytest-playwright ``page`` fixture and the resolved
``Settings``. Test-data fixtures load YAML through
``framework.data.test_data_loader``.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

# Make `config.*` and `framework.*` importable when running pytest from the
# automation/ directory. This is the canonical entry point for `make test`.
AUTOMATION_ROOT = Path(__file__).resolve().parents[1]
if str(AUTOMATION_ROOT) not in sys.path:
    sys.path.insert(0, str(AUTOMATION_ROOT))

from pathlib import Path

import yaml
from playwright.sync_api import Page

from config.settings import Settings, load_settings
from framework.data.test_data_loader import (
    load_checkout_customers,
    load_products,
    load_users,
)
from framework.models.checkout_customer import CheckoutCustomer
from framework.models.login_credential import LoginCredential
from framework.models.product import Product
from framework.models.user import User
from framework.pages.cart_page import CartPage
from framework.pages.checkout_complete_page import CheckoutCompletePage
from framework.pages.checkout_information_page import CheckoutInformationPage
from framework.pages.checkout_overview_page import CheckoutOverviewPage
from framework.pages.inventory_page import InventoryPage
from framework.components.juice_shop.header_search import HeaderSearch
from framework.pages.juice_shop.address_select_page import AddressSelectPage
from framework.pages.juice_shop.basket_page import BasketPage
from framework.pages.juice_shop.delivery_method_page import DeliveryMethodPage
from framework.pages.juice_shop.landing_page import LandingPage as JuiceShopLandingPage
from framework.pages.juice_shop.login_page import LoginPage as JuiceShopLoginPage
from framework.pages.juice_shop.order_completion_page import OrderCompletionPage
from framework.pages.juice_shop.order_summary_page import OrderSummaryPage
from framework.pages.juice_shop.payment_select_page import PaymentSelectPage
from framework.pages.juice_shop.product_detail_dialog import ProductDetailDialog
from framework.pages.login_page import LoginPage
from framework.utils.evidence import save_screenshot


@pytest.fixture(scope="session")
def settings() -> Settings:
    """Resolved environment configuration. Session-scoped because it is read-only."""
    return load_settings()


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args: dict, settings: Settings) -> dict:
    """Bridge the resolved ``Settings.headless`` into pytest-playwright.

    Without this override, the ``headless`` value in ``config/environments.yaml``
    has no effect: pytest-playwright defaults to headless regardless. Browser
    name is selected by pytest-playwright's ``--browser`` CLI flag; the
    ``browser`` field in ``environments.yaml`` is currently advisory.
    """
    return {**browser_type_launch_args, "headless": settings.headless}


# --- Test data fixtures --------------------------------------------------


@pytest.fixture
def users(settings: Settings) -> dict[str, User]:
    """All users defined for the active environment."""
    return load_users(settings.test_data_path)


@pytest.fixture
def standard_user(users: dict[str, User]) -> User:
    """The canonical standard_user account used by smoke tests."""
    return users["standard_user"]


@pytest.fixture
def products(settings: Settings) -> dict[str, Product]:
    """All products defined for the active environment."""
    return load_products(settings.test_data_path)


@pytest.fixture
def backpack(products: dict[str, Product]) -> Product:
    """The Sauce Labs Backpack product used by the smoke suite."""
    return products["sauce_labs_backpack"]


@pytest.fixture
def checkout_customers(settings: Settings) -> dict[str, CheckoutCustomer]:
    """All canonical checkout customers for the active environment."""
    return load_checkout_customers(settings.test_data_path)


@pytest.fixture
def default_checkout_customer(
    checkout_customers: dict[str, CheckoutCustomer],
) -> CheckoutCustomer:
    """The canonical checkout customer used by the smoke suite."""
    return checkout_customers["default"]


# --- Page object fixtures ------------------------------------------------


@pytest.fixture
def login_page(page: Page, settings: Settings) -> LoginPage:
    return LoginPage(page, base_url=settings.base_url)


@pytest.fixture
def inventory_page(page: Page, settings: Settings) -> InventoryPage:
    return InventoryPage(page, base_url=settings.base_url)


@pytest.fixture
def cart_page(page: Page, settings: Settings) -> CartPage:
    return CartPage(page, base_url=settings.base_url)


@pytest.fixture
def checkout_information_page(
    page: Page, settings: Settings
) -> CheckoutInformationPage:
    return CheckoutInformationPage(page, base_url=settings.base_url)


@pytest.fixture
def checkout_overview_page(page: Page, settings: Settings) -> CheckoutOverviewPage:
    return CheckoutOverviewPage(page, base_url=settings.base_url)


@pytest.fixture
def checkout_complete_page(page: Page, settings: Settings) -> CheckoutCompletePage:
    return CheckoutCompletePage(page, base_url=settings.base_url)


# --- Juice Shop fixtures -------------------------------------------------
#
# Juice Shop fixtures live alongside the SauceDemo fixtures above. They always
# load the ``juice_shop_local`` environment regardless of the active APP_ENV
# so that both app suites can run from the same command without env juggling.
# This is the only cross-cutting concern that touches `load_settings`
# directly; tests still receive a Settings instance through a fixture.


@pytest.fixture(scope="session")
def juice_shop_settings() -> Settings:
    """Resolved environment configuration for the local Juice Shop instance."""
    return load_settings("juice_shop_local")


def _seed_juice_shop_dismiss_cookies(page: Page, base_url: str) -> None:
    """Dismiss Juice Shop's Welcome and cookie-consent banners at the context.

    Juice Shop tracks dismissal in cookies (NOT localStorage). pytest-
    playwright contexts are ephemeral so the banners reappear every run
    without this seeding. Scoped to Juice Shop fixtures so SauceDemo tests
    are unaffected.
    """
    page.context.add_cookies(
        [
            {"name": "welcomebanner_status", "value": "dismiss", "url": base_url},
            {"name": "cookieconsent_status", "value": "dismiss", "url": base_url},
        ]
    )


@pytest.fixture
def juice_shop_login_page(page: Page, juice_shop_settings: Settings) -> JuiceShopLoginPage:
    _seed_juice_shop_dismiss_cookies(page, juice_shop_settings.base_url)
    return JuiceShopLoginPage(page, base_url=juice_shop_settings.base_url)


@pytest.fixture
def juice_shop_landing_page(
    page: Page, juice_shop_settings: Settings
) -> JuiceShopLandingPage:
    _seed_juice_shop_dismiss_cookies(page, juice_shop_settings.base_url)
    return JuiceShopLandingPage(page, base_url=juice_shop_settings.base_url)


@pytest.fixture
def juice_shop_product_detail_dialog(page: Page) -> ProductDetailDialog:
    # Pure wrapper over an already-opened mat-dialog; no navigation, no
    # cookie seeding (the parent page fixture handles that).
    return ProductDetailDialog(page)


@pytest.fixture
def juice_shop_header_search(page: Page) -> HeaderSearch:
    # Component on the shared header chrome. Tests own the open/submit flow.
    return HeaderSearch(page)


@pytest.fixture
def juice_shop_catalog_data(juice_shop_settings: Settings) -> dict:
    """Raw YAML map for Juice Shop catalog test data.

    Returned as a dict because entries are a mix of scalars, lists, and
    sub-maps; a single dataclass would be more noise than signal.
    """
    path = juice_shop_settings.test_data_path / "catalog.yaml"
    with path.open("r", encoding="utf-8") as handle:
        return (yaml.safe_load(handle) or {})["catalog"]


@pytest.fixture
def juice_shop_checkout_data(juice_shop_settings: Settings) -> dict:
    """Raw YAML map for Juice Shop checkout test data."""
    path = juice_shop_settings.test_data_path / "checkout.yaml"
    with path.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}


@pytest.fixture
def juice_shop_bender_credential(juice_shop_checkout_data: dict) -> LoginCredential:
    """The publicly documented bender seed credential.

    Bender is published in Juice Shop's users.yml. The credential is
    NOT a secret; same rationale as the SauceDemo demo users in
    test_data/local/users.yaml.
    """
    entry = juice_shop_checkout_data["auth"]["bender"]
    return LoginCredential(
        email=entry["email"],
        password=entry["password"],
        expected_to_authenticate=True,
    )


@pytest.fixture(scope="session")
def juice_shop_bender_basket_reseeded(juice_shop_settings: Settings) -> None:
    """Ensure bender's basket matches the test_data/checkout.yaml expected items.

    Session-scoped so the API reseed happens once per test run. Uses the
    Juice Shop REST API directly (no browser) to: (1) log in as bender,
    (2) fetch the current basket, (3) delete any existing items, (4) POST
    the expected items.

    This fixture exists because Juice Shop's "Best Juice Shop Salesman
    Artwork" seed item (id 42) has a stock count of 1. Any prior order
    placement (including the MCP exploration session) drops it to 0,
    after which the API rejects further add-to-basket requests for it.
    Restarting Juice Shop re-seeds the DB but requires manual action; the
    automation works around this by substituting an in-stock product.
    See test_data/juice_shop_local/checkout.yaml "basket" section.
    """
    import json
    from urllib.request import Request, urlopen

    # Load test data directly here (the YAML fixture is function-scoped).
    path = juice_shop_settings.test_data_path / "checkout.yaml"
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    bender = data["auth"]["bender"]
    expected_items = data["basket"]["items"]
    base = juice_shop_settings.base_url

    def _request(method: str, url: str, token: str | None = None, body: dict | None = None):
        headers = {"Content-Type": "application/json"}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        payload = json.dumps(body).encode("utf-8") if body is not None else None
        req = Request(f"{base}{url}", method=method, headers=headers, data=payload)
        with urlopen(req) as response:
            return json.loads(response.read())

    # 1. Login.
    login_response = _request(
        "POST",
        "/rest/user/login",
        body={"email": bender["email"], "password": bender["password"]},
    )
    auth = login_response["authentication"]
    token = auth["token"]
    basket_id = auth["bid"]

    # 2. Fetch current basket.
    basket = _request("GET", f"/rest/basket/{basket_id}", token=token)
    existing_items = basket["data"].get("Products", [])

    # 3. Delete existing basket items so we start clean.
    for product in existing_items:
        item_id = product["BasketItem"]["id"]
        _request("DELETE", f"/api/BasketItems/{item_id}", token=token)

    # 4. Add expected items.
    for item in expected_items:
        _request(
            "POST",
            "/api/BasketItems",
            token=token,
            body={
                "ProductId": item["product_id"],
                "BasketId": basket_id,
                "quantity": item["quantity"],
            },
        )


@pytest.fixture
def juice_shop_authenticated_page(
    page: Page,
    juice_shop_settings: Settings,
    juice_shop_bender_credential: LoginCredential,
    juice_shop_bender_basket_reseeded: None,
) -> Page:
    """A Page that has logged in as bender via the UI and is on ``#/search``.

    Cookies for the welcome and consent banners are seeded before
    navigation so they never display. The login itself uses the UI rather
    than direct JWT injection so the auth contract stays exercised.

    Depends on the session-scoped basket-reseed fixture so the test starts
    against a known basket state.
    """
    _seed_juice_shop_dismiss_cookies(page, juice_shop_settings.base_url)
    login = JuiceShopLoginPage(page, base_url=juice_shop_settings.base_url)
    login.open()
    login.fill_email(juice_shop_bender_credential.email)
    login.fill_password(juice_shop_bender_credential.password)
    login.submit()
    # After login, Juice Shop redirects to #/search. Wait for that signal
    # before returning the page so downstream tests start authenticated.
    page.wait_for_url(lambda url: url.endswith("#/search"))
    return page


@pytest.fixture
def juice_shop_basket_page(
    juice_shop_authenticated_page: Page, juice_shop_settings: Settings
) -> BasketPage:
    return BasketPage(juice_shop_authenticated_page, base_url=juice_shop_settings.base_url)


@pytest.fixture
def juice_shop_address_select_page(
    juice_shop_authenticated_page: Page, juice_shop_settings: Settings
) -> AddressSelectPage:
    return AddressSelectPage(
        juice_shop_authenticated_page, base_url=juice_shop_settings.base_url
    )


@pytest.fixture
def juice_shop_delivery_method_page(
    juice_shop_authenticated_page: Page, juice_shop_settings: Settings
) -> DeliveryMethodPage:
    return DeliveryMethodPage(
        juice_shop_authenticated_page, base_url=juice_shop_settings.base_url
    )


@pytest.fixture
def juice_shop_payment_select_page(
    juice_shop_authenticated_page: Page, juice_shop_settings: Settings
) -> PaymentSelectPage:
    return PaymentSelectPage(
        juice_shop_authenticated_page, base_url=juice_shop_settings.base_url
    )


@pytest.fixture
def juice_shop_order_summary_page(
    juice_shop_authenticated_page: Page, juice_shop_settings: Settings
) -> OrderSummaryPage:
    return OrderSummaryPage(
        juice_shop_authenticated_page, base_url=juice_shop_settings.base_url
    )


@pytest.fixture
def juice_shop_order_completion_page(
    juice_shop_authenticated_page: Page, juice_shop_settings: Settings
) -> OrderCompletionPage:
    return OrderCompletionPage(
        juice_shop_authenticated_page, base_url=juice_shop_settings.base_url
    )


@pytest.fixture
def juice_shop_login_data(juice_shop_settings: Settings) -> dict:
    """Raw YAML map for Juice Shop login test data.

    Returned as a dict because the entries are a mix of single credentials,
    string lists, and message-string maps; a single dataclass would be more
    noise than signal.
    """
    path = juice_shop_settings.test_data_path / "login.yaml"
    with path.open("r", encoding="utf-8") as handle:
        return (yaml.safe_load(handle) or {})["login"]


@pytest.fixture
def juice_shop_unregistered_credential(juice_shop_login_data: dict) -> LoginCredential:
    """A syntactically valid but unregistered credential for negative-path tests."""
    entry = juice_shop_login_data["unregistered"]
    return LoginCredential(
        email=entry["email"],
        password=entry["password"],
        expected_to_authenticate=False,
    )


# --- Failure-evidence hook -----------------------------------------------


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Capture a screenshot when a test that uses the ``page`` fixture fails.

    No-op for tests that do not consume ``page`` (such as the framework-smoke
    tests). The screenshot is written under ``reports/screenshots/`` via
    ``framework.utils.evidence.save_screenshot``.
    """
    outcome = yield
    report = outcome.get_result()
    if report.when != "call" or not report.failed:
        return
    page = item.funcargs.get("page")
    if page is None:
        return
    save_screenshot(page, item.name)
