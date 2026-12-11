"""Offline staged validation and cross-platform command line interface."""
import argparse
import json
import os
import sys
from functools import lru_cache
from itertools import islice
from pathlib import Path

from .errors import Error, MAX_ERRORS, Result, UCFError, bounded_pointer
from .parser import encode_bounded, parse, read_bounded
from .profiles import UUID, language_valid, matches, nonblank, timestamp_valid, url_valid
from .semantic_validator import semantic_errors

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT / "schema" / "ucf-v1.0.schema.json"

@lru_cache(maxsize=1)
def schema_validator():
    try:
        return _schema_validator()
    except ImportError:
        raise
    except Exception as exc:
        raise RuntimeError("Invalid trusted schema configuration") from exc

def _schema_validator():
    from jsonschema import Draft202012Validator, FormatChecker
    from referencing import Registry
    from referencing.exceptions import NoSuchResource

    def no_retrieval(uri):
        raise NoSuchResource(ref=uri)

    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    # No document-controlled schema or external dependency resolution.
    def check_refs(value):
        if isinstance(value, dict):
            for key, child in value.items():
                if key == "$ref" and not child.startswith("#/"):
                    raise ValueError("External schema reference prohibited")
                check_refs(child)
        elif isinstance(value, list):
            for child in value:
                check_refs(child)
    check_refs(schema)
    Draft202012Validator.check_schema(schema)
    checker = FormatChecker()
    checker.checks("uuid")(lambda v: not isinstance(v, str) or matches(UUID, v))
    checker.checks("date-time")(lambda v: not isinstance(v, str) or timestamp_valid(v))
    checker.checks("uri")(lambda v: not isinstance(v, str) or url_valid(v))
    checker.checks("ucf-language")(lambda v: not isinstance(v, str) or language_valid(v))
    return Draft202012Validator(schema, format_checker=checker,
                                registry=Registry(retrieve=no_retrieval))

def _schema_error(exc):
    path = list(exc.absolute_path)
    code = "SCHEMA_VALIDATION_FAILED"
    if exc.validator == "required":
        missing = [k for k in exc.validator_value if k not in exc.instance]
        if missing:
            path.append(missing[0])
        code = "MISSING_REQUIRED_FIELD"
    elif exc.validator == "additionalProperties":
        extra = [k for k in exc.instance if k not in exc.schema.get("properties", {})]
        if extra:
            path.append(extra[0])
        code = "UNKNOWN_PROPERTY"
    field = path[-1] if path else ""
    if "extensions" in path:
        code = ("INVALID_EXTENSION_NAMESPACE" if "propertyNames" in exc.schema_path
                else "INVALID_EXTENSION_VALUE")
        if code == "INVALID_EXTENSION_NAMESPACE" and isinstance(exc.instance, str):
            path.append(exc.instance)
    elif field == "completedAt" and exc.validator == "required":
        code = "COMPLETION_TIMESTAMP_REQUIRED"
    elif field == "notApplicableReason" and (
            exc.validator == "required" or
            (isinstance(exc.instance, str) and not nonblank(exc.instance))):
        code = "NA_REASON_REQUIRED"
    elif exc.validator == "required":
        pass
    elif field in ("startedAt", "updatedAt", "completedAt"):
        code = "INVALID_TIMESTAMP"
    elif field == "id":
        code = "INVALID_IDENTIFIER" if "items" in path or "sections" in path else "INVALID_UUID"
    elif field == "sectionId" or "propertyNames" in exc.schema_path:
        code = "INVALID_IDENTIFIER"
    elif field == "status":
        code = "INVALID_STATUS"
    elif field == "priority":
        code = "INVALID_PRIORITY"
    elif field == "url":
        code = "INVALID_REFERENCE_URL"
    elif field == "language":
        code = "INVALID_LANGUAGE"
    elif field == "icon":
        code = "INVALID_ICON"
    elif (field in ("title", "label") and isinstance(exc.instance, str)
          and not nonblank(exc.instance)):
        code = "BLANK_TEXT"
    if code == "INVALID_IDENTIFIER" and "propertyNames" in exc.schema_path and isinstance(exc.instance, str):
        path.append(exc.instance)
    path, shortened = bounded_pointer(path)
    message = "Document violates the UCF schema."
    if shortened:
        message += " Path identifies an ancestor; descendant detail omitted by diagnostic budget."
    return Error(code, path, message, "schema"), shortened

