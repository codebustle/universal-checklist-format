"""Independent cross-field and lexical validation; never changes data."""
from decimal import Decimal
from itertools import islice

from .errors import Error, MAX_ERRORS, UCFError, bounded_pointer
from .parser import SAFE_INTEGER, encode_bounded, scalar_errors
from .profiles import (ICON, ID, NAMESPACE, UUID, language_valid, matches,
                       nonblank, timestamp, timestamp_valid, url_valid)

def semantic_errors(doc):
    def error(code, path, message):
        path, shortened = bounded_pointer(path)
        if shortened:
            message += " Path identifies an ancestor; descendant detail omitted by diagnostic budget."
        return Error(code, path, message, "semantic")

    # Parser keeps invalid fractional/unsafe tokens as exact Decimal values.
    # Diagnose these before the generic JSON-compatible Python encoding boundary.
    def exact_number_error(value, path=(), depth=1):
        if depth > 32:
            return error("MAX_DEPTH_EXCEEDED", path, "Container depth exceeds 32.")
        if isinstance(value, Decimal):
            return error("INVALID_EXTENSION_VALUE" if path and path[0] == "extensions"
                         else "SCHEMA_VALIDATION_FAILED", path, "Unsupported numeric value.")
        children = value.items() if isinstance(value, dict) else (
            enumerate(value) if isinstance(value, list) else ())
        for key, child in children:
            issue = exact_number_error(child, path + (key,),
                                       depth + int(isinstance(child, (dict, list))))
            if issue:
                return issue
        return None
    issue = exact_number_error(doc)
    if issue:
        yield issue
        return
    # Independent invocation enforces in-memory JSON size, depth, scalar/type safety.
    try:
        encode_bounded(doc)
    except UCFError as exc:
        yield Error(exc.error.code, exc.error.path, exc.error.message, "semantic")
        return
    if not isinstance(doc, dict):
        yield error("INVALID_JSON", (), "Root must be an object.")
        return
    yield from scalar_errors(doc)
    if doc.get("format") != "UCF":
        yield error("INVALID_FORMAT", ("format",), "Expected format UCF.")
    if doc.get("version") != "1.0":
        yield error("UNSUPPORTED_VERSION", ("version",), "Only version string 1.0 is supported.")

    def required_text(obj, name, path):
        if name not in obj:
            yield error("MISSING_REQUIRED_FIELD", path + (name,), "Required text is missing.")
        elif not nonblank(obj[name]):
            yield error("BLANK_TEXT", path + (name,), "Required text must be nonblank.")

    yield from required_text(doc, "title", ())
    if not matches(UUID, doc.get("id")):
        yield error("INVALID_UUID", ("id",), "Invalid checklist UUID.")
    if "language" in doc and not language_valid(doc["language"]):
        yield error("INVALID_LANGUAGE", ("language",), "Language tag is not well-formed.")
    if "icon" in doc and not matches(ICON, doc["icon"]):
        yield error("INVALID_ICON", ("icon",), "Icon must be an ASCII token.")

    sections = {}
    raw_sections = doc.get("sections", [])
    if not isinstance(raw_sections, list):
        raw_sections = []
    for i, section in enumerate(raw_sections):
        path = ("sections", i)
        if not isinstance(section, dict):
            continue
        identifier = section.get("id")
        if not matches(ID, identifier):
            yield error("INVALID_IDENTIFIER", path + ("id",), "Invalid section identifier.")
        elif identifier in sections:
            yield error("DUPLICATE_SECTION_ID", path + ("id",), "Duplicate section identifier.")
        else:
            sections[identifier] = section
        yield from required_text(section, "title", path)

    items = {}
    raw_items = doc.get("items", [])
    if not isinstance(raw_items, list):
        raw_items = []
    for i, item in enumerate(raw_items):
        path = ("items", i)
        if not isinstance(item, dict):
            continue
        identifier = item.get("id")
        if not matches(ID, identifier):
            yield error("INVALID_IDENTIFIER", path + ("id",), "Invalid item identifier.")
        elif identifier in items:
            yield error("DUPLICATE_ITEM_ID", path + ("id",), "Duplicate item identifier.")
        else:
            items[identifier] = item
        yield from required_text(item, "title", path)
        if "sectionId" in item:
            target = item["sectionId"]
            if not matches(ID, target):
                yield error("INVALID_IDENTIFIER", path + ("sectionId",), "Invalid section identifier.")
            elif target not in sections:
                yield error("UNKNOWN_SECTION_REFERENCE", path + ("sectionId",), "Unknown section.")
        if item.get("priority", "normal") not in ("low", "normal", "high", "critical"):
            yield error("INVALID_PRIORITY", path + ("priority",), "Invalid priority.")
        refs = item.get("references", [])
        if isinstance(refs, list):
            for j, reference in enumerate(refs):
                rpath = path + ("references", j)
                if not isinstance(reference, dict):
                    continue
                yield from required_text(reference, "label", rpath)
                if "url" in reference and not url_valid(reference["url"]):
                    yield error("INVALID_REFERENCE_URL", rpath + ("url",), "Invalid HTTP(S) reference URL.")

    run = doc.get("run")
    if doc.get("kind") == "run" and not isinstance(run, dict):
        yield error("MISSING_REQUIRED_FIELD", ("run",), "Run object is required.")
    if isinstance(run, dict):
        if not matches(UUID, run.get("id")):
            yield error("INVALID_UUID", ("run", "id"), "Invalid Run UUID.")
        times = {}
        for name in ("startedAt", "updatedAt"):
            if not timestamp_valid(run.get(name)):
                yield error("INVALID_TIMESTAMP", ("run", name), "Invalid timestamp.")
            else:
                times[name] = timestamp(run[name])
        if len(times) == 2 and times["startedAt"] > times["updatedAt"]:
            yield error("INCONSISTENT_TIMESTAMP", ("run", "updatedAt"), "Run timestamps are inconsistent.")
        states = run.get("states", {})
        if not isinstance(states, dict):
            states = {}
        for key, state in states.items():
            path = ("run", "states", key)
            if not matches(ID, key):
                yield error("INVALID_IDENTIFIER", path, "Invalid state identifier.")
            if key not in items:
                yield error("UNKNOWN_ITEM_REFERENCE", path, "State refers to unknown item.")
            if not isinstance(state, dict):
                continue
            status = state.get("status")
            if status not in ("pending", "completed", "not_applicable"):
                yield error("INVALID_STATUS", path + ("status",), "Invalid status.")
            if status == "completed":
                if "completedAt" not in state:
                    yield error("COMPLETION_TIMESTAMP_REQUIRED", path + ("completedAt",), "Completion timestamp is required.")
                elif not timestamp_valid(state["completedAt"]):
                    yield error("INVALID_TIMESTAMP", path + ("completedAt",), "Invalid timestamp.")
                else:
                    instant = timestamp(state["completedAt"])
                    if (("startedAt" in times and instant < times["startedAt"])
                            or ("updatedAt" in times and instant > times["updatedAt"])):
                        yield error("INCONSISTENT_TIMESTAMP", path + ("completedAt",), "Completion is outside the Run interval.")
            elif "completedAt" in state:
                yield error("SCHEMA_VALIDATION_FAILED", path + ("completedAt",), "Completion timestamp is forbidden for this state.")
            if status == "not_applicable":
                if key in items and items[key].get("allowNotApplicable", False) is not True:
                    yield error("NA_NOT_ALLOWED", path, "Item does not allow N/A.")
                if not nonblank(state.get("notApplicableReason")):
                    yield error("NA_REASON_REQUIRED", path + ("notApplicableReason",), "A nonblank N/A reason is required.")
            elif "notApplicableReason" in state:
                yield error("SCHEMA_VALIDATION_FAILED", path + ("notApplicableReason",), "N/A reason is forbidden for this state.")

    def extension_values(value, path):
        if isinstance(value, dict):
            for key, child in value.items():
                yield from extension_values(child, path + (key,))
        elif isinstance(value, list):
            for i, child in enumerate(value):
                yield from extension_values(child, path + (i,))
        elif isinstance(value, (int, float)) and not isinstance(value, bool):
            if not -SAFE_INTEGER <= value <= SAFE_INTEGER or int(value) != value:
                yield error("INVALID_EXTENSION_VALUE", path, "Extension number must be an exact safe integer.")
    extensions = doc.get("extensions", {})
    if isinstance(extensions, dict):
        for key, value in extensions.items():
            path = ("extensions", key)
            if not matches(NAMESPACE, key):
                yield error("INVALID_EXTENSION_NAMESPACE", path, "Invalid extension namespace.")
            if not isinstance(value, dict):
                yield error("INVALID_EXTENSION_VALUE", path, "Namespace value must be an object.")
            else:
                yield from extension_values(value, path)

def validate_semantics(document):
    """Run supplemental semantic checks on JSON-compatible in-memory data.

    Checks include identities/references, N/A permission, mandatory text,
    timestamps, URLs, numeric profiles and resource/scalar preflight. This API
    does not enforce every schema shape, required field or Template/Run condition.
    An empty list is NOT a UCF conformance verdict. Use validate_bytes on original
    bytes, or validate_document for an in-memory object, for the complete pipeline.
    Returns at most MAX_ERRORS diagnostics and never mutates the input.
    """
    return list(islice(semantic_errors(document), MAX_ERRORS))
