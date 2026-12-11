# Implementation guide
This guide is language independent. MUST/MUST NOT clauses describe compatibility
contracts from the normative specification; SHOULD marks application recommendations.
The Python tools are a reference, not a required application runtime.

## Detect, dispatch and validate
Use .checklist as the filename hint and application/json for generic media handling.
Do not invent a registered MIME type or trust the extension as proof of validity.
Read at most 5 MiB plus one sentinel byte. Reject oversize, BOM, bad UTF-8, duplicate
keys, nonstandard JSON, nonobject root, excessive depth and invalid scalar strings.
Check format UCF then version string 1.0 before schema/semantics. Never guess a
newer version. Use a locally bundled versioned schema with explicit format assertion
and no imported/remote schema resolution. Apply every semantic rule and report
stage/code/pointer; do not log payload values unnecessarily.

Ordinary deserialization alone is insufficient. Duplicate detection must precede
lossy dictionary conversion; exact-number handling must precede binary rounding.
Preserve array order and opaque extension JSON. Do not insert defaults into source
data: interpret absent priority as normal, N/A permission as false and state as
Pending. Use the fixtures and expected error codes as a cross-language contract.

## Map and persist
Keep a definition snapshot (metadata, ordered sections/items) separate from its
execution state (Run UUID/times/item-keyed states). A Run includes both in interchange.
Index IDs as identities, not row positions; item/section IDs are case-sensitive
separate namespaces; UUID comparisons ignore case. Reordering items must not move
their states. Starting another execution retains root ID and generates a Run ID.
Independent Template copies get a new root ID; independent Run copies get a new
Run ID. Template changes MUST NOT alter existing Run snapshots.

## State transitions
All six transitions between pending, completed and not_applicable are supported
(subject to N/A permission). Apply the following as one transaction:

| Target | Required work |
|---|---|
| completed | Record completedAt; remove notApplicableReason |
| pending | Remove completedAt and notApplicableReason |
| not_applicable | Require allowNotApplicable=true and a nonblank reason; remove completedAt |

Preserve notes for every transition. Update updatedAt whenever execution data
changes. Preserve startedAt. Validate the resulting full Run before committing.
There is no historical event log or automatic merge.

The current device clock may go backward. Do not silently rewrite past instants
or reject a valid imported Run merely for being in the future. SHOULD choose an
effective new modification time at least startedAt and all retained completion
instants (including the prior updatedAt when preserving monotonic updates), and
disclose clock correction when relevant. A new completion must lie between startedAt
and the new updatedAt. Revalidate after clock correction.

## Presentation and progress
Simple mode shows titles, sections, completion controls/statistics/progress,
critical indicators and all applicable warnings. Advanced may add instructions,
references, notes, times, N/A reasons and local evidence. Incomplete critical
items MUST NOT be silently concealed by filters. Empty optional metadata SHOULD
not create placeholders. Mode/theme changes MUST NOT modify identity, state, notes,
priority, evidence or progress. No display-mode field or duplicated checklist data.

Display sections in definition order, items in relative items-array order within
each section, then unsectioned items. With no sections, use a flat list.
Use PROGRESS_CALCULATION.md exactly: equal item weight, C/(T-N), half-up integer
rounding and cap 99 while any Pending remain; zero applicable is N/A, never 100%.
Calculate section independently; aggregate counts across active Runs, excluding
Templates. Do not store derived counts or use percentage as safety/compliance proof.

## Extension/security boundary
Unknown namespaces MUST be ignored for rendering and preserved on re-export.
Retain opaque nested JSON, including scalar keys and exact safe integers; report
any inability to preserve data before export. Never merge into JavaScript prototypes.
No text, links, extensions or references trigger execution, external actions,
arbitrary file access, schema downloads or telemetry. Open references only through
an explicit user action under the app's URL policy. Unknown icon tokens use a
default icon. Reference accuracy and remote availability are not validator duties.

## Reference APIs
From the repository root:
```python
from tools.parser import read_bounded, parse
from tools.validate import validate_bytes, validate_document
from tools.serializer import serialize
from tools.progress import calculate, aggregate

result = validate_bytes(read_bounded("examples/in-progress.checklist"))
if result.valid:
    progress = calculate(result.document)
    encoded = serialize(result.document)  # validated UTF-8 bytes; no file writes
```
validate_document accepts a JSON-compatible Python object; precision already lost
by a caller's float conversion cannot be recovered. Prefer validating original
bytes. serialize validates input and output, copies data, normalizes UUID case
and timestamps where possible, and can fail if pretty formatting exceeds 5 MiB.
Use explicit atomic/transactional application writes after successful serialization.

See IMPORT_EXPORT_GUIDE.md for conflict and data-preservation behavior.

The independently callable validate_semantics function is supplemental: it checks
cross references, identity/text/URL/timestamp/N/A/numeric rules and preflight,
but not every schema requirement. For example, it can return no semantic errors
for a Run missing states, or a Template containing run; the full pipeline rejects
both. Never treat an empty semantic list as import/export approval. Use
validate_bytes or validate_document for every complete conformance decision.
