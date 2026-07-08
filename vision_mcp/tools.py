"""
Vision tools — backend-agnostic and testable in isolation.

Governance note: every tool instructs the model to say it *cannot determine*
something rather than guess. That abstain-by-default rule is the same
source-over-derived discipline used across my automation work — it keeps
hallucinated detail out of downstream decisions.
"""
from __future__ import annotations

from .backends import VisionBackend

_ABSTAIN = (
    'If the image does not clearly support an answer, respond '
    '"cannot determine from image" instead of guessing.'
)


def describe_image(backend: VisionBackend, image_ref: str, detail: str = "concise") -> str:
    level = "one or two sentences" if detail == "concise" else "a thorough, structured description"
    return backend.analyze(image_ref, f"Describe this image in {level}. {_ABSTAIN}")


def extract_text(backend: VisionBackend, image_ref: str) -> str:
    return backend.analyze(
        image_ref, f"Extract all readable text verbatim, preserving line breaks. {_ABSTAIN}"
    )


def ask_image(backend: VisionBackend, image_ref: str, question: str) -> str:
    return backend.analyze(image_ref, f"Question about the image: {question}\n{_ABSTAIN}")


def detect_items(backend: VisionBackend, image_ref: str, categories: str = "") -> str:
    scope = f" Focus on: {categories}." if categories else ""
    return backend.analyze(
        image_ref, f"List the distinct objects/items visible, one per line.{scope} {_ABSTAIN}"
    )
