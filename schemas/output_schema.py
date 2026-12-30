
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class StrictBaseModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        str_strip_whitespace=True
    )


# INPUT REQUEST

class RequirementRequest(StrictBaseModel):
    requirement: str = Field(
        min_length=1,
        max_length=10000
    )


# UNCERTAINTY

class Uncertainty(StrictBaseModel):
    level: Literal["low", "medium", "high"]
    reason: str = Field(min_length=1)


# INDIVIDUAL FINDINGS

class AmbiguityFinding(StrictBaseModel):
    original_text: str = Field(min_length=1)

    category: Literal[
        "performance",
        "scalability",
        "usability",
        "security",
        "access_control",
        "completeness",
        "functionality",
        "reliability",
        "privacy",
        "maintainability",
        "other"
    ]

    explanation: str = Field(min_length=1)
    evidence: str = Field(min_length=1)
    clarification_questions: list[str] = Field(min_length=1)


# CONFIRMED REQUIREMENTS

class ConfirmedRequirement(StrictBaseModel):
    requirement: str = Field(min_length=1)
    evidence: str = Field(min_length=1)


# UNCLEAR REQUIREMENTS

class UnclearRequirement(StrictBaseModel):
    requirement: str = Field(min_length=1)
    explanation: str = Field(min_length=1)
    clarification_questions: list[str] = Field(min_length=1)


# MISSING INFORMATION

class MissingInformation(StrictBaseModel):
    information_needed: str = Field(min_length=1)
    reason: str = Field(min_length=1)
    clarification_question: str = Field(min_length=1)


# PROJECT BRIEF

class ProjectBrief(StrictBaseModel):
    project_overview: str = Field(min_length=1)
    project_goal: str = Field(min_length=1)
    target_users: list[str]
    proposed_scope: list[str]
    definition_of_done: list[str]


# MAIN ANALYSIS RESPONSE

class AnalysisResponse(StrictBaseModel):

    status: Literal[
        "analysis_complete",
        "needs_clarification"
    ]

    summary: str = Field(min_length=1)

    project_brief: ProjectBrief

    confirmed_requirements: list[ConfirmedRequirement]

    unclear_requirements: list[UnclearRequirement]

    missing_information: list[MissingInformation]

    findings: list[AmbiguityFinding]

    client_clarification_questions: list[str]

    uncertainty: Uncertainty

    limitations: list[str] = Field(default_factory=list)


# INPUT ERROR RESPONSE

class AnalysisError(StrictBaseModel):
    status: Literal["rejected"]

    error_code: Literal[
        "INVALID_INPUT",
        "INPUT_TOO_LONG",
        "VALIDATION_ERROR"
    ]

    message: str = Field(min_length=1)


# AI SERVICE ERROR RESPONSE

class AnalysisServiceError(StrictBaseModel):
    status: Literal["error"]

    error_code: Literal[
        "MODEL_UNAVAILABLE",
        "MODEL_ERROR"
    ]

    message: str = Field(min_length=1)
