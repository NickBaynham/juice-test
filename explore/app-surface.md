# OWASP Juice Shop — App Surface Exploration

- **Target:** http://127.0.0.1:3000/#/
- **Version observed:** OWASP Juice Shop v20.0.0
- **Date:** 2026-05-25
- **Method:** Playwright-driven walkthrough (accessibility snapshots, no auth)

## Overlays on first load

- Cookie consent banner: "This website uses fruit cookies..." with a "Me want it!" dismiss button.
- Welcome dialog: explains Juice Shop is an OWASP training app; offers a beginners tutorial (school icon) and a Dismiss button.

## Persistent top bar

Present on every page:

- Hamburger button (opens sidenav)
- Logo + "OWASP Juice Shop" (back to home)
- Search box (collapses to icon)
- Account menu (`account_circle`)
- Basket button with item count badge
- Language selector (default EN)

## Sidenav (hamburger menu)

| Section | Entry | Route |
|---|---|---|
| Contact | Customer Feedback | `#/contact` |
| Contact | AI Chat (badge: "Improved") | `#/chatbot` |
| Company | About Us | `#/about` |
| Company | Photo Wall | `#/photo-wall` |
| — | Help getting started (tutorial launcher) | n/a |
| — | GitHub | external (`/redirect?to=github.com/juice-shop/juice-shop`) |

Footer: `OWASP Juice Shop v20.0.0`.

## Account menu (logged out)

Single item: **Login** → `#/login`.

## Home — product catalog (`#/`)

- Heading: "All Products"
- 46 products total, paginated 15 per page, page size selector
- Each product card: image, name, price (currency symbol `¤`), Add to Basket
- "Only 1 left" badge on limited items (e.g., *Best Juice Shop Salesman Artwork* 5000¤, *Juice Shop "Permafrost" 2020 Edition* 9999.99¤)
- Sample products on page 1: Apple Juice (1.99¤), Apple Pomace (0.89¤), Banana Juice (1.99¤), Basil Smoothie (2.99¤), Berry Juice (3.49¤), Bragă (2.49¤), Carrot Juice (2.99¤), Dragonfruit Juice (3.99¤), Eggfruit Juice (8.99¤), Elderflower Cordial (3.29¤), Fruit Press (89.99¤), Grape Juice (2.99¤), Green Smoothie (1.99¤)

### Product detail dialog

Triggered by clicking a product card:

- Image, name, short description, price
- Expandable Reviews section (e.g., Apple Juice shows "Reviews (2)")
- Close button

## Authentication

### Login (`#/login`)

- Email (required)
- Password (required) with show/hide toggle
- "Remember me" checkbox
- Forgot password link → `#/forgot-password`
- Submit (disabled until valid)
- "or"
- Log in with Google (OAuth)
- "Not yet a customer?" link → `#/register`

### Registration (`#/register`)

- Email (required)
- Password (required, 5–40 chars, with strength meter and char counter)
- Repeat Password (required, with char counter)
- Show password advice toggle
- Security Question dropdown (warning: "This cannot be changed later!")
- Answer (required)
- Register button (disabled until valid)
- Link to `#/login`

### Forgot password

Route exists at `#/forgot-password` (not fully explored).

## Basket (`#/basket`)

- Heading: "Your Basket (anonymous)" when logged out
- Empty items table
- Total Price: 0¤
- Checkout button (disabled while empty)
- "You will gain 0 Bonus Points from this order!"

## Score Board (`#/score-board`) — hidden CTF dashboard

Visiting this route auto-solves the challenge **"Find the carefully hidden 'Score Board' page."** (Miscellaneous).

### Category filters

All, Broken Access Control, XSS, Observability Failures, Improper Input Validation, Unvalidated Redirects, Vulnerable Components, Broken Authentication, Security through Obscurity, Insecure Deserialization, Broken Anti Automation, Injection, Sensitive Data Exposure, Security Misconfiguration, Cryptographic Issues, Miscellaneous, XXE

