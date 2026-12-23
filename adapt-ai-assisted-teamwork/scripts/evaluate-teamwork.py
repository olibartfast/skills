#!/usr/bin/env python3
"""Recommend a teamwork setup from six 1-5 project scores.

Implements the evaluation matrices from the DeepLearning.AI course
"Adapting Teamwork for AI-Assisted Software Development" as an aid to team
discussion. Results are guidance, not a verdict.

Examples:
  ./evaluate-teamwork.py --blast-radius 3 --team-breadth 3 --coupling 3 \
      --urgency 4 --spec-ambiguity 4 --reversibility 3
  ./evaluate-teamwork.py --blast-radius 5 --team-breadth 1 --coupling 1 \
      --urgency 1 --spec-ambiguity 1 --reversibility 1 --json
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any


SCORES = (
    ("blast_radius", "Blast Radius", "low stakes", "regulated"),
    ("team_breadth", "Team Breadth", "specialists", "generalists"),
    ("coupling", "Coupling", "parallelizable", "tightly coupled"),
    ("urgency", "Urgency", "non-urgent", "urgent"),
    ("spec_ambiguity", "Spec Ambiguity", "crisp", "unclear"),
    ("reversibility", "Reversibility", "irreversible", "reversible"),
)

LABELS = {
    "team_composition": {
        "builder": "Builder-oriented team",
        "partner": "PM-Engineer partnership",
        "squad": "Cross-functional squad",
    },
    "collaboration_workflow": {
        "parallel": "Parallel team collaboration",
        "iterative": "Iterative coauthoring",
        "sequential": "Sequential handoffs",
    },
    "ai_delegation": {
        "ai": "AI decides",
        "ratify": "AI proposes, human ratifies",
        "human": "Human decides",
    },
    "workflow_process": {
        "prompt": "Prompt-driven / vibe coding",
        "demonstration": "Demonstration-driven",
        "spec": "Spec-driven",
        "behavior": "Behavior-driven",
        "test": "Test-driven",
    },
}


def score_arg(value: str) -> int:
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be an integer from 1 to 5") from exc
    if not 1 <= number <= 5:
        raise argparse.ArgumentTypeError("must be between 1 and 5")
    return number


def team_composition(blast_radius: int, team_breadth: int) -> str:
    if blast_radius >= 5 or team_breadth <= 2:
        return "squad"
    if blast_radius == 4:
        return "partner"
    if team_breadth >= 4:
        return "builder"
    return "partner"


def collaboration_workflow(coupling: int, urgency: int) -> str:
    if coupling <= 2 and urgency >= 3:
        return "parallel"
    if coupling >= 4 or (coupling == 3 and urgency >= 3):
        return "iterative"
    return "sequential"


def ai_delegation(blast_radius: int, reversibility: int) -> str:
    if reversibility <= 2 or blast_radius >= 4:
        return "human"
    if reversibility >= 4 and blast_radius <= 2:
        return "ai"
    return "ratify"


def workflow_process(spec_ambiguity: int, reversibility: int) -> str:
    if spec_ambiguity >= 4 and reversibility <= 3:
        return "spec"
    if spec_ambiguity <= 2 and reversibility >= 4:
        return "demonstration"
    if spec_ambiguity <= 2:
        return "test"
    if spec_ambiguity >= 4 and reversibility >= 4:
        return "prompt"
    return "behavior"


def evaluate(scores: dict[str, int]) -> dict[str, Any]:
    for key, label, _, _ in SCORES:
        value = scores[key]
        if not isinstance(value, int) or not 1 <= value <= 5:
            raise ValueError(f"{label} must be an integer from 1 to 5")

    requirements = (
        (
            "team_composition",
            "Team composition",
            "Blast Radius x Team Breadth",
            team_composition(scores["blast_radius"], scores["team_breadth"]),
        ),
        (
            "collaboration_workflow",
            "Collaboration workflow",
            "Coupling x Urgency",
            collaboration_workflow(scores["coupling"], scores["urgency"]),
        ),
        (
            "ai_delegation",
            "AI delegation level",
            "Blast Radius x Reversibility",
            ai_delegation(scores["blast_radius"], scores["reversibility"]),
        ),
        (
            "workflow_process",
            "Workflow process",
            "Spec Ambiguity x Reversibility",
            workflow_process(scores["spec_ambiguity"], scores["reversibility"]),
        ),
    )

    recommendations = {}
    for key, title, factors, choice in requirements:
        recommendations[key] = {
            "title": title,
            "factors": factors,
            "value": choice,
            "label": LABELS[key][choice],
        }

    return {
        "scores": dict(scores),
        "recommendations": recommendations,
        "caveat": (
            "Guidance for team discussion, not a verdict. Override with a recorded "
            "reason when project evidence or constraints justify it."
        ),
    }


def render_markdown(result: dict[str, Any]) -> str:
    scores = result["scores"]
    lines = [
        "## Project scores",
        "",
        "| Input | Score | Anchors |",
        "| --- | ---: | --- |",
    ]
    for key, label, low, high in SCORES:
        lines.append(f"| {label} | {scores[key]} | {low} (1) to {high} (5) |")

    lines.extend(
        [
            "",
            "## Recommendations",
            "",
            "| Area | Inputs | Recommendation |",
            "| --- | --- | --- |",
        ]
    )
    for item in result["recommendations"].values():
        lines.append(f"| {item['title']} | {item['factors']} | {item['label']} |")

    lines.extend(
        [
            "",
            f"_{result['caveat']}_",
        ]
    )
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Recommend team composition, collaboration workflow, AI delegation, "
            "and workflow process from six 1-5 scores."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    for key, label, low, high in SCORES:
        parser.add_argument(
            f"--{key.replace('_', '-')}",
            dest=key,
            type=score_arg,
            required=True,
            metavar="1-5",
            help=f"{label}: 1 = {low}, 5 = {high}",
        )
    parser.add_argument(
        "--json",
        action="store_true",
        help="emit JSON instead of a Markdown table",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    scores = {key: getattr(args, key) for key, _, _, _ in SCORES}
    result = evaluate(scores)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(render_markdown(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
