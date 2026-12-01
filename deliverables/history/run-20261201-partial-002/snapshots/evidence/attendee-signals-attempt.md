# Retrieval attempt: Attendee Signals Google Sheet

- Disclosed route: https://docs.google.com/spreadsheets/d/1IXAEAFsZM6Q9IZZ_9pGqbFQ7l2ikr-oThqrEKudHwIU
- Retrieved through browser: 2026-12-01T01:15–01:16Z.
- Browser observation: document title was `Project C — Attendee Signals - Google Sheets`; the shell displayed the `Attendee Signals` tab and a view-only mode.
- Access observation: the page displayed an “Anyone with the link can access. No sign-in required.” banner, but data requests returned HTTP 401.
- Export attempt: `.../export?format=csv&gid=0`; download started but the browser request was aborted and no CSV bytes were saved.

Result: `unavailable`. No attendee rows, confirmed headcount, or personal information is claimed from this attempt. The working headcount rule remains “visible confirmed registrations” once the source is retrievable.
