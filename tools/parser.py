"""Bounded strict JSON parsing, before ordinary object conversion."""
import json
from decimal import Decimal, DecimalException
from pathlib import Path

from .errors import Error, UCFError, pointer

MAX_BYTES = 5_242_880
MAX_DEPTH = 32
SAFE_INTEGER = 9_007_199_254_740_991

def fail(code, message, path="", line=None, column=None):
    raise UCFError(Error(code, path, message, "parse", line, column))

def read_bounded(path):
    with Path(path).open("rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise UCFError(Error("FILE_TOO_LARGE", "", "File exceeds 5 MiB.", "read"))
    return data

def _depth_scan(text):
    depth = 0
    in_string = False
    escaped = False
    for char in text:
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
        elif char == '"':
            in_string = True
        elif char in "[{":
            depth += 1
            if depth > MAX_DEPTH:
                fail("MAX_DEPTH_EXCEEDED", "Container depth exceeds 32.")
        elif char in "]}":
            depth -= 1

def _number(token):
    # json.loads has already checked the number grammar. Exact zero is independent
    # of exponent magnitude; do not impose Decimal's implementation exponent cap.
    coefficient = token.lower().partition("e")[0]
    if all(char in "-0." for char in coefficient):
        return 0
    # Decimal keeps the mathematical input, avoiding float rounding/overflow.
    try:
        value = Decimal(token)
        if value.is_finite() and value.copy_abs() <= SAFE_INTEGER:
            integer = int(value)
            if value == integer:
                return integer
        return value
    except (DecimalException, ValueError, OverflowError):
        fail("INVALID_JSON", "Unsupported JSON number.")

def _constant(_):
    fail("INVALID_JSON", "Nonstandard numeric constant is prohibited.")

class _Pairs(list):
    pass

def scalar_errors(value, path=()):
    if isinstance(value, str):
        if any(0xD800 <= ord(c) <= 0xDFFF for c in value):
            yield Error("INVALID_UNICODE", pointer(path), "Invalid Unicode scalar.", "semantic")
    elif isinstance(value, dict):
        for key, child in value.items():
            yield from scalar_errors(key, path + (key,))
            yield from scalar_errors(child, path + (key,))
    elif isinstance(value, list):
        for i, child in enumerate(value):
            yield from scalar_errors(child, path + (i,))

def _convert(value, path=()):
    if isinstance(value, _Pairs):
        output = {}
        for key, child in value:
            if key in output:
                fail("DUPLICATE_JSON_KEY", "Duplicate JSON property.", pointer(path + (key,)))
            output[key] = _convert(child, path + (key,))
        return output
    if isinstance(value, list):
        return [_convert(child, path + (i,)) for i, child in enumerate(value)]
    return value

def parse(data):
    """Return a new JSON object or raise UCFError. Input is bytes, not decoded text."""
    if not isinstance(data, bytes):
        raise TypeError("parse requires bytes")
    if len(data) > MAX_BYTES:
        fail("FILE_TOO_LARGE", "File exceeds 5 MiB.")
    if data.startswith(b"\xef\xbb\xbf"):
        fail("INVALID_ENCODING", "UTF-8 BOM is prohibited.")
    try:
        text = data.decode("utf-8", errors="strict")
    except UnicodeDecodeError:
        fail("INVALID_ENCODING", "Invalid UTF-8.")
    _depth_scan(text)
    try:
        value = json.loads(text, object_pairs_hook=_Pairs, parse_int=_number,
                           parse_float=_number, parse_constant=_constant)
    except json.JSONDecodeError as exc:
        fail("INVALID_JSON", "Invalid JSON syntax.", line=exc.lineno, column=exc.colno)
    except (RecursionError, DecimalException, ValueError, OverflowError):
        fail("INVALID_JSON", "Unsupported JSON input.")
    value = _convert(value)
    if not isinstance(value, dict):
        fail("INVALID_JSON", "Root must be one JSON object.")
    first = next(scalar_errors(value), None)
    if first:
        fail(first.code, first.message, first.path)
    return value

def encode_bounded(document, *, indent=None):
    """Bounded JSON encoding for in-memory API/serializer, without input mutation."""
    # A depth-bounded preflight rejects cycles and non-JSON Python types.
    seen_ancestors = set()
    def walk(value, depth):
        if isinstance(value, (dict, list)):
            if depth > MAX_DEPTH:
                fail("MAX_DEPTH_EXCEEDED", "Container depth exceeds 32.")
            identity = id(value)
            if identity in seen_ancestors:
                fail("INVALID_JSON", "Cyclic object is not JSON.")
            seen_ancestors.add(identity)
            children = value.items() if isinstance(value, dict) else enumerate(value)
            for key, child in children:
                if isinstance(value, dict) and not isinstance(key, str):
                    fail("INVALID_JSON", "JSON property names must be strings.")
                if isinstance(key, str) and any(0xD800 <= ord(c) <= 0xDFFF for c in key):
                    fail("INVALID_UNICODE", "Invalid Unicode scalar.")
                walk(child, depth + 1 if isinstance(child, (dict, list)) else depth)
            seen_ancestors.remove(identity)
        elif isinstance(value, str):
            if any(0xD800 <= ord(c) <= 0xDFFF for c in value):
                fail("INVALID_UNICODE", "Invalid Unicode scalar.")
        elif value is not None and type(value) not in (bool, int, float):
            fail("INVALID_JSON", "Unsupported Python value.")
    walk(document, 1)
    chunks = []
    size = 0
    try:
        encoder = json.JSONEncoder(ensure_ascii=False, allow_nan=False, indent=indent,
                                   separators=(",", ":") if indent is None else None)
        for chunk in encoder.iterencode(document):
            raw = chunk.encode("utf-8")
            size += len(raw)
            if size > MAX_BYTES:
                fail("FILE_TOO_LARGE", "Encoded file exceeds 5 MiB.")
            chunks.append(raw)
    except UCFError:
        raise
    except (ValueError, OverflowError):
        fail("INVALID_JSON", "Nonstandard JSON value.")
    return b"".join(chunks)
