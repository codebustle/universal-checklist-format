"""Stable diagnostics without echoing payload values."""
from dataclasses import asdict, dataclass, field

MAX_ERRORS = 100
MAX_PATH_BYTES = 4096

def pointer(parts):
    return "".join("/" + str(p).replace("~", "~0").replace("/", "~1") for p in parts)

def bounded_pointer(parts):
    """Return a real ancestor pointer if the complete diagnostic path is too large."""
    fragments = []
    size = 0
    for part in parts:
        key = str(part)
        # Check before escaping/encoding a potentially multi-megabyte imported key.
        if len(key) > MAX_PATH_BYTES - size - 1:
            return "".join(fragments), True
        escaped = key.replace("~", "~0").replace("/", "~1")
        cost = 1 + len(escaped.encode("utf-8"))
        if size + cost > MAX_PATH_BYTES:
            return "".join(fragments), True
        fragments.append("/" + escaped)
        size += cost
    return "".join(fragments), False

@dataclass(frozen=True)
class Error:
    code: str
    path: str
    message: str
    stage: str
    line: int | None = None
    column: int | None = None

    def as_dict(self):
        return {k: v for k, v in asdict(self).items() if v is not None}

class UCFError(ValueError):
    def __init__(self, error):
        self.error = error
        super().__init__(error.message)

@dataclass
class Result:
    errors: list[Error] = field(default_factory=list)
    document: dict | None = None
    truncated: bool = False

    @property
    def valid(self):
        return not self.errors

    def as_dict(self):
        return {"valid": self.valid, "errors": [e.as_dict() for e in self.errors],
                "truncated": self.truncated}
