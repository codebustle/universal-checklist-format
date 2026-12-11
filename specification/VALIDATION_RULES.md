# Validation rules — normative
Pipeline: bounded read → size → strict UTF-8 → depth/syntax → duplicate detection
→ format identification → version check → schema → semantics → result.
Earlier unsafe failure stops later stages. Duplicates are detected from parsed
member pairs before ordinary dictionary conversion; syntactically invalid JSON
does not receive downstream diagnostics. Semantic checks run after schema success,
but independent invocation does not duplicate every structural schema rule.
The supplemental semantic API accepts JSON-compatible in-memory data and checks
semantic consistency plus resource/scalar preflight. An empty list means only
those checks passed, not that the document conforms. Use validate_bytes on
original bytes or the complete validate_document pipeline for conformance.

Every error contains code, JSON Pointer path, human-readable message and stage.
Root pointer is "". Pointer ~ and / are escaped ~0 and ~1. Syntax failures include
1-based line/column when available. Lists stop at 100 errors and mark truncated.
Messages omit document values. Codes are stable; wording and ordering are not API.

| Code | Stage | Meaning |
|---|---|---|
| FILE_TOO_LARGE | read/parse/serialize | Input or formatted output exceeds 5 MiB |
| INVALID_ENCODING | parse | Invalid UTF-8 or forbidden BOM |
| INVALID_JSON | parse | Syntax/constants/trailing content or nonobject root |
| DUPLICATE_JSON_KEY | parse | Duplicate object member |
| MAX_DEPTH_EXCEEDED | parse | Container depth exceeds 32 |
| INVALID_UNICODE | parse/semantic | Unpaired surrogate in a key or value |
| INVALID_FORMAT | format | Missing or incorrect format identifier |
| UNSUPPORTED_VERSION | version | Anything other than string 1.0 |
| SCHEMA_VALIDATION_FAILED | schema | Structural/type/limit/conditional mismatch |
| MISSING_REQUIRED_FIELD | schema/semantic | Required field absent |
| UNKNOWN_PROPERTY | schema | Unexpected core field |
| INVALID_UUID | schema/semantic | Invalid UUID profile |
| INVALID_IDENTIFIER | schema/semantic | Invalid item, section or state key |
| DUPLICATE_ITEM_ID | semantic | Duplicate item identity |
| DUPLICATE_SECTION_ID | semantic | Duplicate section identity |
| UNKNOWN_SECTION_REFERENCE | semantic | Missing section target |
| UNKNOWN_ITEM_REFERENCE | semantic | Missing state target |
| INVALID_STATUS | schema/semantic | Unknown state status |
| INVALID_PRIORITY | schema/semantic | Unknown item priority |
| NA_NOT_ALLOWED | semantic | Item disallows N/A |
| NA_REASON_REQUIRED | schema/semantic | Missing or blank N/A reason |
| COMPLETION_TIMESTAMP_REQUIRED | schema/semantic | Missing completion timestamp |
| INVALID_TIMESTAMP | schema/semantic | Timestamp profile/calendar failure |
| INCONSISTENT_TIMESTAMP | semantic | Invalid actual-instant chronology |
| INVALID_REFERENCE_URL | schema/semantic | URL profile violation |
| INVALID_EXTENSION_NAMESPACE | schema/semantic | Invalid namespace key |
| INVALID_EXTENSION_VALUE | schema/semantic | Namespace not object or unsupported number |
| INVALID_LANGUAGE | schema/semantic | Language tag not well-formed |
| INVALID_ICON | schema/semantic | Not an inert ASCII icon token |
| BLANK_TEXT | schema/semantic | Required text is whitespace-only |
| IO_ERROR | io | Filesystem access/traversal error |
| TOOL_ERROR | tool | Missing dependency, invalid trusted schema or configuration |

A missing format is INVALID_FORMAT; a missing version is UNSUPPORTED_VERSION,
because dispatch precedes schema. Other missing fields use MISSING_REQUIRED_FIELD.
Schema-specific codes identify structural defects without duplicating semantic
errors. Semantics validates IDs, references, state conditions, UUID/version, scalar
text, mandatory text, timestamps, URLs, namespaces/numbers, size/depth. No defaults
are inserted and validation never mutates the caller's document.

## CLI
`python -m tools.validate FILE [FILE...] [--json]` validates explicit files.
`python -m tools.validate DIRECTORY --recursive` finds .checklist files in sorted
order without following symlinks. An empty selection is a tool error.
Explicit files need not have a particular suffix. No automatic repair or writes.

Exit 0: all files valid. Exit 1: at least one invalid file. Exit 2: any tool,
configuration or filesystem error (takes precedence over invalid results).
JSON output: {"valid":boolean,"results":[{"file":string,"valid":boolean,
"errors":[error],"truncated":boolean}]}.
Errors in human mode show only path/code/stage/location and safe message.
Paths identify caller-selected files, not arbitrary imported resource paths.

## Diagnostic path budget
The schema/semantic diagnostic budget limits a JSON Pointer to 4096 UTF-8 bytes
before constructing it. If a very long imported member name would exceed this
budget, path points to the closest existing ancestor, the message states that
descendant detail was omitted, and a full-pipeline Result sets truncated=true.
It never emits a chopped/nonexistent pointer. Ordinary paths are unchanged.
The limit bounds diagnostics, not accepted names, data, byte/depth limits or
lossless export. Supplemental semantics uses the same ancestor/message convention;
its list alone is not a full validation result.

Parsing stops on its first error. Its precise pointer is input-sized rather than
part of the multiple-error schema/semantic path budget above.
