@catalog @search
Feature: Anonymous Product Browsing
  An anonymous Juice Shop user discovers the product catalog through
  pagination, items-per-page selection, product detail dialogs, and header
  search. This feature locks the v20.0.0 observed behavior so navigation,
  modal, search, and paginator regressions are caught.

  Background:
    Given an anonymous user opens the Juice Shop landing page

  @ui @smoke @catalog @automatable
  Scenario: Anonymous catalog initial state
    Then the heading reads "All Products"
    And 15 product cards are rendered
    And the paginator status reads "1 – 15 of 46"
    And the Previous-page navigation control is disabled
    And the Next-page navigation control is enabled

  @ui @catalog @automatable
  Scenario: Next page advances paginator and content
    Given the user is on page 1 of the catalog
    When the user clicks the Next-page control
    Then the paginator status reads "16 – 30 of 46"
    And 15 different product cards are rendered

  @ui @catalog @automatable
  Scenario: Last page disables Next and shows the remainder
    When the user advances pages until the final page
    Then the paginator status reads "46 – 46 of 46"
    And exactly 1 product card is rendered
    And the Next-page navigation control is disabled

  @ui @catalog @automatable
  Scenario: Previous page reverses the paginator
    Given the user is on a page N of the catalog where N is greater than 1
    When the user clicks the Previous-page control
    Then the paginator status reflects page N minus 1

  @ui @catalog @automatable
  Scenario: Items-per-page options are 15, 30, 45, 60
    When the user opens the items-per-page combobox
    Then the combobox lists exactly four options in this order: 15, 30, 45, 60

  @ui @catalog @needs-clarification @potential-defect
  Scenario Outline: Items-per-page change preserves leading visible item index
    Given the user is viewing the paginator window "<starting_window>" at size <starting_size>
    When the user changes the items-per-page to <new_size>
    Then the new paginator window is "<expected_window>"

    Examples:
      | starting_window  | starting_size | new_size | expected_window  |
      | 31 – 45 of 46    | 15            | 30       | 31 – 46 of 46    |

  @ui @catalog @product-detail @automatable
  Scenario: Product card click opens a modal, not a route
    When the user clicks a product card's "Click for more information" affordance
    Then a Material dialog overlay is present
    And the URL is unchanged from the catalog URL

  @ui @product-detail @automatable
  Scenario: Product detail dialog content for a known product
    Given the user has opened the "Apple Juice (1000ml)" product detail dialog
    Then the dialog contains a top-level heading "Apple Juice (1000ml)"
    And the dialog contains the price string "1.99¤"
    And the dialog contains an expandable "Reviews (2)" button
    And the dialog contains a "Close Dialog" button

  @ui @product-detail @automatable
  Scenario: Closing the product detail dialog
    Given the user has a product detail dialog open
    When the user clicks the "Close Dialog" button
    Then no Material dialog overlay is present
    And the catalog product grid is visible again

  @ui @search @automatable
  Scenario: Header search routes and renders results
    When the user opens header search and submits the query "apple"
    Then the URL is "#/search?q=apple"
    And the heading reads "Search Results - apple"
    And the paginator status reads "1 – 3 of 3"

  @ui @search @needs-clarification @potential-defect @automatable
  Scenario: Search applies substring matching
    Given the seed dataset is in place
    When the user searches for "apple"
    Then the result set contains "Apple Juice (1000ml)"
    And the result set contains "Apple Pomace"
    And the result set contains "Pineapple Juice (1000ml)"

  @ui @search @needs-clarification @potential-defect @automatable
  Scenario: Close search preserves the active query
    Given the user has performed a search for "apple" and is on "#/search?q=apple"
    When the user clicks the header "Close search" button
    Then the URL is unchanged
    And the result set is unchanged

  @ui @navigation @needs-clarification @potential-defect @automatable
  Scenario: Brand "Back to homepage" lands on /search and resets page size
    Given the user is on "#/search?q=apple" with page size 30
    When the user clicks the header brand "Back to homepage" button
    Then the URL becomes "#/search"
    And the heading reads "All Products"
    And the paginator status reads "1 – 15 of 46"

  @ui @catalog @automatable
  Scenario: Catalog has no client-side sort or filter UI
    When the user inspects the main content region
    Then the only combobox inside the main content region is the paginator's items-per-page selector
    And no control labelled or aria-labelled with "sort" or "filter" is present

  @ui @catalog @automatable
  Scenario Outline: Inventory badges render correctly for known seed anchors
    Then the product "<product>" exposes the inventory badge "<badge>"

    Examples:
      | product                                              | badge        |
      | Best Juice Shop Salesman Artwork                     | Only 1 left  |
      | Melon Bike (Comeback-Product 2018 Edition)           | Only 3 left  |
      | OWASP Juice Shop "King of the Hill" Facemask         | Sold Out     |

  @ui @product-detail @potential-defect @needs-clarification @manual-review
  Scenario: Triple fetch on opening a product detail dialog
    When the user opens the "Apple Juice (1000ml)" product detail dialog
    Then three identical GET requests are sent to the product reviews endpoint

  @ui @catalog @navigation @needs-clarification @exploratory-follow-up
  Scenario: Catalog state is preserved across same-route navigation
    Given the user has advanced to page 3 of the catalog
    When the user navigates to the catalog route again
    Then the paginator remains on page 3
