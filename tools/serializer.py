"""Validated UTF-8 serialization with no caller mutation or file writes."""
from copy import deepcopy
from datetime import datetime, timezone

from .errors import Error, UCFError
from .parser import MAX_BYTES, encode_bounded
from .validate import validate_bytes, validate_document

def serialize(document):
    result = validate_document(document)
    if not result.valid:
        raise UCFError(result.errors[0])
    output = deepcopy(result.document)
    output["id"] = output["id"].lower()
    if "run" in output:
        run = output["run"]
        run["id"] = run["id"].lower()
        targets = [(run, "startedAt"), (run, "updatedAt")]
        targets.extend((state, "completedAt") for state in run["states"].values()
                       if "completedAt" in state)
        for obj, key in targets:
            try:
                dt = datetime.fromisoformat(obj[key].replace("Z", "+00:00"))
                dt = dt.astimezone(timezone.utc)
                # strftime year padding is platform dependent for years <1000.
                timespec = "milliseconds" if dt.microsecond else "seconds"
                obj[key] = dt.isoformat(timespec=timespec).replace("+00:00", "Z")
            except (OverflowError, ValueError):
                # A valid offset instant may lie outside representable UTC years.
                pass
    data = encode_bounded(output, indent=2) + b"\n"
    if len(data) > MAX_BYTES:
        raise UCFError(Error("FILE_TOO_LARGE", "", "Formatted output exceeds 5 MiB.", "serialize"))
    final = validate_bytes(data)
    if not final.valid:
        raise UCFError(final.errors[0])
    return data
