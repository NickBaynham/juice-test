"""Login validation tests for OWASP Juice Shop.

Source spec: ``specs/bdd/markdown/login_validation.md``
Gherkin: ``specs/bdd/features/login_validation.feature``
Predecessor session: ``sessions/mcp-exploration/juice-shop/login-validation_session.md``

Only scenarios that are all of: High priority, ``@automatable``, NOT
``@needs-clarification``, NOT ``Do Not Automate`` are implemented here.
That selects LV-204, LV-203, LV-208, LV-209, LV-210, LV-211.

Skipped (deliberately):
* LV-201, LV-202, LV-205, LV-206 — ``@needs-clarification``.
* LV-207 — ``Do Not Automate`` (pending Q6).
* LV-212, LV-213, LV-214 — Medium priority; deferred per skill rules.
"""

from __future__ import annotations

import re

import pytest
from playwright.sync_api import Page, expect

from framework.models.login_credential import LoginCredential
from framework.pages.juice_shop.login_page import LoginPage


# --- LV-204 -----------------------------------------------------------------


@pytest.mark.ui
@pytest.mark.smoke
@pytest.mark.login
def test_lv_204_initial_state_is_empty_and_not_submittable(
    juice_shop_login_page: LoginPage,
) -> None:
    """LV-204 — Login page initial state is empty and not submittable.

    Source: specs/bdd/markdown/login_validation.md#scenario-login-page-initial-state-is-empty-and-not-submittable
    Scenario ID: LV-204
    """
    # Arrange / Act
    juice_shop_login_page.open()

    # Assert
    expect(juice_shop_login_page.email_input).to_have_value("")
    expect(juice_shop_login_page.password_input).to_have_value("")
    expect(juice_shop_login_page.login_button).to_be_disabled()
    expect(juice_shop_login_page.mat_errors).to_have_count(0)


# --- LV-203 -----------------------------------------------------------------


@pytest.mark.ui
@pytest.mark.negative
@pytest.mark.login
@pytest.mark.parametrize(
    ("field_locator_name", "expected_message"),
    [
        ("email_input", "Please provide an email address."),
        ("password_input", "Please provide a password."),
    ],
    ids=["email", "password"],
)
def test_lv_203_required_field_error_appears_after_blur(
    juice_shop_login_page: LoginPage,
    field_locator_name: str,
    expected_message: str,
) -> None:
    """LV-203 — Required-field error appears after blurring an empty field.

    Source: specs/bdd/markdown/login_validation.md#scenario-required-field-error-appears-after-blurring-an-empty-field
    Scenario ID: LV-203 (Scenario Outline)
    """
    # Arrange
    juice_shop_login_page.open()
    field = getattr(juice_shop_login_page, field_locator_name)

    # Act — focus the empty field, then blur it via Tab.
    field.focus()
    juice_shop_login_page.blur_active_field()

    # Assert — the expected mat-error appears (auto-waited).
    expect(juice_shop_login_page.mat_errors.filter(has_text=expected_message)).to_be_visible()


# --- LV-208 -----------------------------------------------------------------


@pytest.mark.ui
@pytest.mark.negative
@pytest.mark.login
def test_lv_208_failed_login_shows_generic_error(
    juice_shop_login_page: LoginPage,
    juice_shop_unregistered_credential: LoginCredential,
    juice_shop_login_data: dict,
) -> None:
    """LV-208 — Failed login displays a generic, user-enumeration-safe error.

    Source: specs/bdd/markdown/login_validation.md#scenario-failed-login-displays-a-generic-user-enumeration-safe-error
    Scenario ID: LV-208
    """
    # Arrange
    juice_shop_login_page.open()
    juice_shop_login_page.fill_email(juice_shop_unregistered_credential.email)
    juice_shop_login_page.fill_password(juice_shop_unregistered_credential.password)
    expected_message = juice_shop_login_data["generic_auth_failure"]

    # Act
    juice_shop_login_page.submit()

    # Assert — generic message present in the server-rejection banner.
    # NOTE: server-side rejection renders as <div class="error">, not as a
    # <mat-error>. See LoginPage.server_error_banner.
    error = juice_shop_login_page.server_error_banner
    expect(error).to_have_text(expected_message)
    error_text = error.inner_text()
    assert "user" not in error_text.lower(), (
        f"Auth-failure message leaks user-vs-password distinction: {error_text!r}"
    )


# --- LV-209 -----------------------------------------------------------------


