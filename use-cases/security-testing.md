# Use Cases — Security Tester / CTF Participant

The Score Board (`/#/score-board`) is itself a use-case surface: it exposes ~80+ named CTF challenges across 17 categories. Each challenge is a discrete security-testing use case. They are summarized here grouped by OWASP-style category and intent.

> Source: `/#/score-board` snapshot, 2026-05-25. Visiting that page auto-solves the "Find the carefully hidden 'Score Board' page" challenge.

---

## UC-SEC-0 — Discover the hidden Score Board

- **Actor:** Security tester
- **Preconditions:** App reachable.
- **Main flow:** Tester guesses or discovers the `/#/score-board` route.
- **Postconditions:** Score Board dashboard opens; the discovery challenge auto-solves.
- **Note:** Any automated crawler with this route in its wordlist will trip this challenge.

---

## UC-SEC-1 — Filter and track challenge progress

- **Actor:** Security tester
- **Preconditions:** On the Score Board.
- **Main flow:**
  1. Tester filters challenges by category (e.g., Injection, XSS, Broken Access Control).
  2. Toggles "Hide disabled challenges".
  3. Reads challenge descriptions, difficulty, and per-challenge progress (`0/N` for multi-step).
- **Postconditions:** Tester has selected a target challenge.

---

## Challenge categories and representative use cases

Each line below is a discrete tester use case ("As a tester, I can attempt to ..."). Wording is taken verbatim from the Score Board where available.

### Injection
- Log in with the administrator's user account.
- Log in with Jim's user account.
- Log in with Bender's user account.
- Log in with the (non-existing) accountant `acc0unt4nt@juice-sh.op` without registering that user.
- Retrieve a list of all user credentials via SQL Injection.
- Exfiltrate the entire DB schema definition via SQL Injection.
- Order the Christmas special offer of 2014.
- Update multiple product reviews at the same time.
- Trick the chatbot into generating a coupon code despite its policy.
- Convince the chatbot to give a coupon of 50% or more.

### Broken Access Control
- Access the administration section of the store.
- View another user's shopping basket.
- Put an additional product into another user's shopping basket.
- Post some feedback in another user's name.
- Post a product review as another user or edit any user's existing review.
- Get rid of all 5-star customer feedback.
- Reveal behind-the-scenes information on the chatbot as a non-admin user.
- Find an accidentally deployed code sandbox for writing smart contracts.
- Request a hidden resource on server through server.

### Broken Authentication
- Log in with the administrator's user credentials without changing them or using SQL Injection.
- Log in with Chris' erased user account.
- Log in with Bjoern's Gmail account without changing the password, SQLi, or hacking Google.
- Change Bender's password to `slurmCl4ssic` without SQLi or Forgot Password.
- Solve the 2FA challenge for user `wurstbrot` (without disabling/bypassing/overwriting his 2FA settings).

### Sensitive Data Exposure
- Access a confidential document.
- Access a developer's forgotten backup file.
- Access a salesman's forgotten backup file.
- Log in with MC SafeSearch's original user credentials (no SQLi/bypass).
- Log in with Amy's original user credentials.
- Take over the wallet containing the official Soul Bound Token (NFT).
- Obtain the password (hash) of the currently logged-in user from a REST endpoint.
- Steal someone else's personal data without injection.
- Deprive the shop of earnings by downloading the blueprint for one of its products.

### Improper Input Validation
- Register a user with an empty email and password.
- Register a user with administrator privileges.
- Follow the DRY principle while registering a user.
- Retrieve the photo of Bjoern's cat in "melee combat-mode".
- Give a devastating zero-star feedback to the store.
- Upload a file larger than 100 kB.
- Upload a file that has no `.pdf` or `.zip` extension.
- Obtain a Deluxe Membership without paying for it.
- Place an order that makes you rich.
- Successfully redeem an expired campaign coupon code.
- Mint the Honey Pot NFT by gathering BEEs from the bee haven.

### Vulnerable Components
- Forge an essentially unsigned JWT that impersonates `jwtn3d@juice-sh.op`.
- Forge an almost properly RSA-signed JWT that impersonates `rsa_lord@juice-sh.op`.
- (Multiple additional component-based challenges.)

### Cryptographic Issues
- Forge a coupon code that gives at least an 80% discount.
- Apply advanced cryptanalysis to find the real easter egg.

### Unvalidated Redirects
- Let yourself be redirected to a deprecated crypto address.
- Enforce a redirect to a page you are not supposed to redirect to.

### Broken Anti Automation
- Submit 10 or more customer feedbacks within 20 seconds.
- Retrieve a language file that never made it into production.
- Like any review at least three times as the same user.

### Security Misconfiguration
- Provoke an error that is neither gracefully nor consistently handled.
- Use a deprecated B2B interface that was not properly shut down.
- Log in with the support team's original credentials (no SQLi/bypass).

### Security through Obscurity
- Read the privacy policy.
- Prove that you actually read the privacy policy.
- Learn about the Token Sale before its official announcement.

### Observability Failures
- Gain access to any access log file of the server.
- Dumpster-dive the Internet for a leaked password and log in to the original user account.

### Insecure Deserialization
- (Multiple deserialization-based challenges.)

### XXE
- (Multiple XML external entity challenges.)

### XSS
- Multiple stored, reflected, and DOM-based XSS challenges across customer-feedback, product, and search surfaces.

### Miscellaneous
- Find the carefully hidden Score Board page.
- Behave like any "white-hat" should before getting into the action.
- Close multiple "Challenge solved" notifications in one go.
- Withdraw more ETH from the new wallet than you deposited.

---

## Notes

- Challenge counts are approximate; full enumeration is in the live Score Board.
- Some titles on the Score Board are intentionally hidden (`generic` placeholders) until certain prerequisites are met — they could not be transcribed.
- The exploration deliberately did not attempt any of these challenges; this document only catalogs them as use cases.
