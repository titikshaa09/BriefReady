import re

from schemas.output_schema import (
    AnalysisResponse,
    AmbiguityFinding,
    ConfirmedRequirement,
    UnclearRequirement,
    MissingInformation,
    ProjectBrief,
)


AMBIGUITY_RULES = [
    {
        "pattern": r"\bquickly\b",
        "category": "performance",
        "explanation": "The word 'quickly' does not define a measurable response time.",
        "question": "What is the maximum acceptable response time?",
    },
    {
        "pattern": r"\b(many|large number of)\s+users\b",
        "category": "scalability",
        "explanation": "The expected number of concurrent users is not specified.",
        "question": "How many concurrent users should the system support?",
    },
    {
        "pattern": r"\b(easy|user-friendly|intuitive)\b",
        "category": "usability",
        "explanation": "The usability expectation is subjective and not measurable.",
        "question": "What specific usability criteria should the system satisfy?",
    },
    {
        "pattern": r"\b(highly secure|very secure|secure)\b",
        "category": "security",
        "explanation": "The required security controls and standards are not specified.",
        "question": "Which security requirements or controls must be implemented?",
    },
    {
        "pattern": r"\bshould\s+support\s*(?:\.{3}|…)?$",
        "category": "completeness",
        "explanation": (
            "The requirement does not specify what capability "
            "the application should support."
        ),
        "question": "What capability should the application support?",
    },
]


def analyze_requirement(requirement: str) -> AnalysisResponse:
    """Perform initial rule-based ambiguity analysis."""

    findings = []
    unclear_requirements = []

    sentences = re.split(r"(?<=[.!?])\s+", requirement.strip())

    for sentence in sentences:
        for rule in AMBIGUITY_RULES:
            match = re.search(rule["pattern"], sentence, re.IGNORECASE)

            if match:
                finding = AmbiguityFinding(
                    original_text=match.group(0),
                    category=rule["category"],
                    explanation=rule["explanation"],
                    evidence=sentence,
                    clarification_questions=[rule["question"]],
                )

                findings.append(finding)

                unclear_requirements.append({
                    "requirement": sentence,
                    "explanation": rule["explanation"],
                    "clarification_questions": [rule["question"]],
                })

    confirmed_requirements = []

    for sentence in sentences:
        if not any(
            item["requirement"] == sentence
            for item in unclear_requirements
        ):
            confirmed_requirements.append(
                ConfirmedRequirement(
                    requirement=sentence,
                    evidence=sentence,
                )
            )

    missing_information = []

    if not findings:
        summary = (
            "No ambiguity was detected by the initial rule-based analyzer. "
            "This does not guarantee that the requirement is complete."
        )
    else:
        summary = (
            f"Detected {len(findings)} potential ambiguity finding(s) "
            "using the initial rule-based analyzer."
        )

    clarification_questions = []

    for item in unclear_requirements:
        clarification_questions.extend(
            item["clarification_questions"]
        )

    return AnalysisResponse(
        status=(
            "needs_clarification"
            if any(f.category == "completeness" for f in findings)
            else "analysis_complete"
        ),
        summary=summary,
        project_brief=ProjectBrief(
            project_overview=summary,
            project_goal="The project goal needs further confirmation from the client.",
            target_users=[],
            proposed_scope=[],
            definition_of_done=[],
        ),
        confirmed_requirements=confirmed_requirements,
        unclear_requirements=unclear_requirements,
        missing_information=missing_information,
        findings=findings,
        client_clarification_questions=clarification_questions,
        uncertainty={
            "level": "medium",
            "reason": (
                "This prototype uses predefined keyword patterns. "
                "It may miss ambiguities or flag phrases that are acceptable "
                "in their context."
            ),
        },
        limitations=[
            "Uses rule-based detection rather than an LLM.",
            "Only detects the ambiguity patterns currently defined.",
            "Human review is recommended before treating findings as final.",
        ],
    )