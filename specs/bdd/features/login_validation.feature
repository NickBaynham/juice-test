@login @validation
Feature: Login Validation
  An anonymous Juice Shop user can submit credentials only when both fields
  are populated, gets immediate feedback when a required field is empty, and
  sees a single user-enumeration-safe error when the backend rejects the
  submission. This feature locks the v20.0.0 observed behavior; intentional
  product changes should update the corresponding scenarios.

  Background:
    Given an anonymous user opens the login page

  @ui @smoke @login @automatable
  Scenario: Login page initial state is empty and not submittable
    When no interaction has occurred
    Then the Email field is empty
    And the Password field is empty
    And the Login button is disabled
    And no required-field error message is visible
    And no server error message is visible

  @ui @negative @login @automatable
  Scenario Outline: Required-field error appears after blurring an empty field
    Given both fields are empty
    When the user focuses the "<field>" field and blurs it without typing
    Then the error message "<message>" is displayed

    Examples:
      | field    | message                            |
      | Email    | Please provide an email address.   |
      | Password | Please provide a password.         |

  @ui @login @negative @needs-clarification @potential-defect
  Scenario Outline: Email field accepts any non-empty value as syntactically valid
    When the user types "<email_value>" into the Email field and blurs it
    Then the Email field is considered valid by the form
    And no email-format error message is displayed

    Examples:
      | email_value         |
      | @                   |
      | notanemail          |
      | tester@example.com  |

  @ui @login @negative @needs-clarification @potential-defect
  Scenario: Password field accepts a single-character value as syntactically valid
    Given the user has entered a syntactically valid email
    When the user types a single-character password
    Then the Password field is considered valid by the form
    And the Login button becomes enabled

  @ui @negative @login @security @automatable
  Scenario: Failed login displays a generic, user-enumeration-safe error
    Given the user has entered a syntactically valid email
    And the user has entered an arbitrary password
    When the user submits the login form with credentials that do not match any account
    Then the form displays the error message "Invalid email or password."
    And the error message does not single out which field was wrong

  @ui @negative @login @automatable
  Scenario: Failed login keeps the user on the login page
    Given the user has entered credentials that the backend will reject
    When the user submits the login form
    Then the browser remains on the login page
    And the Login button stays enabled so the user can retry

  @api @negative @login @automatable
  Scenario: Failed login posts to the auth endpoint exactly once and receives 401
    Given the user has entered credentials that the backend will reject
    When the user clicks the Login button once
    Then exactly one POST request is sent to the user-login endpoint
    And that request receives an HTTP 401 Unauthorized response

  @ui @login @a11y @automatable
  Scenario: Password visibility toggle flips input type and accessible label
    Given the user has entered a value into the Password field
    When the user clicks the password visibility toggle
    Then the password is shown in clear text
    And the toggle's accessible label describes the new action as "hide the password"
    And the entered password value is preserved
    When the user clicks the password visibility toggle again
    Then the password is masked again
    And the toggle's accessible label describes the new action as "display the password"
    And the entered password value is preserved

  @ui @login @automatable
  Scenario: Remember-me checkbox toggles on click
    Given the Remember-me checkbox is unchecked
    When the user clicks the Remember-me checkbox label
    Then the Remember-me checkbox becomes checked

  @ui @login @automatable
  Scenario: Login page exposes a Forgot-password link
    Then the "Forgot your password?" link points to the forgot-password route

  @ui @login @automatable
  Scenario: Login page exposes a Register link
    Then the "Not yet a customer?" link points to the register route

  @ui @a11y @login @potential-defect @needs-clarification
  Scenario Outline: Invalid login fields do not expose aria-invalid to assistive tech
    When the user focuses the "<field>" field and blurs it without typing
    Then the field is in an invalid state as observed by the form
    But the field does not expose aria-invalid="true" to assistive tech

    Examples:
      | field    |
      | Email    |
      | Password |

  @ui @login @needs-clarification @potential-defect
  Scenario: Email field is rendered as a generic text input
    Then the Email field is rendered as a generic text input rather than an email-typed input

  @ui @login @negative @potential-defect @needs-clarification @manual-review
  Scenario: Failed login produces an unhandled 401 console line
    Given the user has entered credentials that the backend will reject
    When the user submits the login form
    Then the browser console records an unhandled "Failed to load resource ... 401 (Unauthorized)" entry
