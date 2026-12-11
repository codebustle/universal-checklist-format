"""Exact count-based progress. Caller supplies validated documents."""
from dataclasses import dataclass
from fractions import Fraction

@dataclass(frozen=True)
class Progress:
    total: int
    completed: int
    not_applicable: int
    pending: int
    applicable: int
    fraction: Fraction | None
    display_percent: int | None

def counts(total, completed, not_applicable):
    values = (total, completed, not_applicable)
    if any(type(v) is not int or v < 0 for v in values):
        raise ValueError("Counts must be nonnegative integers")
    if completed + not_applicable > total:
        raise ValueError("Inconsistent item counts")
    applicable = total - not_applicable
    pending = total - completed - not_applicable
    fraction = Fraction(completed, applicable) if applicable else None
    display = None
    if applicable:
        display = (200 * completed + applicable) // (2 * applicable)
        if pending:
            display = min(display, 99)
    return Progress(total, completed, not_applicable, pending, applicable, fraction, display)

_ALL = object()

def calculate(document, section_id=_ALL):
    items = document["items"]
    if section_id is not _ALL:
        if section_id is not None and section_id not in {s["id"] for s in document.get("sections", [])}:
            raise ValueError("Unknown section")
        items = [i for i in items if i.get("sectionId") == section_id]
    states = document.get("run", {}).get("states", {})
    statuses = [states.get(i["id"], {}).get("status", "pending") for i in items]
    if any(s not in ("pending", "completed", "not_applicable") for s in statuses):
        raise ValueError("Invalid status")
    return counts(len(items), statuses.count("completed"), statuses.count("not_applicable"))

def aggregate(documents):
    totals = [calculate(d) for d in documents if d["kind"] == "run"]
    return counts(sum(p.total for p in totals), sum(p.completed for p in totals),
                  sum(p.not_applicable for p in totals))
