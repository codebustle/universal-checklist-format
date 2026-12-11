# Future iOS/iPadOS integration
Architecture guidance only. No iOS application is implemented or verified here.
Use the same normative rules and fixtures as the Python reference.

## Model and strict parsing
Design Codable-compatible value types: ChecklistDocument, Section, Item,
Reference, Run and ItemState. Model kind/status/priority as bounded enums.
Optional properties stay optional; do not encode null instead of omission.
Map state dictionaries by item ID; preserve ordered arrays and definition/Run UUIDs.
Use an explicit recursive JSONValue representation for extensions, with safe
integer numbers and unknown keys preserved. Do not round decimal tokens into
integers through Double before validation.

JSONDecoder/Codable and JSONSerialization alone do not satisfy strict duplicate-key
detection, original-byte bounds, exact numeric handling or cross-reference checks.
Perform a strict bounded UTF-8 tokenization/duplicate/depth/scalar pass before
decoding. Reject unknown core keys at every object level (ordinary Codable often
ignores them). Enforce all fields/limits/schema conditions and semantic references,
N/A permissions, URLs and exact timestamp chronology. Swift String.count counts
grapheme clusters; use unicodeScalars.count for UCF code-point lengths.
Decode timestamps with the restricted UCF profile, not a permissive default parser.
Compare instants; handle years/offset boundaries and device-clock correction.

## Persistence
Use separate SwiftData persistence entities from interchange Codable DTOs.
Store immutable per-Run definition snapshots, current state and local evidence
separately. Stage fully validated imports and commit in one transaction. Do not
overwrite collisions silently. Preserve prior notes/evidence before replacement.
Map DTOs explicitly so model migrations do not change UCF 1.0 semantics.

## File registration and entry points
The application owner may choose an app-owned exported UTI such as
com.codebustle.ucf.checklist, conforming to public.json (and therefore public.data),
with filename extension checklist. This is an illustrative private type identifier,
not a claimed registered international type. For generic MIME handling use
application/json; do not invent an officially registered checklist MIME type.
Register the document type in the app target and test Files/document opening.

Use SwiftUI fileImporter for user-selected files and document-open entry points
for Files/AirDrop handoff. Use security-scoped access where required and release
it deterministically. Copy/read a bounded snapshot, validate, preview metadata,
then obtain import confirmation and commit. Do not retain an external file URL
as an implicit evidence attachment.

For export, validate bytes first, write a temporary .checklist file and present
the platform Share Sheet (for example UIActivityViewController integration).
Clean up temporary files after the handoff lifecycle. No networking is needed.

## Evidence and presentation
Store local attachments in app-controlled storage keyed by Run/item/attachment
IDs. Ordinary UCF export/import excludes them and must disclose this limitation.
Simple/Advanced use the same DTO/persistence data. Warnings and incomplete critical
tasks remain visible in both. Light/Dark are app preferences, independent of file
content; theme switches cannot alter data or progress. Unknown icons fall back.

## Required future application verification
On actual iPhone/iPad builds, test Files opening/importer and security scope;
valid/invalid fixtures and rollback; collisions/copies/reset; all six transitions
with notes; save/reopen and Run snapshot isolation; aggregate progress from item counts;
extension-preserving export/Share Sheet/re-import; attachment exclusion and data
protection; Simple/Advanced and Light/Dark identity preservation.
Expected results follow the normative contracts. All remain Not Verified until
exercised in the real application; the Python suite is not iOS integration proof.
