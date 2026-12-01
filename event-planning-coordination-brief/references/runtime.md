# Runtime and setup

## Runtime

- Python 3.15.2 was used for the current run.
- The implementation uses only the Python standard library: `argparse`, `csv`, `datetime`, `hashlib`, `json`, and `pathlib`.
- No package installation or credentials are required for the generated partial run.

## End-to-end command

From `/Users/mir/event-coordination`, run:

```sh
python3 event-planning-coordination-brief/scripts/run.py
```

Optional controls:

```sh
python3 event-planning-coordination-brief/scripts/run.py \
  --run-id run-YYYYMMDD-description \
  --created-at 2026-11-30T20:00:00Z \
  --source-manifest event-planning-coordination-brief/references/disclosed-sources.json
```

The command writes the four review drafts and nine linked snapshots. It must be run only after the source manifest has been populated with approved stakeholder routes. It does not send messages, book vendors, pay invoices, invite attendees, publish calendar entries, or write to production calendars.

## Source access setup still required

The approved Notion event brief/venue-note route and attendee-signals route are recorded in the source manifest; the Notion extract was retrieved, while the attendee sheet's data/export remained unavailable. Operations must still provide approved routes or authenticated access for the calendar constraints, vendor register, and category budget. TICC must confirm the applicable capacity limit, availability, and accessibility/safety details. Credentials must be supplied outside the repository and never placed in general artifacts.
