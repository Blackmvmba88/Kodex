from __future__ import annotations

from agent.journey import build_journey


def test_journey_builds_full_non_mutating_loop():
    journey = build_journey("quiero una onda sinusoidal")

    assert journey["title"] == "Kodex Journey Packet"
    assert journey["request"] == "quiero una onda sinusoidal"
    assert journey["lane"] == "scientist_lab"
    assert journey["input_mode"] in {"prompt", "creative"}
    assert journey["output_contract"] == "simulation_plan"
    assert journey["mutation"] == "none"

    assert [step["name"] for step in journey["steps"]] == [
        "guide",
        "lab",
        "course",
        "portfolio",
        "showcase",
        "review_gate",
    ]
    assert set(journey["packets"]) == {
        "guide",
        "lab",
        "course",
        "portfolio",
        "showcase",
        "review_gate",
    }
    assert journey["packets"]["review_gate"]["mutation"] == "none"
    assert journey["readiness_score"] == journey["packets"]["review_gate"]["readiness_score"]
    assert journey["decision"] == journey["packets"]["review_gate"]["decision"]


def test_journey_preserves_biomedical_safety_boundaries():
    journey = build_journey("ver la piel como malla de Blender")
    joined = "\n".join(journey["safety_boundary"]).lower()

    assert journey["lane"] == "scientist_lab"
    assert "biomedical" in joined or "medical" in joined or "diagnose" in joined
    assert "journey planning only" in joined
    assert "no repo scan" in joined
    assert "no repo scan" in joined and "provider calls" in joined


def test_journey_for_software_request_uses_implementation_plan():
    journey = build_journey("turn this README into an app with tests")

    assert journey["lane"] == "software_builder"
    assert journey["output_contract"] == "implementation_plan"
    assert journey["packets"]["portfolio"]["output_contract"] == "implementation_plan"
    assert any("kodex review-gate" in command for command in journey["next_commands"])
