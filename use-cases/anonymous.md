# Use Cases — Anonymous Visitor

Use cases available without logging in. All observed directly during exploration unless marked **(inferred)**.

---

## UC-ANON-1 — Browse product catalog

- **Actor:** Anonymous visitor
- **Preconditions:** App reachable at `/#/`.
- **Main flow:**
  1. Visitor lands on `/#/`.
  2. Dismisses cookie banner ("Me want it!") and welcome dialog.
  3. Sees the "All Products" grid (15 products per page, 46 total).
  4. Uses the paginator to move between pages or changes "Items per page".
- **Postconditions:** Visitor has seen product names, prices, and "Only 1 left" badges where applicable.
- **Source:** Home page `/#/` (snapshot 2026-05-25).

---

## UC-ANON-2 — View product detail

- **Actor:** Anonymous visitor
- **Preconditions:** On the product catalog.
- **Main flow:**
  1. Visitor clicks a product card (e.g., Apple Juice).
  2. A modal dialog opens with image, name, short description, and price.
  3. Visitor expands the **Reviews (N)** section to read existing reviews.
  4. Visitor closes the dialog.
- **Postconditions:** Visitor has read product detail and reviews; basket unchanged.
- **Source:** Product detail dialog observed on Apple Juice (1.99¤, "The all-time classic.", 2 reviews).

---

## UC-ANON-3 — Search products

- **Actor:** Anonymous visitor
- **Preconditions:** On any page (search box lives in the top bar).
- **Main flow:**
  1. Visitor clicks the search icon to expand the search input.
  2. Types a query.
  3. Catalog filters to matching products.
  4. Closes search with the close button to return to full catalog.
- **Postconditions:** Catalog reflects search query.
- **Source:** Top bar — search button, textbox, close-search button.
- **Note:** Search input behavior not directly exercised; flow inferred from controls.

---

## UC-ANON-4 — Switch language

- **Actor:** Anonymous visitor
- **Preconditions:** Any page.
- **Main flow:**
  1. Visitor opens the language menu (top bar, label "EN").
  2. Selects a different language.
  3. UI strings re-render in the chosen language.
- **Postconditions:** Locale preference applied for the session.
- **Source:** Top-bar language button. **(inferred)** — list of locales not enumerated.

---

## UC-ANON-5 — Register a new account

- **Actor:** Anonymous visitor
- **Preconditions:** On `/#/register` (reachable from login page or `Account` menu).
- **Main flow:**
  1. Visitor enters Email.
  2. Enters Password (5–40 chars) and Repeat Password.
  3. Selects a Security Question from the dropdown and provides an Answer.
  4. Clicks **Register**.
  5. App creates the account and redirects to `/#/login`.
- **Alternate flows:**
  - Visitor toggles **Show password advice** for hints.
  - Validation prevents submit until all required fields and the password rules are satisfied (Register button disabled).
- **Postconditions:** New account exists; visitor can log in.
- **Source:** `/#/register` form fields and validation messages.
- **Important:** Security Question is permanent ("This cannot be changed later!").

---

## UC-ANON-6 — Log in with email and password

- **Actor:** Anonymous visitor with an existing account
- **Preconditions:** On `/#/login`.
- **Main flow:**
  1. Visitor enters Email and Password.
  2. Optionally enables **Remember me**.
  3. Clicks **Log in**.
  4. Session starts; visitor is redirected (typically to home).
- **Alternate flows:**
  - Toggle password visibility with the eye icon.
  - On failure: stays on login page (specific error message not observed).
- **Postconditions:** Authenticated session established.
- **Source:** `/#/login` form.

---

## UC-ANON-7 — Log in with Google (OAuth)

- **Actor:** Anonymous visitor with a Google account
- **Preconditions:** On `/#/login`.
- **Main flow:**
  1. Visitor clicks **Log in with Google**.
  2. OAuth redirect occurs.
  3. On return, session is established.
- **Postconditions:** Authenticated session.
- **Source:** `/#/login` — "Log in with Google" button. **(inferred)** — OAuth flow not exercised.

---

## UC-ANON-8 — Recover a forgotten password

- **Actor:** Anonymous visitor
- **Preconditions:** On `/#/login` → clicks "Forgot your password?".
- **Main flow:**
  1. Visitor lands on `/#/forgot-password`.
  2. Provides identifying information (likely email + security-question answer).
  3. Sets a new password.
- **Postconditions:** Account password reset.
- **Source:** Link from `/#/login`. **(inferred)** — page contents not directly walked.

---

## UC-ANON-9 — Submit customer feedback

- **Actor:** Anonymous visitor
- **Preconditions:** On `/#/contact`.
- **Main flow:**
  1. Visitor opens **Customer Feedback** from the sidenav.
  2. Fills out feedback fields (comment, star rating, captcha).
  3. Submits.
- **Postconditions:** Feedback recorded; visible on Photo Wall / About page testimonials.
- **Source:** Sidenav entry "Customer Feedback" → `/#/contact`. **(inferred)** — form contents not yet captured.

---

## UC-ANON-10 — Chat with the AI assistant

- **Actor:** Anonymous visitor
- **Preconditions:** On `/#/chatbot` (sidenav entry "AI Chat", flagged **Improved**).
- **Main flow:**
  1. Visitor opens the chatbot.
  2. Sends a natural-language message.
  3. Receives a bot response (possibly with offers/coupons).
- **Postconditions:** Conversation logged.
- **Source:** Sidenav entry. **(inferred)** — chatbot UI not yet exercised.
- **Note:** Several CTF challenges target this chatbot (coupon-policy bypass, internal-info disclosure).

---

## UC-ANON-11 — View "About Us" and Photo Wall

- **Actor:** Anonymous visitor
- **Preconditions:** Sidenav open.
- **Main flow:**
  1. Visitor selects **About Us** (`/#/about`) — reads company info and customer testimonials.
  2. Visitor selects **Photo Wall** (`/#/photo-wall`) — browses user-posted photos.
- **Postconditions:** None (read-only).
- **Source:** Sidenav entries. **(inferred)** — pages not yet walked.

---

## UC-ANON-12 — Launch the beginners tutorial

- **Actor:** Anonymous visitor (new user)
- **Preconditions:** Welcome dialog open, or sidenav "Help getting started".
- **Main flow:**
  1. Visitor clicks the school icon / "Help getting started".
  2. App starts a guided tour of key UI elements.
- **Postconditions:** Tutorial completes or is dismissed.
- **Source:** Welcome dialog school-icon button; sidenav "Help getting started".

---

## UC-ANON-13 — View the empty basket

- **Actor:** Anonymous visitor
- **Preconditions:** Navigate to `/#/basket` directly.
- **Main flow:**
  1. App shows "Your Basket (anonymous)".
  2. Items table is empty; Total Price 0¤; Checkout disabled.
  3. Footer line: "You will gain 0 Bonus Points from this order!"
- **Postconditions:** None.
- **Source:** `/#/basket` while logged out.
- **Note:** Catalog cards expose **Add to Basket** buttons; behavior when logged out was not directly exercised (typically prompts login).