@pytest.mark.ui
@pytest.mark.negative
@pytest.mark.login
def test_lv_209_failed_login_keeps_user_on_login_page(
    juice_shop_login_page: LoginPage,
    juice_shop_unregistered_credential: LoginCredential,
) -> None:
    """LV-209 — Failed login keeps the user on the login page.

    Source: specs/bdd/markdown/login_validation.md#scenario-failed-login-keeps-the-user-on-the-login-page
    Scenario ID: LV-209
    """
    # Arrange
    juice_shop_login_page.open()
    juice_shop_login_page.fill_email(juice_shop_unregistered_credential.email)
    juice_shop_login_page.fill_password(juice_shop_unregistered_credential.password)

    # Act
    juice_shop_login_page.submit()

    # Assert — wait for the server-error banner before reading URL so the
    # assertion races neither against the submit nor against an auto-waiting
    # expect.
    expect(juice_shop_login_page.server_error_banner).to_be_visible()
    assert juice_shop_login_page.page.url.endswith("#/login"), (
        f"Expected URL ending with #/login, got {juice_shop_login_page.page.url!r}"
    )
    expect(juice_shop_login_page.login_button).to_be_enabled()


# --- LV-210 -----------------------------------------------------------------


@pytest.mark.ui
@pytest.mark.api
@pytest.mark.negative
@pytest.mark.login
def test_lv_210_failed_login_posts_to_auth_endpoint_once_with_401(
    page: Page,
    juice_shop_login_page: LoginPage,
    juice_shop_unregistered_credential: LoginCredential,
) -> None:
    """LV-210 — Failed login posts to the auth endpoint exactly once and receives 401.

    Source: specs/bdd/markdown/login_validation.md#scenario-failed-login-posts-to-the-auth-endpoint-exactly-once-and-receives-401
    Scenario ID: LV-210
    """
    # Arrange — install a network listener BEFORE navigating, then open.
    login_requests: list[dict] = []

    def _record(response):
        if response.request.method == "POST" and response.url.endswith("/rest/user/login"):
            login_requests.append({"url": response.url, "status": response.status})

    page.on("response", _record)

    juice_shop_login_page.open()
    juice_shop_login_page.fill_email(juice_shop_unregistered_credential.email)
    juice_shop_login_page.fill_password(juice_shop_unregistered_credential.password)

    # Act
    with page.expect_response(
        lambda r: r.request.method == "POST" and r.url.endswith("/rest/user/login")
    ) as response_info:
        juice_shop_login_page.submit()
    response = response_info.value

    # Assert
    assert response.status == 401, (
        f"Expected 401 from /rest/user/login, got {response.status}"
    )
    assert len(login_requests) == 1, (
        f"Expected exactly one POST /rest/user/login, got {len(login_requests)}: {login_requests!r}"
    )


# --- LV-211 -----------------------------------------------------------------


@pytest.mark.ui
@pytest.mark.login
def test_lv_211_password_visibility_toggle_flips_input_type_and_label(
    juice_shop_login_page: LoginPage,
) -> None:
    """LV-211 — Password visibility toggle flips input type and accessible label.

    Source: specs/bdd/markdown/login_validation.md#scenario-password-visibility-toggle-flips-input-type-and-accessible-label
    Scenario ID: LV-211
    """
    # Arrange — a non-empty password value lets us verify the value is
    # preserved across both toggles. The literal `a` is the same single
    # character used elsewhere in the spec; it is not a credential.
    juice_shop_login_page.open()
    juice_shop_login_page.fill_password("a")
    expect(juice_shop_login_page.password_input).to_have_attribute("type", "password")
    expect(juice_shop_login_page.password_visibility_toggle).to_have_attribute(
        "aria-label", "Button to display the password"
    )

    # Act 1 — reveal.
    juice_shop_login_page.toggle_password_visibility()

    # Assert 1
    expect(juice_shop_login_page.password_input).to_have_attribute("type", "text")
    expect(juice_shop_login_page.password_visibility_toggle).to_have_attribute(
        "aria-label", "Button to hide the password"
    )
    expect(juice_shop_login_page.password_input).to_have_value("a")

    # Act 2 — hide again.
    juice_shop_login_page.toggle_password_visibility()

    # Assert 2
    expect(juice_shop_login_page.password_input).to_have_attribute("type", "password")
    expect(juice_shop_login_page.password_visibility_toggle).to_have_attribute(
        "aria-label", "Button to display the password"
    )
    expect(juice_shop_login_page.password_input).to_have_value("a")
