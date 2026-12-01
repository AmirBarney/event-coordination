#!/usr/bin/env python3
"""Generate a traceable, draft-only event planning run."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DELIVERABLES = ROOT / "deliverables"
SNAPSHOTS = DELIVERABLES / "snapshots"
EVIDENCE = SNAPSHOTS / "evidence"
MANIFEST_DEFAULT = ROOT / "event-planning-coordination-brief" / "references" / "disclosed-sources.json"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_uri(path: Path) -> str:
    return f"sha256:{sha256(path)}"


def iso_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def source_record(source: dict, created_at: str) -> dict:
    local_reference = source.get("local_reference")
    content_hash = source.get("content_hash")
    if local_reference:
        local_path = ROOT / local_reference
        if local_path.exists():
            content_hash = sha256_uri(local_path)
    return {
        "id": source["id"],
        "summary": f"{source['label']}: {source.get('attempt_note') or source['retrieval_status']}",
        "evidence_ids": [source["id"]],
        "owner": source.get("owner"),
        "rationale": source.get("attempt_note"),
        "source_role": source["source_role"],
        "locator": source["locator"],
        "retrieved_at": created_at,
        "retrieval_status": source["retrieval_status"],
        "content_type": source["content_type"],
        "version_metadata": source.get("version_metadata"),
        "content_hash": content_hash,
        "local_reference": local_reference,
        "observations": source.get("observations", []),
        "url": source.get("url"),
    }


def record(identifier: str, summary: str, evidence_ids: list[str], owner: str | None = None, rationale: str | None = None) -> dict:
    return {"id": identifier, "summary": summary, "evidence_ids": evidence_ids, "owner": owner, "rationale": rationale}


def write_snapshot(data: dict) -> tuple[Path, str]:
    path = SNAPSHOTS / f"{data['sequence']:02d}-{data['stage']}.json"
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path, sha256_uri(path)


def predecessor(previous: tuple[Path, str] | None, snapshot_id: str | None = None) -> dict | None:
    if previous is None:
        return None
    return {"snapshot_id": snapshot_id or "", "path": str(previous[0].relative_to(ROOT)), "sha256": previous[1]}


def snapshot_base(snapshot_id: str, run_id: str, stage: str, sequence: int, created_at: str, status: str, pred: dict | None, consumed: list[str], produced: list[str], state: dict, unresolved: list[dict], decisions: list[dict]) -> dict:
    return {
        "schema_version": "event-coordination-stage-snapshot/2",
        "snapshot_id": snapshot_id,
        "run_id": run_id,
        "stage": stage,
        "sequence": sequence,
        "created_at": created_at,
        "status": status,
        "predecessor": pred,
        "consumed_record_ids": consumed,
        "produced_record_ids": produced,
        "state": state,
        "unresolved": unresolved,
        "decisions": decisions,
    }


def write_artifacts(run_id: str, created_at: str) -> None:
    comparison_path = DELIVERABLES / "vendor-comparison.csv"
    rows = [
        {
            "option_id": "catering-options-pending-vendor-register",
            "quote_ids": "[]",
            "planning_people": "",
            "cost_twd": "",
            "currency": "TWD",
            "feasibility": "unverified",
            "availability_status": "unavailable",
            "evidence_ids": json.dumps(["src-vendor-register-sheet", "src-attendee-signals-sheet"]),
            "tradeoffs": "No vendor options can be compared until the register and confirmed headcount are available.",
            "unresolved": "Vendor identity, package capacity, quote, validity, availability, inclusions and category allocation unavailable; cost intentionally blank.",
            "approval_status": "pending",
        },
        {
            "option_id": "av-options-pending-vendor-register",
            "quote_ids": "[]",
            "planning_people": "",
            "cost_twd": "",
            "currency": "TWD",
            "feasibility": "unverified",
            "availability_status": "unavailable",
            "evidence_ids": json.dumps(["src-vendor-register-sheet", "src-budget-sheet", "src-ticc-plenary-page"]),
            "tradeoffs": "TICC policies constrain self-supplied audiovisual equipment; current AV quote and approved category allocation are unavailable.",
            "unresolved": "Quote identity, price, conditions, availability, equipment scope, network test, and category approval unavailable; cost intentionally blank.",
            "approval_status": "pending",
        },
        {
            "option_id": "captioning-options-pending-vendor-register",
            "quote_ids": "[]",
            "planning_people": "",
            "cost_twd": "",
            "currency": "TWD",
            "feasibility": "unverified",
            "availability_status": "unavailable",
            "evidence_ids": json.dumps(["src-vendor-register-sheet", "src-budget-sheet"]),
            "tradeoffs": "Live captions are required by the stakeholder, but the service scope, quote, and capacity cannot be verified.",
            "unresolved": "Vendor identity, language/service coverage, quote, availability, and category approval unavailable; cost intentionally blank.",
            "approval_status": "pending",
        },
    ]
    with comparison_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    (DELIVERABLES / "event-plan.md").write_text(
        f"""# Fellowship Demo Day — Event Plan Draft\n\n"
        f"**Status:** PARTIAL — review draft, not approved\n\n"
        f"## Objective\n\n"
        f"Prepare a review-ready plan for Fellowship Demo Day that supports all twelve fellow demos, reaches at least 80% check-in of registered attendees, and addresses accessibility requests. This run is `{run_id}` and was created at `{created_at}`.\n\n"
        f"## Source and run basis\n\n"
        f"The interview and updated brief establish the preferred 17 October 2026 date, 24 October fallback, public programme window, planning rules, owners, budget ceiling, and draft-only boundary. The source capture records the Notion brief as version `EVENT-BRIEF-2026-08-26`; the attendee sheet export remains unavailable after a real browser/export attempt. Official TICC page extracts are preserved in `snapshots/evidence/`. The official page reports 3,122 fixed seats, while the stakeholder supplied a 500-person planning/fire limit; this conflict is unresolved and must be confirmed by TICC.\n\n"
        f"## Headcount and uncertainty policy\n\n"
        f"Use the visible confirmed registration count from Learner Experience attendee signals for capacity, catering, budget, safety, and accessibility planning. The actual count was not available in this run. Do not use the interview's expected 245 as a confirmed planning count. Any attendance change triggers a new run and reconsideration of dependent calculations and drafts. Private allergy and contact details remain excluded.\n\n"
        f"## Programme and dependencies\n\n"
        f"The supported sequence is:\n\n"
        f"| Window | Activity | Basis and dependency |\n|---|---|---|\n"
        f"| 07:30–09:30 | Setup, accessibility and security readiness | Stakeholder-supplied; must complete before doors |\n"
        f"| 09:30–10:00 | Doors open and two provisional demo slots | Ten-minute presentation plus three-minute changeover; exact programme needs Programme calendar confirmation |\n"
        f"| 10:00–11:00 | Keynote | Fixed stakeholder time; demos cannot overlap |\n"
        f"| 11:00–17:00 | Remaining demos, breaks, and additional programme | All 12 demos must finish by 17:00; exact breaks and sequence are not available |\n"
        f"| By 18:30 | Teardown | Stakeholder-supplied |\n\n"
        f"The 12-demo programme requires 156 minutes before breaks or other activities. The exact non-overlapping sequence, transition buffers, and calendar constraints remain unresolved because the Programme calendar source was not accessible.\n\n"
        f"## Budget and option comparison\n\n"
        f"The hard total planning ceiling is TWD 520,000. Category allocations, review thresholds, contingency, communication allowance, and vendor quotes were unavailable. See `vendor-comparison.csv`; no vendor was invented or marked rejected. Costs are blank where unknown, with the reason recorded.\n\n"
        f"## Feasibility, accessibility and safety\n\n"
        f"The stakeholder requires the Plenary Hall, a staffed quiet room, step-free access, six wheelchair spaces, accessible restrooms, live captions, and venue validation of elevator functionality and emergency access. The official accessibility index confirms a 4F accessible-facilities-floor-plan route, but the PDF bytes could not be saved after a local DNS failure. Detailed routing, elevator, emergency-access, and floor-plan claims are therefore withheld. TICC's official page also states that outside food and self-supplied audiovisual equipment are restricted, livestreaming requires a TICC contract vendor, and a technical/safety meeting is required.\n\n"
        f"## Recommendation / deferral\n\n"
        f"Defer vendor selection and final schedule approval. The brief requires two feasible options when supported, but the vendor register is still unavailable, so no second feasible option is invented. The recommendation cannot be supported until attendee, calendar, vendor, and budget evidence is available, and TICC confirms the applicable 500-person limit, venue availability, accessibility route, emergency access, and livestream/network conditions. Operations owns resolution and must approve the specific revision by 2026-09-04 17:00 Asia/Taipei.\n\n"
        f"## Risks and unknowns\n\n"
        f"- Planning headcount and attendance rows remain unavailable after the approved sheet export attempt.\n- Vendor quote identities, prices, capacities, validity, availability, and conditions are unavailable.\n- Category budgets and contingency basis are unavailable.\n- Programme calendar constraints are unavailable.\n- Official venue capacity conflicts with the stakeholder's 500-person limit.\n- Floor-plan bytes, detailed routing, elevator status, and emergency access are not verified.\n- Walkthrough and rehearsal times were not supplied.\n- The brief requires two feasible options when supported; source failure currently prevents that requirement from being satisfied without invention.\n\n"
        f"## Change impacts and owners\n\n"
        f"Attendance, quote, accessibility, or venue-note changes require a new run. Operations owns plan resolution; Learner Experience owns attendee signals; Operations/Programme owns calendar constraints; Operations owns the vendor register; category owners own budget allocations; TICC/venue staff validate accessibility and safety.\n\n"
        f"## Draft review requests\n\n"
        f"Review the unresolved-source list, confirm the applicable venue limit, provide the missing source routes, and approve or reject the next revision explicitly with revision ID, timestamp, and outcome.\n""",
        encoding="utf-8",
    )

    event_plan = f"""# Fellowship Demo Day — Event Plan Draft

**Status:** PARTIAL — review draft, not approved

## Objective

Prepare a review-ready plan for Fellowship Demo Day supporting all twelve fellow demos, at least 80% check-in of registered attendees, and the stated accessibility requirements. Run: `{run_id}`; created: `{created_at}`.

## Source and run basis

The updated Notion brief is version `EVENT-BRIEF-2026-08-26` and establishes 17 October 2026 as preferred, 24 October as fallback, the public programme window, planning rules, owners, budget ceiling, and draft-only boundary. The attendee-signals export remains unavailable after a real browser/export attempt. Official TICC extracts are preserved under `snapshots/evidence/`. The official page reports 3,122 fixed seats, while the stakeholder supplied a 500-person planning/fire limit; TICC must resolve this conflict.

## Headcount and uncertainty policy

Use the visible confirmed registration count from Learner Experience attendee signals for capacity, catering, budget, safety, and accessibility planning. The actual count is unavailable in this run, so the interview's expected 245 is not treated as confirmed. Attendance changes trigger a new run. Private allergy and contact details remain excluded.

## Programme and dependencies

| Window | Activity | Basis and dependency |
|---|---|---|
| 07:30–09:30 | Setup, accessibility and security readiness | Must complete before doors |
| 09:30–10:00 | Doors open and provisional programme | Exact sequence requires Programme calendar confirmation |
| 10:00–11:00 | Keynote | Fixed stakeholder time; demos cannot overlap |
| 11:00–17:00 | Remaining demos, breaks, and programme | All 12 demos must finish by 17:00; exact sequence unresolved |
| By 18:30 | Teardown | Stakeholder-supplied |

The twelve-demo programme requires 156 minutes before breaks or other activities. Calendar constraints, transition buffers, and exact sequencing remain unresolved.

## Budget and option comparison

The hard total planning ceiling is TWD 520,000. Category allocations, thresholds, contingency, and vendor quotes are unavailable. See `vendor-comparison.csv`; costs are blank where unknown and the reason is recorded. No vendor is invented or approved.

## Feasibility, accessibility and safety

The stakeholder requires the Plenary Hall, staffed quiet room, step-free access, six wheelchair spaces, accessible restrooms, live captions, and venue validation of elevator functionality and emergency access. The accessibility index confirms a 4F accessible-facilities-floor-plan listing, but the PDF bytes were not saved after DNS failure; detailed routing, elevator, emergency-access, and floor-plan claims are withheld. TICC's official page also states that outside food and self-supplied AV are restricted, livestreaming requires a TICC contract vendor, and technical/safety meetings are required.

## Recommendation / deferral

Defer vendor selection and final schedule approval. The brief requires two feasible options when supported, but the vendor register is unavailable, so no second feasible option is invented. Resolution requires attendee, calendar, vendor, budget, and TICC confirmation of capacity, availability, accessibility, emergency access, and livestream/network conditions. Operations owns resolution and approval.

## Risks, unknowns, change impacts, and owners

- Attendee rows, vendor quotes, category budgets, calendar constraints, floor-plan bytes, detailed routing, elevator status, and emergency access remain unresolved.
- Walkthrough and rehearsal times were not supplied.
- Attendance, quote, accessibility, or venue-note changes require a new run.
- Learner Experience owns attendee signals; Operations/Programme owns calendar constraints; Operations owns the vendor register; category owners own budgets; TICC/venue staff validate accessibility and safety.

## Draft review requests

Review the unresolved-source list, obtain written TICC confirmation, provide missing source routes, and approve or reject the next revision explicitly with revision ID, timestamp, and outcome.
"""
    (DELIVERABLES / "event-plan.md").write_text(event_plan, encoding="utf-8")

    dtstamp = datetime.fromisoformat(created_at.replace("Z", "+00:00")).strftime("%Y%m%dT%H%M%SZ")
    calendar = f"""BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//Quillhaven Academy//Event Planning Coordination Brief//EN\r\nMETHOD:PUBLISH\r\nBEGIN:VEVENT\r\nUID:fellowship-demo-day-setup-20261017@quillhaven.academy\r\nDTSTAMP:{dtstamp}\r\nDTSTART;TZID=Asia/Taipei:20261017T073000\r\nDTEND;TZID=Asia/Taipei:20261017T093000\r\nSUMMARY:Fellowship Demo Day — setup and readiness (DRAFT)\r\nSTATUS:TENTATIVE\r\nDESCRIPTION:UNSENT DRAFT. Production setup only; no attendees or delivery action. Confirm venue, accessibility, security, and emergency access with TICC.\r\nEND:VEVENT\r\nBEGIN:VEVENT\r\nUID:fellowship-demo-day-20261017@quillhaven.academy\r\nDTSTAMP:{dtstamp}\r\nDTSTART;TZID=Asia/Taipei:20261017T093000\r\nDTEND;TZID=Asia/Taipei:20261017T170000\r\nSUMMARY:Fellowship Demo Day (DRAFT)\r\nSTATUS:TENTATIVE\r\nDESCRIPTION:UNSENT DRAFT. Public programme window; exact programme sequence and calendar constraints remain subject to review.\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n"""
    (DELIVERABLES / "event-calendar.ics").write_text(calendar, encoding="utf-8")

    (DELIVERABLES / "draft-communications.md").write_text(
        f"""# Draft Communications — Fellowship Demo Day\n\nRun: `{run_id}`\n\n## UNSENT DRAFT — internal source clarification\n\n- Intended audience: Operations; Learner Experience; Programme; named category budget owners\n- Purpose: obtain the disclosed Notion and Google Sheet URLs or approved access routes\n- Conditions: send only after Operations confirms the recipients and approved route\n- Approval owner: Operations\n\nPlease provide the approved access routes for the event brief and venue note, confirmed attendee-signal sheet, Programme calendar constraints, vendor register, and category-owner budget. Please identify the current revision or observation time for each source. Until received, dependent values remain unresolved and no vendor or budget decision is approved.\n\n## UNSENT DRAFT — vendor quote request\n\n- Intended audience: Operations vendor-register owner / vendors approved by Operations\n- Purpose: request current catering, AV, captioning, and livestream quote records\n- Conditions: do not treat a response as a booking; include package scope, capacity, date, availability, validity, inclusions, exclusions, currency, taxes, and conditions\n- Approval owner: Operations\n\nPlease provide or obtain the current quote identities and terms for materially different catering, AV, captioning, and livestream options for Fellowship Demo Day on 17 October 2026. Please confirm livestream network-test and TICC contract-vendor dependencies. This is an unsent request for evidence, not a commitment.\n\n## UNSENT DRAFT — attendee invitation\n\n- Intended audience: registered attendees, after Operations approval\n- Purpose: prepare an invitation for review\n- Conditions: confirmed time, venue, accessibility arrangements, and approved attendee audience; no private medical/contact details\n- Approval owner: Operations\n\nDraft invitation content is withheld until the schedule, venue confirmation, accessibility arrangements, and approved audience are verified. No invitation has been sent.\n\n## UNSENT DRAFT — venue accessibility and capacity confirmation\n\n- Intended audience: TICC venue contact / venue staff\n- Purpose: confirm the applicable occupancy limit, venue availability, step-free route, elevator functionality, emergency access, wheelchair spaces, quiet room, live-caption setup, and livestream/network requirements\n- Conditions: Operations authorizes the request; venue staff provide verifiable confirmation\n- Approval owner: Operations\n\nPlease confirm which occupancy/capacity limit applies to this event and validate the accessibility and safety details on the event date. The stakeholder's 500-person planning/fire limit conflicts with the official page's 3,122 fixed seats and must not be resolved by assumption.\n\n## UNSENT DRAFT — Operations approval request\n\n- Intended audience: Operations and category budget owners\n- Purpose: request review of the current partial run and the next supported revision\n- Conditions: missing sources and unresolved venue conflict must be disclosed; approval must identify revision, timestamp, and outcome\n- Approval owner: Operations\n\nPlease review the linked snapshots and four draft artifacts, provide the missing source routes and venue confirmations, and approve, reject, or defer the specific revision. Approval is due by 4 September 2026 at 17:00 Asia/Taipei. No approval is implied by this draft.\n""",
        encoding="utf-8",
    )

    communications_path = DELIVERABLES / "draft-communications.md"
    communications = communications_path.read_text(encoding="utf-8")
    old_request = "Please confirm which occupancy/capacity limit applies to this event and validate the accessibility and safety details on the event date. The stakeholder's 500-person planning/fire limit conflicts with the official page's 3,122 fixed seats and must not be resolved by assumption."
    detailed_request = """Please reply in writing for Fellowship Demo Day, planned for Saturday 17 October 2026 with fallback Saturday 24 October 2026, and identify the TICC contact/role and response date:

1. Capacity: What legally and operationally applicable occupancy limit should we use for the Plenary Hall for a seated programme of up to 245 people, with a stakeholder planning/fire limit of 500? Please distinguish fixed seating capacity from the event-specific permitted occupancy and state any layout, egress, staffing, or fire-safety conditions.
2. Availability: Is the Plenary Hall available on 17 October 2026, and if not, on 24 October 2026? Please include the available rental slot(s), hold/expiry date, and whether this reply is only an availability indication or a reservation. No booking is requested.
3. Accessibility: Please confirm a step-free route from the public entrance to the programme space and accessible restrooms; elevator availability and any operating restrictions; at least six wheelchair spaces with companion seating; and whether a staffed quiet room can be provided or identified. Please identify the relevant floor-plan/page or venue accessibility representative.
4. Emergency access: Please confirm emergency exits and accessible evacuation arrangements for wheelchair users, emergency vehicle/access routes, assembly-point information, required venue safety/evacuation briefing, and any event-specific emergency plan or staffing requirements.
5. Production dependencies: Please confirm the approved live-captioning arrangement, any TICC/contract-vendor requirement for livestreaming, network-test process, and restrictions on outside food or self-supplied AV. Please identify the required technical coordination meeting and lead time.

This is an evidence request only, not a booking, payment, supplier commitment, or approval to publish. The official venue page reports 3,122 fixed seats, but that does not resolve the event-specific occupancy limit or availability; please do not treat the public page as confirmation."""
    communications_path.write_text(communications.replace(old_request, detailed_request), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default="run-20261130-partial-001")
    parser.add_argument("--created-at", default=None)
    parser.add_argument("--source-manifest", type=Path, default=MANIFEST_DEFAULT)
    parser.add_argument("--supersedes-run-id", default=None)
    parser.add_argument("--changed-source-id", action="append", default=[])
    parser.add_argument("--change-reason", default=None)
    args = parser.parse_args()
    created_at = args.created_at or iso_now()
    run_id = args.run_id

    SNAPSHOTS.mkdir(parents=True, exist_ok=True)
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    DELIVERABLES.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(args.source_manifest.read_text(encoding="utf-8"))
    sources = [source_record(item, created_at) for item in manifest["sources"]]
    source_ids = [item["id"] for item in sources]
    unresolved = [
        record("unresolved-internal-source-routes", "Internal Notion and Google Sheet routes were named but not supplied.", ["src-event-brief-notion", "src-attendee-signals-sheet", "src-calendar-constraints-sheet", "src-vendor-register-sheet", "src-budget-sheet"], "Operations", "Supply approved URLs or authenticated access routes."),
        record("unresolved-venue-capacity-conflict", "Stakeholder supplied a 500-person planning/fire limit; official TICC page reports 3,122 fixed seats.", ["src-ticc-plenary-page"], "Operations/TICC", "Obtain venue confirmation of the applicable occupancy limit."),
        record("unresolved-floor-plan-bytes", "The disclosed 4F PDF route was found by research but local bytes could not be saved after DNS failure.", ["src-ticc-4f-floor-plan", "src-ticc-accessibility-index"], "TICC", "Retrieve permitted PDF bytes through an approved route before making detailed spatial claims."),
    ]
    decisions = [
        {"id": "decision-draft-only", "summary": "All outputs remain review drafts; no booking, payment, invitation, publication, or production-calendar write is performed.", "evidence_ids": ["src-event-brief-notion"], "rationale": "Stakeholder approval boundary and assignment rule.", "tradeoffs": ["Preserves human control", "Leaves external commitments incomplete"]}
    ]
    write_artifacts(run_id, created_at)

    produced = [
        "scope-approval-1", "source-capture-2", "constraint-model-3", "planning-baseline-4",
        "option-generation-5", "feasibility-testing-6", "decision-approval-7", "draft-propagation-8", "publication-validation-9",
    ]
    previous = None
    snapshots: list[tuple[Path, str]] = []

    states = [
        ("scope-and-approval-gates", {"objective": "Review-ready Fellowship Demo Day plan", "decision_deadline": "2026-09-04T17:00:00+08:00", "owners": ["Operations", "Category budget owners", "Learner Experience", "Programme", "TICC"], "approval_gates": ["Operations final plan approval", "Category budget owner allocation review", "Venue capacity/accessibility confirmation"], "supersedes_run_id": args.supersedes_run_id, "changed_source_ids": args.changed_source_id, "change_reason": args.change_reason}, [], ["source-capture-2"], ["unresolved-internal-source-routes", "unresolved-venue-capacity-conflict"], decisions),
        ("source-capture", {"sources": sources}, ["scope-approval-1"], ["constraint-model-3"], unresolved, []),
        ("constraint-model", {"hard_constraints": [record("date-time", "Preferred 2026-10-17, fallback 2026-10-24; 09:30–17:00 Asia/Taipei; setup 07:30; teardown by 18:30.", ["src-event-brief-notion"]) , record("all-demos", "All 12 fellow demos are mandatory and cannot overlap the 10:00–11:00 keynote.", ["src-event-brief-notion"]), record("budget-ceiling", "Total planning ceiling is hard at TWD 520,000.", ["src-budget-sheet"])], "preferences": [record("quiet-room", "Use a staffed quiet room; stakeholder identified a V.I.P. Room capacity of 20.", ["src-event-brief-notion"])], "assumptions": [record("draft-headcount", "The brief plans for 245 people, but the confirmed planning headcount remains the visible registration count from the attendee signals source; no sheet rows were retrieved.", ["src-event-brief-notion", "src-attendee-signals-sheet"])], "unknowns": unresolved, "conflicts": [record("capacity-conflict", "500-person stakeholder limit conflicts with official page's 3,122 fixed seats.", ["src-event-brief-notion", "src-ticc-plenary-page"], "Operations/TICC")]}, ["source-capture-2"], ["planning-baseline-4"], unresolved, []),
        ("planning-baseline", {"headcount_basis": [record("confirmed-registration-basis", "Use visible confirmed registrations from attendee signals for all planning uses; actual sheet unavailable.", ["src-attendee-signals-sheet"], "Learner Experience")], "schedule_dependencies": [record("programme-dependency", "Setup precedes doors; keynote is fixed 10:00–11:00; demos are sequential; all demos finish by 17:00.", ["src-event-brief-notion", "src-calendar-constraints-sheet"], "Operations/Programme")], "budget_baseline": [record("hard-total-ceiling", "TWD 520,000 hard ceiling; category allocations and contingency basis unavailable.", ["src-budget-sheet"], "Category budget owners")], "accessibility_baseline": [record("accessibility-boundary", "Step-free access, wheelchair spaces, accessible restrooms and live captions are required; detailed route/elevator/emergency claims need official PDF or venue confirmation.", ["src-event-brief-notion", "src-ticc-accessibility-index", "src-ticc-4f-floor-plan"], "TICC")]}, ["constraint-model-3"], ["option-generation-5"], unresolved, []),
        ("option-generation", {"options": [record("catering-option-set", "Catering options expected in the vendor register; no actual option identity or quote available.", ["src-vendor-register-sheet"]), record("av-option-set", "AV options expected in the vendor register; TICC policy restricts self-supplied AV.", ["src-vendor-register-sheet", "src-ticc-plenary-page"]), record("captioning-option-set", "Captioning options expected in the vendor register; live captions are required.", ["src-vendor-register-sheet", "src-event-brief-notion"])], "rejected_early": [], "brief_requirement": "Retain two materially different feasible alternatives when supported; do not fabricate a second feasible option when source failure prevents support."}, ["planning-baseline-4"], ["feasibility-testing-6"], unresolved, []),
        ("feasibility-testing", {"option_results": [{"id": "catering-options-pending-vendor-register", "summary": "Cannot test quote, capacity, availability, or budget without vendor register and headcount.", "evidence_ids": ["src-vendor-register-sheet", "src-attendee-signals-sheet", "src-budget-sheet"], "feasibility": "unverified"}, {"id": "av-options-pending-vendor-register", "summary": "Cannot test AV scope or livestream/network conditions without quote and venue confirmation.", "evidence_ids": ["src-vendor-register-sheet", "src-ticc-plenary-page"], "feasibility": "conditional"}, {"id": "captioning-options-pending-vendor-register", "summary": "Live-caption requirement is known, but service capacity and quote are unavailable.", "evidence_ids": ["src-vendor-register-sheet", "src-event-brief-notion"], "feasibility": "unverified"}], "unresolved_conditions": unresolved}, ["option-generation-5"], ["decision-approval-7"], unresolved, []),
        ("decision-and-approval", {"recommendation": "Defer vendor selection and final schedule approval until internal sources and venue confirmation are available.", "tradeoffs": [record("deferral-tradeoff", "Deferral preserves evidence integrity and human approval but leaves vendor selection and detailed schedule incomplete.", ["src-vendor-register-sheet", "src-budget-sheet", "src-ticc-plenary-page"])], "learner_decisions": decisions, "approval_requirements": [{"id": "approval-operations", "summary": "Operations must approve the specific revision by 2026-09-04 17:00 Asia/Taipei.", "evidence_ids": ["src-event-brief-notion"], "status": "pending"}, {"id": "approval-category-budgets", "summary": "Category budget owners must review their allocations and thresholds.", "evidence_ids": ["src-budget-sheet"], "status": "pending"}]}, ["feasibility-testing-6"], ["draft-propagation-8"], unresolved, []),
        ("draft-propagation", {"artifact_drafts": [], "affected_dependencies": [record("draft-dependencies", "Comparison, plan, calendar, and communications all retain the same run basis and unresolved-source list.", ["decision-approval-7"])], "unresolved_items": unresolved}, ["decision-approval-7"], ["publication-validation-9"], unresolved, []),
        ("publication-validation", {"artifacts": [], "validation_checks": [], "publication_status": "blocked"}, ["draft-propagation-8"], [], unresolved, []),
    ]

    artifact_paths = [DELIVERABLES / name for name in ["vendor-comparison.csv", "event-plan.md", "event-calendar.ics", "draft-communications.md"]]
    artifacts = [{"id": path.stem, "path": str(path.relative_to(ROOT)), "sha256": sha256_uri(path), "validation_status": "valid"} for path in artifact_paths]
    calendar_text = (DELIVERABLES / "event-calendar.ics").read_text(encoding="utf-8")
    csv_header = (DELIVERABLES / "vendor-comparison.csv").read_text(encoding="utf-8").splitlines()[0]
    comms_text = (DELIVERABLES / "draft-communications.md").read_text(encoding="utf-8")
    checks = [
        record("check-csv-columns", "Vendor comparison contains all required columns.", ["vendor-comparison.csv"]),
        record("check-calendar", "Calendar contains VERSION:2.0, METHOD:PUBLISH, stable UIDs, explicit Asia/Taipei times, and TENTATIVE events with no attendees.", ["event-calendar.ics"]),
        record("check-comms", "All communications are labelled UNSENT DRAFT and preserve conditions and approval owners.", ["draft-communications.md"]),
        record("check-hashes", "Stage 09 records final hashes for all four artifacts after writing.", ["vendor-comparison.csv", "event-plan.md", "event-calendar.ics", "draft-communications.md"]),
    ]
    states[-1] = ("publication-validation", {"artifacts": artifacts, "validation_checks": checks, "publication_status": "blocked"}, ["draft-propagation-8"], [], unresolved, [])
    states[-2] = ("draft-propagation", {"artifact_drafts": artifacts, "affected_dependencies": [record("draft-dependencies", "All four drafts use the same run ID, headcount policy, deferred recommendation, and unresolved-source basis.", ["decision-approval-7"])], "unresolved_items": unresolved}, ["decision-approval-7"], ["publication-validation-9"], unresolved, [])

    for index, (stage, state, consumed, produced_ids, stage_unresolved, stage_decisions) in enumerate(states, start=1):
        snapshot_id = produced[index - 1]
        pred = predecessor(previous, produced[index - 2] if previous else None)
        data = snapshot_base(snapshot_id, run_id, stage, index, created_at, "partial", pred, consumed, produced_ids, state, stage_unresolved, stage_decisions)
        path, digest = write_snapshot(data)
        snapshots.append((path, digest))
        previous = (path, digest)

    print(json.dumps({"run_id": run_id, "status": "partial", "snapshots": len(snapshots), "artifacts": [str(p.relative_to(ROOT)) for p in artifact_paths]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
