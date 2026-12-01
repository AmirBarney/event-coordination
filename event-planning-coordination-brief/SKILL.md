---
name: event-planning-coordination-brief
description: Retrieve disclosed event sources, preserve evidence and uncertainty, compare supported planning options, and produce consistent review-only event drafts with linked stage snapshots.
---

# Event Planning Coordination Brief

Use this skill for an event plan whose attendance, vendor quotes, venue information, programme, or approvals may change.

## Operating rules

- Use only source routes disclosed by the stakeholder or supplied as approved configuration. Never guess a private URL or substitute an undisclosed local copy.
- Preserve every retrieval attempt with its actual retrieval state, URL or route, observation time, locator, version metadata, content hash when available, and local evidence reference when permitted.
- Keep source facts, assumptions, unresolved items, planned actions, approvals, and observed completion separate.
- Treat missing, conflicting, stale, duplicated, renamed, invalid, or inaccessible values as unresolved. Never convert them to zero, approval, availability, or feasibility.
- Keep private attendee medical and contact details out of general artifacts.
- Produce drafts only. Never book, pay, invite, publish, commit vendors, write to production calendars, or bypass human approval.
- On a material change, retain the prior run under `deliverables/history/<run_id>/`, create a new run and nine new snapshots, and reconsider all affected artifacts.

## Workflow

1. Read the interview export and the supplied source manifest.
2. Capture every disclosed source and preserve permitted extracts or failed attempts.
3. Build constraints, preferences, assumptions, unknowns, conflicts, headcount basis, schedule dependencies, budget basis, and accessibility limits.
4. Generate only options supported by the captured sources. A missing vendor register produces an unresolved option category, not an invented vendor.
5. Test capacity, timing, cost, availability, accessibility, safety, and approval conditions.
6. Recommend an option only when its evidence supports the decision; otherwise defer and state the exact resolution owner.
7. Write the comparison, plan, calendar, and communications as internally consistent drafts.
8. Write nine linked snapshots. From stage 02 onward, each predecessor must contain the immediately previous snapshot ID, path, and SHA-256.
9. Hash and validate every final artifact after writing. Stage 09 must record the exact paths, hashes, and validation results.

## Command

From the repository root:

```sh
python3 event-planning-coordination-brief/scripts/run.py
```

Optional arguments include `--run-id`, `--created-at`, and `--source-manifest`. Runtime and setup details are in `references/runtime.md`. The implementation uses Python's standard library only.

## Outputs

The command writes the nine required snapshots under `deliverables/snapshots/`, permitted evidence under `deliverables/snapshots/evidence/`, and the four review drafts under `deliverables/`. A result may be `complete`, `partial`, `blocked`, or `failed`; the status must reflect the evidence actually available.
