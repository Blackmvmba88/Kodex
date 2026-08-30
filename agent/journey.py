from __future__ import annotations

"""Kodex journey engine.

A journey packet runs the non-mutating BlackMamba command loop in one
structured artifact:

    guide -> lab -> course -> portfolio -> showcase -> review-gate

It does not scan repositories, call providers, write files, run checks,
commit, push, open PRs, publish, upload, or perform external actions.
"""

from typing import Any

from agent.course import build_course_module
from agent.guide import build_guide
from agent.lab import build_lab_packet
from agent.portfolio import build_portfolio_packet
from agent.review_gate import build_review_gate
from agent.showcase import build_showcase_kit


_STEPS: tuple[tuple[str, str], ...] = (
    ("guide", "Route the human request into a safe profession lane and next actions."),
    ("lab", "Turn the route into a BlackMamba University lab packet."),
    ("course", "Expand the lab into a teachable course module."),
    ("portfolio", "Package the work as portfolio-ready evidence."),
    ("showcase", "Prepare a safe presentation kit for review audiences."),
    ("review_gate", "Decide whether the showcase is ready, risky, or missing evidence."),
)


def _compact_step(name: str, purpose: str, payload: dict[str, Any]) -> dict[str, Any]:
    return {
        "name": name,
        "purpose": purpose,
        "title": payload.get("title", name),
        "mutation": payload.get("mutation") or payload.get("mutation_policy") or "none",
    }


def _collect_boundaries(*payloads: dict[str, Any]) -> list[str]:
    boundaries: list[str] = []
    for payload in payloads:
        for key in ("safety_notes", "safety_boundary", "publish_boundary", "publish_safety_gate"):
            for item in payload.get(key, []) or []:
                if item not in boundaries:
                    boundaries.append(item)
    boundaries.extend([
        "Journey planning only.",
        "No repo scan, provider calls, file writes, checks, commits, pushes, PRs, publishing, uploads, or external actions.",
    ])
    return boundaries


def build_journey(request: str, repo_root: str = ".") -> dict[str, Any]:
    """Build a deterministic full-loop journey packet for a human request."""
    guide = build_guide(request, repo_root=repo_root)
    lab = build_lab_packet(request, repo_root=repo_root)
    course = build_course_module(request, repo_root=repo_root)
    portfolio = build_portfolio_packet(request, repo_root=repo_root)
    showcase = build_showcase_kit(request, repo_root=repo_root)
    review_gate = build_review_gate(request, repo_root=repo_root)

    route = guide["route"]
    payloads = {
        "guide": guide,
        "lab": lab,
        "course": course,
        "portfolio": portfolio,
        "showcase": showcase,
        "review_gate": review_gate,
    }

    return {
        "title": "Kodex Journey Packet",
        "request": request,
        "lane": route["profession"],
        "profession_name": route["profession_name"],
        "input_mode": route["input_mode"],
        "output_contract": route["output_contract"],
        "readiness_score": review_gate["readiness_score"],
        "decision": review_gate["decision"],
        "steps": [
            _compact_step(name, purpose, payloads[name]) for name, purpose in _STEPS
        ],
        "packets": payloads,
        "safety_boundary": _collect_boundaries(
            guide,
            lab,
            course,
            portfolio,
            showcase,
            review_gate,
        ),
        "next_commands": [
            f"kodex guide {request!r}",
            f"kodex lab {request!r}",
            f"kodex course {request!r}",
            f"kodex portfolio {request!r}",
            f"kodex showcase {request!r}",
            f"kodex review-gate {request!r}",
        ],
        "mutation": "none",
    }
