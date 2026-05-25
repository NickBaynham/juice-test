@checkout @auth
Feature: Checkout Workflow
  An authenticated Juice Shop customer carries their basket through a
  four-step checkout pipeline (address, delivery, payment, review) and
  places an order that the backend records and the basket clears. This
  feature locks v20.0.0 observed behavior, including a handful of pinned
  display and accessibility quirks.

  Background:
    Given an anonymous user opens the login page
    And the user submits the seed credentials for bender

  @ui @smoke @auth @checkout @automatable
  Scenario: Successful login redirects to /search and surfaces basket badge
    Then the login request returns HTTP 200
    And a JWT is stored in browser local storage under the key "token"
    And the URL becomes "#/search"
    And the header basket badge reads "4"

  @ui @checkout @basket @automatable
  Scenario: Basket page route, owner heading, and contents table
    Given the user has a non-empty seeded basket
    When the user clicks the shopping cart button in the header
    Then the URL becomes "#/basket"
    And the heading text includes the authenticated email
    And the basket contents table contains one row per product
    And the basket badge in the header equals the row count

  @ui @checkout @basket @needs-clarification @potential-defect
  Scenario: Basket total renders an unrounded floating-point sum
    Given the user is on the basket page with bender's pre-seeded basket
    Then the Total Price string contains the literal substring "5058.46"

  @ui @checkout @address @automatable
  Scenario: Address selection enables Continue
    Given the user has clicked Checkout and is on "#/address/select"
    When the user clicks the radio for a saved address
    Then the Continue button becomes enabled

  @ui @a11y @checkout @address @navigation @needs-clarification @potential-defect
  Scenario: Address Continue aria-label is wrong but navigates to delivery-method
    Given the user is on "#/address/select" with a selected address
    Then the Continue button's accessible name is "Proceed to payment selection"
    When the user clicks the Continue button
    Then the URL becomes "#/delivery-method"

  @ui @checkout @delivery @automatable
  Scenario: Delivery options expose three speeds with prices and durations
    Given the user is on "#/delivery-method"
    Then the delivery options table contains exactly three rows in this order:
      | option              | price  | duration |
      | One Day Delivery    | 0.99¤  | 1 Days   |
      | Fast Delivery       | 0.50¤  | 3 Days   |
      | Standard Delivery   | 0.00¤  | 5 Days   |

  @ui @a11y @checkout @delivery @navigation @needs-clarification @potential-defect
  Scenario: Delivery Continue aria-label is wrong but navigates to payment
    Given the user is on "#/delivery-method" with Standard Delivery selected
    Then the Continue button's accessible name is "Proceed to delivery method selection"
    When the user clicks the Continue button
    Then the URL becomes "#/payment/shop"

  @ui @checkout @payment @automatable
  Scenario: Payment screen exposes saved card, wallet section, and three expanders
    Given the user is on "#/payment/shop"
    Then exactly one saved-card row is present with identifier "************6208", cardholder "Bender", and expiry "2/2081"
    And a Wallet section is present with the current balance and a Pay button displaying the order total
    And three expanders are present labelled "Add new card", "Add a coupon", and "Other payment options"

  @ui @a11y @checkout @payment @automatable
  Scenario: Payment Continue aria-label is correct
    Given the user is on "#/payment/shop" with a saved-card radio selected
    Then the Continue button's accessible name is "Proceed to review"

  @ui @checkout @review @automatable
  Scenario: Order summary review screen contents
    Given the user has completed address, delivery, and payment selection
    When the user lands on "#/order-summary"
    Then an Address panel matches the chosen address
    And a Payment Method panel contains the substring "Card ending in 6208"
    And the Order Summary sub-table contains exactly four rows in this order:
      | row          | currency_value |
      | Items        | 5058.47¤       |
      | Delivery     | 0.00¤          |
      | Promotion    | 0.00¤          |
      | Total Price  | 5058.47¤       |
    And a primary action button is present to submit the order

  @ui @checkout @review @needs-clarification @potential-defect
  Scenario: Order summary payment method shows stray quote
    Given the user is on "#/order-summary"
    Then the Payment Method panel contains the literal substring "Card Holder\" Bender"

  @ui @api @checkout @order-placement @automatable
  Scenario: Order placement returns 200 and navigates to completion
    Given the user is on "#/order-summary" ready to commit
    When the user clicks the "Place your order and pay" button
    Then exactly one POST request is sent to the basket checkout endpoint
    And that request returns HTTP 200
    And the URL becomes "#/order-completion/<hex>-<hex>"

  @ui @checkout @order-placement @automatable
  Scenario: Post-order basket badge is zero
    Given the user has just placed an order
    When the user is on the order-completion page
    Then the header basket badge reads "0"

  @ui @checkout @order-placement @automatable
  Scenario: Order completion page contains a Track Orders link with matching id
    Given the user is on "#/order-completion/<order-id>"
    Then the Track Orders link's href ends with "?id=<order-id>"
    And the <order-id> in the href equals the path segment in the current URL

  @ui @checkout @order-placement @needs-clarification @potential-defect
  Scenario: Order completion line total has mixed decimal precision
    Given the user has just placed an order including "Best Juice Shop Salesman Artwork"
    Then that product's unit price cell displays exactly "5000¤"
    And its line total cell displays exactly "5000.00¤"

  @ui @checkout @order-placement @privacy @needs-clarification @potential-defect @manual-review
  Scenario: Tweet share intent embeds the full product list
    Given the user is on the order-completion page
    Then the Tweet share link's href contains URL-encoded text including every purchased product name

  @api @performance @checkout @needs-clarification @potential-defect @manual-review
  Scenario: Whoami endpoint is called multiple times per checkout flow
    Given the user starts a single end-to-end checkout flow
    When the flow runs to completion
    Then at least five GET requests are issued to "/rest/user/whoami"

  @ui @a11y @checkout @payment @needs-clarification @potential-defect
  Scenario: Collapsed Add-new-card expander leaks options into the accessibility tree
    Given the user is on "#/payment/shop"
    And the "Add new card" expander is collapsed
    Then the accessibility tree contains option elements for months "1" through "12"
    And the accessibility tree contains option elements for years "2080" through "2099"

  @ui @auth @navigation @needs-clarification
  Scenario: Post-login redirect target is /search
    When the login succeeds
    Then the URL becomes "#/search"

  @security @idor @manual-review
  Scenario: Order ID is reachable via track-order endpoint
    Given an order has been placed
    When a request is made to GET "/rest/track-order/<order-id>" without an additional ownership re-check
    Then the request returns HTTP 200 with the order details
