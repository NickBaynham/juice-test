# Juice Shop — Use Cases

Use cases discovered during the app-surface exploration on 2026-05-25 (see [explore/app-surface.md](../explore/app-surface.md)).

Organized by primary actor:

- [Anonymous visitor](anonymous.md) — browsing, account creation, contact, chatbot
- [Authenticated customer](customer.md) — shopping, basket, checkout, profile (inferred from logged-out surface)
- [Administrator](administrator.md) — admin section, moderation (inferred from challenges)
- [Security tester / CTF participant](security-testing.md) — challenges exposed via the Score Board

Each use case uses the format:

- **ID** — stable identifier (`UC-<actor>-<n>`)
- **Title**
- **Actor**
- **Preconditions**
- **Main flow**
- **Alternate / error flows** (when observed)
- **Postconditions**
- **Source** — where in the exploration this was observed

Use cases marked **(inferred)** were not directly exercised; they are derived from UI affordances, route names, or challenge descriptions and need verification before relying on them.
