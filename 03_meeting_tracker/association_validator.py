"""Build conservative meeting action association candidates.

Source-line co-occurrence is a heuristic, not semantic proof.
No assignment is automatically approved.
"""

from copy import deepcopy

from source_evidence import validate_extraction_evidence


def _matching_records(records, entity_type, line_number):
    """Find entity records supported by the specified line."""

    return [
        record
        for record in records
        if record["entity"]["type"] == entity_type
        and any(
            match["line_number"] == line_number
            for match in record["evidence_matches"]
        )
    ]


def _unique_values(records):
    """Return distinct values without losing source records."""

    return list(dict.fromkeys(
        record["entity"]["text"]
        for record in records
    ))


def build_association_candidates(transcript, extraction):
    """Generate reviewable candidates from original evidence."""

    evidence = validate_extraction_evidence(
        transcript,
        extraction,
    )

    records = evidence["evidence_records"]

    actions = [
        record
        for record in records
        if record["entity"]["type"] == "action"
    ]

    candidates = []

    for index, action in enumerate(actions, start=1):

        reasons = set(action["review_reasons"])

        candidate = {
            "candidate_id": f"ACT-{index:03d}",
            "action": action["entity"]["text"],
            "owner": None,
            "due_date": None,
            "owner_options": [],
            "due_date_options": [],
            "source_line_number": None,
            "source_context": None,
            "action_evidence": deepcopy(
                action["evidence_matches"]
            ),
            "owner_evidence": [],
            "due_date_evidence": [],
            "association_status": "unresolved",
            "association_verified": False,
            "human_review_required": True,
            "approval_status": "pending_review",
        }

        if action["evidence_status"] == "unsupported":
            reasons.add("unsupported_action")

        elif action["evidence_status"] == "ambiguous":
            reasons.add("ambiguous_action_location")

        else:
            match = action["evidence_matches"][0]
            line = match["line_number"]

            candidate["source_line_number"] = line
            candidate["source_context"] = (
                match["source_context"]
            )

            owner_records = _matching_records(
                records, "owner", line
            )

            deadline_records = _matching_records(
                records, "due_date", line
            )

            owners = _unique_values(owner_records)
            deadlines = _unique_values(deadline_records)

            candidate["owner_options"] = owners
            candidate["due_date_options"] = deadlines

            candidate["owner_evidence"] = deepcopy(
                owner_records
            )

            candidate["due_date_evidence"] = deepcopy(
                deadline_records
            )

            if len(owners) == 1:
                candidate["owner"] = owners[0]
            elif not owners:
                reasons.add("owner_missing")
            else:
                reasons.add("owner_ambiguous")

            if len(deadlines) == 1:
                candidate["due_date"] = deadlines[0]
            elif not deadlines:
                reasons.add("due_date_missing")
            else:
                reasons.add("due_date_ambiguous")

            for record in (
                owner_records + deadline_records
            ):
                reasons.update(record["review_reasons"])

            if len(owners) == 1 and len(deadlines) == 1:
                candidate["association_status"] = (
                    "same_line_candidate"
                )

        reasons.add("semantic_relationship_unverified")

        candidate["review_reasons"] = sorted(reasons)

        candidates.append(candidate)

    unresolved = sum(
        item["association_status"] == "unresolved"
        for item in candidates
    )

    return {
        "source_sha256": evidence["source_sha256"],
        "candidate_count": len(candidates),
        "same_line_candidate_count": (
            len(candidates) - unresolved
        ),
        "unresolved_candidate_count": unresolved,
        "automatic_approvals": 0,
        "associations_verified": False,
        "human_review_required": True,
        "approval_status": "pending_review",
        "candidates": candidates,
        "evidence_report": evidence,
    }