### Challenge cards

~80+ challenges. Each card shows: category, difficulty stars, description, and either a binary state or progress (`0/N` for multi-step). Sample challenges by category:

- **Injection:** Log in with the administrator's account; Log in with Jim's account; Log in with Bender's account; Retrieve all user credentials via SQLi; Exfiltrate the entire DB schema via SQLi; Order the 2014 Christmas special offer; Log in as non-existing accountant; Update multiple product reviews simultaneously; Trick chatbot into generating a coupon code; Convince chatbot to give 50%+ coupon.
- **Broken Access Control:** Access the admin section; View another user's basket; Add a product to another user's basket; Post feedback as another user; Edit any user's review; Find a deployed smart-contract sandbox; Get rid of all 5-star feedback; Reveal chatbot internals as non-admin; Request hidden server-side resource.
- **Broken Authentication:** Log in as admin without changing creds or SQLi; Log in with Chris' erased account; Log in with Bjoern's Gmail account; Change Bender's password to `slurmCl4ssic`; Solve 2FA challenge for `wurstbrot`.
- **Sensitive Data Exposure:** Access confidential document; Access developer's / salesman's forgotten backup; Take over the Soul Bound Token wallet; Obtain logged-in user's password hash via REST; Log in with MC SafeSearch's original creds; Log in with Amy's original creds; Steal personal data without injection; Deprive the shop by downloading a product blueprint.
- **XSS:** multiple stored / reflected / DOM XSS variants.
- **Improper Input Validation:** Zero-star feedback; Register with empty email/password; Register a user with admin privileges; Obtain Deluxe Membership for free; Upload file >100 kB; Upload non-pdf/zip file; Place an order that makes you rich; Mint the Honey Pot NFT.
- **Vulnerable Components:** Forge unsigned JWT for `jwtn3d@juice-sh.op`; Forge RSA-signed JWT for `rsa_lord@juice-sh.op`; plus other component-based challenges.
- **Cryptographic Issues:** Forge coupon code for 80%+ discount; advanced cryptanalysis for an easter egg.
- **Unvalidated Redirects:** Redirect to a deprecated crypto address; Force redirect to a forbidden page.
- **Broken Anti Automation:** Submit 10+ feedbacks within 20 s; Retrieve unpublished language file; Like any review 3+ times as same user.
- **Security Misconfiguration:** Provoke an inconsistent error; Use deprecated B2B interface; Log in with support team's original creds.
- **Security through Obscurity:** Prove you read the privacy policy; Learn about Token Sale pre-announcement.
- **Observability Failures:** Access server log files; Dumpster-dive for a leaked password.
- **Insecure Deserialization:** Multiple deserialization challenges.
- **XXE:** XML external entity challenges.
- **Miscellaneous:** Behave like a white-hat first; Close multiple solved-challenge notifications at once; Withdraw more ETH than deposited; Read the privacy policy.

## Discovered routes

- `#/` — product catalog
- `#/login`
- `#/register`
- `#/forgot-password`
- `#/basket`
- `#/contact`
- `#/chatbot`
- `#/about`
- `#/photo-wall`
- `#/score-board`
- External redirect helper: `/redirect?to=...`

## Notable behaviors / side effects

- Just visiting `#/score-board` is itself a tracked challenge solution — any automated scan/crawl will trigger it.
- Product currency uses the generic `¤` symbol.
- "AI Chat" feature is highlighted as recently improved — possible LLM-prompt-injection surface (`Trick chatbot into generating a coupon code`, `Convince chatbot to give 50%+ coupon`, `Reveal chatbot internals`).
- The app is single-page (Angular hash routing — `#/...`).

## Not yet explored

- Customer Feedback form (`#/contact`)
- AI Chatbot (`#/chatbot`)
- About / Photo Wall pages
- Authenticated flows (post-login account menu, profile, orders, addresses, payment)
- REST/API surface (`/api`, `/rest`, `/api-docs` if present)
- Admin section
- Forgot-password flow
