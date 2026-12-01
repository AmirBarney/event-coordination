# Findings & Decisions

## Requirements
- Build and execute an Agent Skills-compliant `event-planning-coordination-brief` skill.
- Produce nine linked snapshots plus `vendor-comparison.csv`, `event-plan.md`, `event-calendar.ics`, and `draft-communications.md`.
- Retrieve only the stakeholder-disclosed sources; preserve every attempted source and actual retrieval state.
- Do not book, pay, invite, publish, write to production calendars, expose secrets, or copy private attendee medical/contact details into general artifacts.
- Keep facts, assumptions, unresolved items, planned actions, approvals, and observed completion distinct.
- Use a new run ID, predecessor snapshot hashes, evidence IDs, and final artifact hashes.
- If internal sources are inaccessible, preserve the failed attempt and produce a supported partial/blocked result rather than inventing data.

## Research Findings
- Interview export: `interviews/project-c-event-coordination-20261201-0057.md`; metadata says exported 2026-11-30 19:57:23; participant-visible messages are complete through the closing response.
- Event: Fellowship Demo Day, TICC Plenary Hall, 2026-10-17, 09:30–17:00 Asia/Taipei; setup 07:30 and teardown by 18:30.
- Working headcount: visible confirmed registration count from Learner Experience attendee signals; actual Google Sheet URL/access route was not provided.
- Hard constraints: Plenary Hall, all 12 demos, keynote 10:00–11:00, no demo/keynote overlap, 500-person fire-code/room limit, total hard budget ceiling TWD 520,000, accessibility needs, October 17 date.
- Additional venue requirement: staffed quiet room, identified as V.I.P. Room with stated capacity 20.
- Accessibility/safety: step-free access, six wheelchair spaces, accessible restrooms, and live captions are required or stated; elevator functionality and emergency access require venue-staff verification. Spatial claims depend on official map/PDF evidence.
- Sources named but not locatable from the transcript: Operations Notion event brief and venue note; Learner Experience attendee-signals Google Sheet; Operations/Programme calendar-constraints Google Sheet; Operations vendor-register Google Sheet; category-owner budget Google Sheet.
- Official sources disclosed: TICC 4F floor plan PDF, TICC accessibility index, TICC Plenary Hall page. Video introduction was named but no URL was supplied.
- Vendor scope: compare catering packages, AV, and captioning; livestream costs remain conditional on network tests and venue confirmation. No option is officially rejected in the interview.
- Approval: Operations makes the final decision; category budget owners review allocations; Operations approval is required by 2026-09-04 17:00 Asia/Taipei. Approval must identify the specific revision, timestamp, and outcome.
- Calendar drafts: event day, accessibility walkthrough, rehearsal; setup belongs on production calendar but not public programme; no attendees or delivery actions; if times are unsupported, no entries are created.
- Change policy: attendance, vendor quotes, accessibility requirements, or venue notes trigger a new run and review of dependent calculations, schedules, decisions, approvals, and drafts. Prior evidence is retained; maps may be reused unless accessibility details change.
- Updated interview export `interviews/project-c-event-coordination-20261201-0114.md` disclosed approved routes for the Operations event brief/venue note and Learner Experience attendee signals.
- Notion event brief was retrieved in a browser. It has version `EVENT-BRIEF-2026-08-26`, preferred date 2026-10-17, fallback date 2026-10-24, planning basis 245 people, and an explicit requirement for two feasible options when supported. It also states that the fictional venue coordination record is not a real TICC quote, reservation, certification, or supplier permission.
- Attendee-signals Google Sheet shell was reachable by browser, but data requests returned 401 and the CSV export was aborted; no rows or headcount were copied or inferred.
- Previous run `run-20261130-partial-001` was retained under `deliverables/history/run-20261130-partial-001/` before the update. Current run is `run-20261201-partial-002` and remains partial.
- Official TICC page retrieval via research channel succeeded on 2026-11-30, but the local shell `curl` attempt failed with DNS error `Could not resolve host: www.ticc.com.tw`; the required PDF bytes are therefore not locally preserved.
- TICC official venue page reports 3,122 fixed seats, a 500Mbps+ internet line, rental slots, and a rule that livestreaming must use a TICC contract vendor. These are source observations and conflict with the stakeholder's 500-person planning/fire limit; preserve both and require venue confirmation before treating capacity as resolved.
- TICC accessibility index lists a 4F accessible facilities floor plan, but without local PDF bytes no detailed map-based routing claim will be made.

## Technical Decisions
| Decision | Rationale |
|----------|-----------|
| Produce a partial run if internal sources remain inaccessible | Requirements require actual retrieval states and forbid inventing attendee, quote, budget, or calendar facts. |
| Use Python standard library implementation first | The workflow needs CSV/JSON/ICS/hash/file validation and can avoid unverified dependency installation. |
| Use official TICC pages/PDF as venue evidence only | The stakeholder disclosed these routes; they do not substitute for internal planning sources. |
| Keep recommendation conditional/deferred until internal quote, budget, attendee, and calendar evidence is available | A hard budget comparison and availability decision cannot be supported from the interview alone. |

## Issues Encountered
| Issue | Resolution |
|-------|------------|
| `git diff --stat` invokes `xcode-select` and cannot run in this environment | Record the environment issue; use filesystem inspection and later validate with available Python tools. |
| Stakeholder named internal sources without URLs or credentials | Record unavailable/unverified source attempts; do not guess routes or substitute local copies. |
| Local DNS failed while downloading the disclosed TICC PDF | Preserve the failed local-byte attempt and withhold detailed spatial/accessibility claims dependent on the PDF. |
| Stakeholder 500-person limit conflicts with official page's 3,122 fixed seats | Keep both observations with separate evidence and require venue confirmation; do not choose silently. |
| Updated attendee source was reachable only as a sheet shell, not data | Preserve the browser/export failure and keep planning headcount unresolved. |

## Resources
-
