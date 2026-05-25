# Use Cases — Administrator

Admin functionality was not directly observed during the logged-out walkthrough; the entire admin surface is inferred from Score Board challenge descriptions and the route name `/#/administration` referenced by challenges. All entries are **(inferred)**.

---

## UC-ADMIN-1 — Access the administration section — **(inferred)**

- **Actor:** Administrator
- **Preconditions:** Logged in with admin privileges.
- **Main flow:**
  1. Admin navigates to the administration section (route around `/#/administration`).
  2. Sees admin dashboards and management tooling.
- **Postconditions:** Admin actions available.
- **Source:** Score Board challenge "Access the administration section of the store."

---

## UC-ADMIN-2 — Moderate customer feedback — **(inferred)**

- **Actor:** Administrator
- **Preconditions:** On the admin section.
- **Main flow:** Admin lists customer feedback entries and deletes inappropriate ones.
- **Postconditions:** Feedback removed.
- **Source:** Score Board challenge "Get rid of all 5-star customer feedback" implies a feedback-moderation UI.

---

## UC-ADMIN-3 — Manage user accounts — **(inferred)**

- **Actor:** Administrator
- **Preconditions:** On the admin section.
- **Main flow:** Admin views user list, can disable or delete accounts.
- **Postconditions:** User accounts modified.
- **Source:** Standard admin pattern; Score Board challenge "Log in with Chris' erased user account" implies accounts can be erased.

---

## UC-ADMIN-4 — Manage product catalog — **(inferred)**

- **Actor:** Administrator
- **Preconditions:** On the admin section.
- **Main flow:** Admin creates, edits, or removes products and reviews.
- **Postconditions:** Catalog updated.
- **Source:** Standard pattern; implied by the moderation challenges.

---

## UC-ADMIN-5 — Issue / revoke coupons — **(inferred)**

- **Actor:** Administrator
- **Preconditions:** On the admin section.
- **Main flow:** Admin generates coupon codes with discount % and expiration.
- **Postconditions:** Coupons available to customers.
- **Source:** Cryptographic-issues coupon challenges imply a legitimate coupon-issuing system.
