# Use Cases — Authenticated Customer

Use cases available to a logged-in customer. These were not directly exercised during the exploration walkthrough; they are inferred from UI affordances (top bar, basket route, "gain Bonus Points" line) and from Score Board challenge descriptions that reference these features. Each is marked **(inferred)**.

---

## UC-CUST-1 — Add a product to the basket — **(inferred)**

- **Actor:** Customer
- **Preconditions:** Logged in; on the product catalog or product detail.
- **Main flow:**
  1. Customer clicks **Add to Basket** on a product card.
  2. Basket badge in the top bar increments.
  3. A confirmation appears.
- **Postconditions:** Item added to the active basket.
- **Source:** **Add to Basket** button on every product card; basket badge in top bar.

---

## UC-CUST-2 — View and edit the basket — **(inferred)**

- **Actor:** Customer
- **Preconditions:** Logged in.
- **Main flow:**
  1. Customer opens `/#/basket` from the cart icon.
  2. Sees the line items (product, quantity, line price).
  3. Adjusts quantities or removes items.
  4. Reviews the running Total Price and projected Bonus Points.
- **Postconditions:** Basket reflects edits.
- **Source:** `/#/basket` empty-state structure (table, Total Price, bonus-points line, Checkout button).

---

## UC-CUST-3 — Redeem a coupon code — **(inferred)**

- **Actor:** Customer
- **Preconditions:** On the basket page with at least one item.
- **Main flow:**
  1. Customer enters a coupon code.
  2. App validates and applies the discount.
- **Postconditions:** Total price reduced; coupon marked redeemed.
- **Source:** Score Board challenges reference coupon redemption ("Forge a coupon code that gives you a discount of at least 80%", "Successfully redeem an expired campaign coupon code", "Trick the chatbot into generating a coupon code"). The basket UI almost certainly hosts the redemption field.

---

## UC-CUST-4 — Check out and place an order — **(inferred)**

- **Actor:** Customer
- **Preconditions:** Basket has items; Checkout button enabled.
- **Main flow:**
  1. Customer clicks **Checkout**.
  2. Selects or adds a delivery address.
  3. Selects or adds a payment method (card / wallet).
  4. Reviews order summary.
  5. Confirms order.
- **Postconditions:** Order placed; Bonus Points credited; order appears in order history.
- **Source:** `/#/basket` Checkout button; Score Board challenge "Place an order that makes you rich" implies a full checkout flow.

---

## UC-CUST-5 — Manage delivery addresses — **(inferred)**

- **Actor:** Customer
- **Preconditions:** Logged in.
- **Main flow:** Customer adds, edits, or deletes saved delivery addresses from the account/profile area.
- **Postconditions:** Address book updated.
- **Source:** Standard checkout pattern; implied by the checkout step above.

---

## UC-CUST-6 — Manage payment methods / wallet — **(inferred)**

- **Actor:** Customer
- **Preconditions:** Logged in.
- **Main flow:** Customer adds a card or tops up a wallet balance, then uses it at checkout.
- **Postconditions:** Payment method saved; wallet balance updated.
- **Source:** Score Board challenge "Withdraw more ETH from the new wallet than you deposited" indicates a wallet/ETH feature.

---

## UC-CUST-7 — View order history and order detail — **(inferred)**

- **Actor:** Customer
- **Preconditions:** Logged in; has at least one past order.
- **Main flow:** Customer opens order history from the account menu, selects an order, views items and status.
- **Postconditions:** None (read-only).
- **Source:** Standard e-commerce pattern; implied by checkout.

---

## UC-CUST-8 — Track and spend Bonus Points — **(inferred)**

- **Actor:** Customer
- **Preconditions:** Logged in; has accumulated bonus points from prior orders.
- **Main flow:** Bonus Points are accrued at checkout and applied to future orders.
- **Postconditions:** Bonus Point balance updated.
- **Source:** Basket footer line "You will gain 0 Bonus Points from this order!".

---

## UC-CUST-9 — Write a product review — **(inferred)**

- **Actor:** Customer
- **Preconditions:** Logged in; viewing a product detail dialog.
- **Main flow:**
  1. Customer expands the **Reviews** section.
  2. Submits a review (text + optional rating).
- **Postconditions:** Review attached to the product.
- **Source:** Product detail Reviews section; Score Board challenges "Give a devastating zero-star feedback", "Post a product review as another user or edit any user's existing review".

---

## UC-CUST-10 — Submit identified customer feedback — **(inferred)**

- **Actor:** Customer
- **Preconditions:** Logged in.
- **Main flow:** Customer submits feedback at `/#/contact` (form pre-fills with their account email).
- **Postconditions:** Feedback tied to their user; may appear publicly.
- **Source:** Sidenav "Customer Feedback".

---

## UC-CUST-11 — Change account password — **(inferred)**

- **Actor:** Customer
- **Preconditions:** Logged in.
- **Main flow:** Customer opens a privacy/security page, enters current and new password, submits.
- **Postconditions:** Password updated.
- **Source:** Score Board challenge "Change Bender's password into slurmCl4ssic without using SQL Injection or Forgot Password" — implies a password-change form exists.

---

## UC-CUST-12 — Enable two-factor authentication — **(inferred)**

- **Actor:** Customer
- **Preconditions:** Logged in.
- **Main flow:** Customer enables 2FA, scans a TOTP QR code, confirms with a one-time code.
- **Postconditions:** Subsequent logins require a 2FA code.
- **Source:** Score Board challenge "Solve the 2FA challenge for user 'wurstbrot'" — confirms a 2FA feature exists.

---

## UC-CUST-13 — Upload a profile / complaint attachment — **(inferred)**

- **Actor:** Customer
- **Preconditions:** Logged in; on a page that accepts file uploads (likely a complaint or proof-of-purchase form).
- **Main flow:** Customer selects a file (PDF or ZIP per validation) and uploads it.
- **Postconditions:** File stored against the account/order.
- **Source:** Score Board challenges "Upload a file larger than 100 kB" and "Upload a file that has no .pdf or .zip extension" indicate file upload with size + extension limits.

---

## UC-CUST-14 — Post a photo to the Photo Wall — **(inferred)**

- **Actor:** Customer
- **Preconditions:** Logged in; on `/#/photo-wall`.
- **Main flow:** Customer attaches a photo + caption and posts it.
- **Postconditions:** Photo visible on the Photo Wall.
- **Source:** Sidenav "Photo Wall".

---

## UC-CUST-15 — Use the AI chatbot as an identified user — **(inferred)**

- **Actor:** Customer
- **Preconditions:** Logged in; on `/#/chatbot`.
- **Main flow:** Customer chats; bot may offer personalized coupons or help.
- **Postconditions:** Conversation associated with the user.
- **Source:** Chatbot route; Score Board challenges referencing chatbot manipulation.

---

## UC-CUST-16 — Purchase / hold a Deluxe Membership — **(inferred)**

- **Actor:** Customer
- **Preconditions:** Logged in.
- **Main flow:** Customer purchases a Deluxe Membership upgrade.
- **Postconditions:** Account flagged as Deluxe, unlocking additional features.
- **Source:** Score Board challenge "Obtain a Deluxe Membership without paying for it."
