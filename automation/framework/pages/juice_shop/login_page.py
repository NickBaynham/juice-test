"""LoginPage — OWASP Juice Shop login screen.

Source spec: ``specs/bdd/markdown/login_validation.md``.

Locator decisions and source traceability live in:
``automation/reports/automation/login_validation_suite_implementation_report.md``.

Locator strategy notes:
* The Juice Shop login form uses Angular Material. Form controls expose
  stable ids (``#email``, ``#password``, ``#loginButton``); the password
  visibility toggle exposes its state via aria-label flipping between
  "Button to display the password" and "Button to hide the password".
* Inline validation errors render as ``<mat-error>`` elements; the server
  rejection ("Invalid email or password.") also surfaces as a ``mat-error``.
* The form's "disabled" state on the submit button uses the DOM
  ``disabled`` property (in contrast with the paginator nav buttons,
  which use ``aria-disabled``).
"""

from __future__ import annotations

from playwright.sync_api import Locator

from framework.pages.base_page import BasePage


class LoginPage(BasePage):
    URL_PATH = "/#/login"

    # --- Locators ---------------------------------------------------------

    @property
    def email_input(self) -> Locator:
        # ID is stable in Juice Shop v20; matching the field by id is the
        # cleanest cut even though get_by_label("Email") also works.
        return self.page.locator("#email")

    @property
    def password_input(self) -> Locator:
        return self.page.locator("#password")

    @property
    def login_button(self) -> Locator:
        return self.page.locator("#loginButton")

    @property
    def password_visibility_toggle(self) -> Locator:
        # Two-state button: aria-label flips between "Button to display the
        # password" and "Button to hide the password" depending on the
        # current input type. Match by visible attribute pattern.
        return self.page.locator(
            'button[aria-label="Button to display the password"], '
            'button[aria-label="Button to hide the password"]'
        )

    @property
    def mat_errors(self) -> Locator:
        # Inline field errors (the "Please provide an ..." messages on blur)
        # render as <mat-error>. Tests filter by visible text.
        return self.page.locator("mat-error")

    @property
    def server_error_banner(self) -> Locator:
        # The post-submit server rejection ("Invalid email or password.")
        # renders as <div class="error"> inside the Login card — NOT as a
        # <mat-error>. This corrects a locator observation in the predecessor
        # MCP session report that conflated the two error surfaces.
        return self.page.locator("div.error")

    @property
    def forgot_password_link(self) -> Locator:
        return self.page.get_by_role("link", name="Forgot your password?")

    @property
    def register_link(self) -> Locator:
        return self.page.get_by_role("link", name="Not yet a customer?")

    # --- Actions ---------------------------------------------------------

    def fill_email(self, value: str) -> None:
        self.email_input.fill(value)

    def fill_password(self, value: str) -> None:
        self.password_input.fill(value)

    def blur_active_field(self) -> None:
        """Move focus off the currently focused input via Tab."""
        self.page.keyboard.press("Tab")

    def submit(self) -> None:
        self.login_button.click()

    def toggle_password_visibility(self) -> None:
        self.password_visibility_toggle.click()
