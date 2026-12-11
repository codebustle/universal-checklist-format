# Import/export contract
## Import
Validate exact incoming bytes before database changes. Present metadata and item
count for user confirmation. Import Templates as definitions; create a new Run
only when execution starts, with all items Pending and new Run UUID. Import Runs
as self-contained snapshots, restoring notes, states, timestamps and item IDs.
Recalculate progress; never trust/store derived totals.

## Conflicts and reset
A root ID collision for a Template or Run ID collision for a Run MUST NOT silently
overwrite existing data. Offer keep existing, independent copy (new appropriate
UUID), or replace after explicit confirmation. No automatic merge in 1.0.
Before replacement, protect notes and evidence using an explicit preservation or
backup strategy. Validate first, stage changes and commit atomically. Failure
MUST leave the existing valid record intact; do not partially import.
Reset SHOULD create a new Run and retain prior execution. Destructive reset MUST
ask for explicit user confirmation. These are app contracts, not validator prompts.

## Export
Template export sets kind=template and removes run entirely; retain definition ID
unless creating an independent definition. Run export sets kind=run and includes
its complete current state plus definition snapshot. Validate serialized output
before reporting success. Preserve optional fields, stable identities, arrays,
Unicode and all unknown extension data. Normalizing UUID casing and equivalent
timestamp offsets is permitted; semantic equality is not byte equality.
If UTC conversion crosses years 0001–9999, retain the valid original offset.

Local photos/documents are outside UCF. Associate them locally with Run/item/
attachment IDs. Clearly state they are excluded from .checklist export and are
not restored by ordinary import. Full backup/restoration is a separate feature.
No local absolute paths, embedded binaries or .checklistbundle support in 1.0.

## Errors and recovery
Show actionable code/path/stage without unnecessary sensitive values. Reject
unsupported versions with a compatibility message. Never silently truncate,
discard an extension, repair invalid data or claim evidence restoration.
Use a temporary export destination and atomic replacement where supported so a
failed write cannot damage a prior good file. File handling/UI/storage behavior
must be verified in the actual integrating application.