def validate_bytes(data):
    try:
        document = parse(data)
    except UCFError as exc:
        return Result([exc.error])
    if document.get("format") != "UCF":
        return Result([Error("INVALID_FORMAT", "/format", "Expected format UCF.", "format")])
    if document.get("version") != "1.0":
        return Result([Error("UNSUPPORTED_VERSION", "/version", "Only version string 1.0 is supported.", "version")])
    validator = schema_validator()
    try:
        collected = list(islice(validator.iter_errors(document), MAX_ERRORS + 1))
    except Exception as exc:
        raise RuntimeError("Trusted schema evaluation failed") from exc
    if collected:
        errors = []
        truncated = len(collected) > MAX_ERRORS
        for exc in collected[:MAX_ERRORS]:
            converted, shortened = _schema_error(exc)
            truncated = truncated or shortened
            if converted not in errors:
                errors.append(converted)
        return Result(errors, truncated=truncated)
    errors = list(islice(semantic_errors(document), MAX_ERRORS + 1))
    return Result(errors[:MAX_ERRORS], document if not errors else None,
                  truncated=len(errors) > MAX_ERRORS)

def validate_document(document):
    try:
        return validate_bytes(encode_bounded(document))
    except UCFError as exc:
        return Result([exc.error])

def validate_file(path):
    try:
        return validate_bytes(read_bounded(path))
    except UCFError as exc:
        return Result([exc.error])

def _select(arguments, recursive):
    selected = []
    failures = []
    def io_error(path):
        failures.append({"file": str(path), **Result(
            [Error("IO_ERROR", "", "Cannot access requested file or directory.", "io")]
        ).as_dict()})
    for arg in arguments:
        path = Path(arg)
        try:
            is_directory = path.is_dir()
        except OSError:
            io_error(path)
            continue
        if is_directory:
            if not recursive:
                io_error(path)
                continue
            def walk_error(exc):
                io_error(exc.filename or path)
            for base, dirs, files in os.walk(path, followlinks=False, onerror=walk_error):
                dirs[:] = sorted(d for d in dirs if not (Path(base) / d).is_symlink())
                for name in sorted(files):
                    child = Path(base) / name
                    if child.suffix == ".checklist" and not child.is_symlink():
                        selected.append(child)
        else:
            selected.append(path)
    return list(dict.fromkeys(selected)), failures

def main(argv=None):
    cli = argparse.ArgumentParser(description="Validate UCF 1.0 offline; never modifies input.")
    cli.add_argument("paths", nargs="+")
    cli.add_argument("--json", action="store_true", dest="as_json")
    cli.add_argument("--recursive", action="store_true")
    args = cli.parse_args(argv)
    selected, results = _select(args.paths, args.recursive)
    tool_error = bool(results)
    if not selected and not results:
        results.append({"file": "", **Result([Error("IO_ERROR", "", "No .checklist files selected.", "io")]).as_dict()})
        tool_error = True
    for path in selected:
        try:
            result = validate_file(path)
        except OSError:
            result = Result([Error("IO_ERROR", "", "Cannot read requested file.", "io")])
            tool_error = True
        except (ImportError, ValueError, RuntimeError) as exc:
            # Trusted dependency/schema/configuration failures are tool errors.
            # Never expose a raw exception containing input or filesystem details.
            del exc
            result = Result([Error("TOOL_ERROR", "", "Validator configuration or dependency failure.", "tool")])
            tool_error = True
        results.append({"file": str(path), **result.as_dict()})
    valid = all(item["valid"] for item in results)
    if args.as_json:
        print(json.dumps({"valid": valid, "results": results}, ensure_ascii=True))
    else:
        for item in results:
            print(ascii(str(item["file"])) + (": VALID" if item["valid"] else ": INVALID"))
            for err in item["errors"]:
                location = f" line {err['line']} column {err['column']}" if "line" in err else ""
                print(f"  {err['code']} {ascii(err['path'])} [{err['stage']}]{location}: {err['message']}")
    return 2 if tool_error else (0 if valid else 1)

if __name__ == "__main__":
    sys.exit(main())
