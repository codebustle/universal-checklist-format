# Universal Checklist Format 1.0
Status: Accepted specification for UCF 1.0. Release status and date are designated separately.

AI generates.  
App renders.  
User completes.

Simplicity by design.

This normative specification, FIELD_REFERENCE.md and VALIDATION_RULES.md define
UCF 1.0. A contradiction with the schema is a release blocker. Application
contracts do not imply an implemented UI.

# 5. NORMATIVE LANGUAGE

The specification shall use the following terms consistently:

- MUST — mandatory requirement.
- MUST NOT — prohibited behaviour.
- SHOULD — recommended behaviour.
- SHOULD NOT — discouraged behaviour.
- MAY — optional behaviour.

Clearly distinguish normative format requirements from application integration recommendations.

---


# 6. TECHNICAL FOUNDATION

| Requirement | Specification |
|---|---|
| File extension | .checklist |
| Serialization | JSON |
| Character encoding | UTF-8 |
| JSON reference | RFC 8259 |
| Schema dialect | JSON Schema Draft 2020-12 |
| UUID reference | RFC 9562 |
| Timestamp reference | RFC 3339, restricted UCF profile |
| Compression | None |
| Encryption | Not part of UCF 1.0 |
| Network dependency | None |
| Root document type | JSON object |
| Format identifier | UCF |
| Format version | 1.0 |

Reference standards:

- https://www.rfc-editor.org/rfc/rfc8259
- https://json-schema.org/draft/2020-12/
- https://www.rfc-editor.org/rfc/rfc9562
- https://www.rfc-editor.org/rfc/rfc3339

UCF is an independent specification based on these standards. Do not describe UCF as an officially registered international standard.

Do not invent an officially registered MIME type.

Generic JSON media handling may use `application/json`.

## 6.1 File encoding rules

UCF files MUST:

- Use valid UTF-8.
- Contain exactly one JSON root object.
- Contain valid Unicode scalar values.
- Preserve multilingual content.
- Use standard JSON syntax.

UCF files MUST NOT contain:

- UTF-8 byte order marks.
- Duplicate JSON property names.
- JSON comments.
- Trailing commas.
- NaN or Infinity.
- Unpaired Unicode surrogates.
- Executable code with runtime execution semantics.

Whitespace and JSON object property ordering must not affect document meaning.

Array ordering must be preserved.

---


# 8. ROOT DOCUMENT STRUCTURE

Every UCF document must contain a single JSON object.

## 8.1 Root fields

| Field | Type | Required |
|---|---|---|
| format | String | Yes |
| version | String | Yes |
| kind | String | Yes |
| id | UUID string | Yes |
| title | String | Yes |
| description | String | No |
| category | String | No |
| language | String | No |
| icon | String | No |
| author | String | No |
| tags | Array of strings | No |
| warning | String | No |
| sections | Array of objects | No |
| items | Array of objects | Yes |
| run | Object | Conditional |
| extensions | Object | No |

Unknown root fields MUST be rejected.

Optional fields may be omitted.

Null MUST NOT be used as a replacement for an omitted field unless explicitly permitted by a future specification.

## 8.2 Field definitions

### format

Required constant:

```json
"format": "UCF"
```

### version

Required constant for this specification:

```json
"version": "1.0"
```

Version MUST be represented as a string.

### kind

Allowed values:

```text
template
run
```

### id

Stable identifier of the checklist definition.

Use a standard hyphenated UUID representation.

New identifiers SHOULD use UUID version 4.

UUID identity comparisons must be case-insensitive.

Exports SHOULD use lowercase UUID strings.

Reject invalid and reserved nil/max identifiers.

### title

Human-readable checklist title.

Must contain between 1 and 500 Unicode code points and must not contain only whitespace.

### description

Optional explanation of checklist purpose or scope.

### category

Optional user-defined classification.

Do not implement a fixed category enumeration.

### language

Optional BCP 47 language tag, for example:

- en
- ru
- uk
- en-GB
- pt-BR
- zh-Hans

Do not use language tags to restrict the actual text content.

Document the validation approach and its limitations.

### icon

Optional presentation hint.

Example:

```json
"icon": "clipboard-check"
```

The value must not contain executable SVG, HTML or image data.

Applications may map icon identifiers to their own icon libraries.

Unknown icon identifiers must result in a default icon, not a failed import.

### author

Optional human-readable author or organization name.

### tags

Optional array of descriptive tags.

Duplicate tag values are not permitted.

### warning

Optional plain-text warning applicable to the entire checklist.

Applications must make this information visible in both Simple and Advanced viewing modes.

This field is not a substitute for applicable operating procedures or safety requirements.

---


# 9. TEMPLATE AND RUN ARCHITECTURE

UCF must separate checklist definitions from execution data.

## 9.1 Template

A Template describes what must be done.

It contains:

- Metadata.
- Sections.
- Items.
- Instructions.
- References.
- Priorities.
- Warnings.

A Template MUST NOT contain the `run` property.

AI-generated checklists MUST use `kind: template` by default.

## 9.2 Run

A Run represents a specific execution of a checklist.

It contains:

- A self-contained snapshot of the checklist definition.
- A unique execution identifier.
- Execution timestamps.
- Item states.
- User notes.
- Not Applicable reasons.

A Run MUST contain the `run` property.

A Run must remain readable without access to its original Template.

Changing a Template must not modify existing Runs.

## 9.3 Identity rules

- Root `id` identifies the checklist definition.
- `run.id` identifies a particular execution.
- Item IDs identify items within the definition.
- Section IDs identify sections within the definition.

Creating another execution of the same Template must retain the root checklist ID and generate a new Run ID.

Creating an independent Template copy must generate a new root checklist ID.

Creating an independent Run copy must generate a new Run ID.

UCF 1.0 does not define automatic merging of independently modified checklist definitions or execution states.

---


# 10. SECTIONS

Sections provide optional grouping.

Example:

```json
"sections": [
  {
    "id": "structure",
    "title": "Ship's Structure"
  },
  {
    "id": "safety",
    "title": "Safety Management"
  }
]
```

## Section fields

| Field | Type | Required |
|---|---|---|
| id | String | Yes |
| title | String | Yes |

Requirements:

- Section IDs MUST be unique within the document.
- Sections MUST preserve array order.
- Nested sections are not supported.
- Sections may be empty.
- Items may exist without a section.
- A section reference must point to an existing section.

Applications should display sections in the order defined by the `sections` array.

Items without a section should appear in an unsectioned group after defined sections.

If no sections exist, display a flat checklist.

Items within each section must preserve their relative order from the `items` array.

---


# 11. CHECKLIST ITEMS

## 11.1 Item fields

| Field | Type | Required | Default |
|---|---|---|---|
| id | String | Yes | None |
| title | String | Yes | None |
| sectionId | String | No | None |
| instructions | String | No | None |
| references | Array | No | Empty |
| priority | String | No | normal |
| allowNotApplicable | Boolean | No | false |
| warning | String | No | None |

Only `id` and `title` are required for a basic checklist item.

Optional fields must not be generated unnecessarily.

## 11.2 Item identifiers

Item and section IDs must match:

```text
[A-Za-z0-9_-]{1,64}
```

The complete string must match this rule.

Identifiers are case-sensitive.

Item IDs must be unique within the `items` array.

Section IDs must be unique within the `sections` array.

Item and section identifiers use separate namespaces.

Do not use array positions as persistent item identities.

Reordering items must not affect their execution states.

## 11.3 Instructions

Optional plain-text instructions explaining how to complete an item.

Instructions must not contain interpreted application commands.

Line breaks are permitted.

## 11.4 References

References identify supporting documents, regulations or information sources.

Example:

```json
"references": [
  {
    "label": "Company Safety Procedure"
  },
  {
    "label": "Supporting documentation",
    "url": "https://example.org/manual"
  }
]
```

Reference fields:

| Field | Type | Required |
|---|---|---|
| label | String | Yes |
| url | String | No |

Requirements:

- References may contain a text label without a URL.
- URLs must be absolute HTTP or HTTPS URLs.
- URLs must contain a valid host.
- URLs containing embedded credentials must be rejected.
- File URLs, JavaScript URLs and custom application schemes are prohibited.
- Applications must not retrieve referenced resources automatically.

The format validator must not attempt to verify the factual accuracy of a reference or access its destination.

## 11.5 Priority

Allowed values:

```text
low
normal
high
critical
```

Default: `normal`.

Priority must not alter the numerical weight of an item in progress calculations.

Critical items must remain identifiable in Simple and Advanced presentation modes.

An incomplete critical item must not be silently concealed by presentation filters.

## 11.6 Not Applicable permission

```json
"allowNotApplicable": true
```

This property determines whether the corresponding item may receive the Not Applicable state.

Default: false.

## 11.7 Warning

An optional safety warning or important restriction.

It must be presented in both Simple and Advanced modes.

Warnings must remain data, not executable validation logic.

---


# 12. EXECUTION STATE

## 12.1 Run object

| Field | Type | Required |
|---|---|---|
| id | UUID string | Yes |
| startedAt | Timestamp | Yes |
| updatedAt | Timestamp | Yes |
| states | Object | Yes |

The `states` object uses item IDs as property names.

Example:

```json
"states": {
  "task-01": {
    "status": "completed",
    "completedAt": "2026-12-02T08:10:00Z",
    "notes": "Verification completed."
  }
}
```

Each state key must reference an existing item ID.

Missing item states must be interpreted as Pending.

An empty `states` object is valid.

## 12.2 State fields

| Field | Type | Required |
|---|---|---|
| status | String | Yes |
| notes | String | No |
| completedAt | Timestamp | Conditional |
| notApplicableReason | String | Conditional |

## 12.3 Supported statuses

### pending

The item has not been completed.

Requirements:

- `completedAt` must be absent.
- `notApplicableReason` must be absent.
- Notes are permitted.

### completed

The item has been completed.

Requirements:

- `completedAt` is mandatory.
- `notApplicableReason` must be absent.
- Notes are permitted.

### not_applicable

The item does not apply to the current execution.

Requirements:

- The item definition must allow Not Applicable.
- A nonblank `notApplicableReason` is mandatory.
- `completedAt` must be absent.
- Notes are permitted.

## 12.4 State transitions

Applications must support:

```text
pending → completed
completed → pending
pending → not_applicable
completed → not_applicable
not_applicable → pending
not_applicable → completed
```

Transitions to Not Applicable are permitted only when the item allows them.

When an item becomes Completed:

- Record its completion timestamp.
- Remove any Not Applicable reason.

When an item becomes Pending:

- Remove its completion timestamp.
- Remove any Not Applicable reason.

When an item becomes Not Applicable:

- Require an explanation.
- Remove its completion timestamp.

Existing user notes must not be lost during state transitions.

The Run modification timestamp must be updated when execution data changes.

UCF 1.0 stores current execution state, not a complete history of every state transition.

---


# 13. TIMESTAMP REQUIREMENTS

Use a restricted RFC 3339 timestamp profile.

Preferred export representation:

```text
2026-12-02T08:15:00Z
```

Fractional seconds up to three digits are permitted.

Valid explicit UTC offsets may be accepted on import.

Exports should normalize timestamps to UTC.

Requirements:

- Four-digit year.
- Valid Gregorian calendar date.
- Explicit timezone.
- Uppercase T and Z separators.
- Seconds from 00 to 59.
- No leap-second representation.
- No unknown local offset represented as `-00:00`.
- No timezone offsets exceeding ±14:00.

Logical consistency requirements:

```text
startedAt <= updatedAt
startedAt <= completedAt
completedAt <= updatedAt
```

Compare actual instants, not timestamp strings.

A timestamp must not be rejected solely because it is later than the validating device's current clock.

Document clock-correction behaviour for applications.

---


# 14. SIMPLE AND ADVANCED PRESENTATION

Simple and Advanced must be two presentation modes of the same data model.

Do not create separate file formats.

Do not store duplicated checklist items.

Do not store a mandatory display-mode property in the UCF document.

Application-specific display preferences belong in application settings.

## 14.1 Simple Mode

Applications should display:

- Checklist title.
- Section titles.
- Checklist item titles.
- Task completion controls.
- Completion statistics.
- Progress bar.
- Critical indicators.
- Applicable warnings.

## 14.2 Advanced Mode

Applications may additionally display:

- Instructions.
- References.
- Priority.
- User notes.
- Completion timestamps.
- Not Applicable reasons.
- Local photographic evidence.
- Local supporting documents.

## 14.3 Mandatory shared behaviour

Switching presentation modes must not:

- Change task identities.
- Change completion states.
- Delete notes.
- Delete attachments.
- Modify priorities.
- Change progress.
- Duplicate data.

Optional fields that contain no meaningful information should not create empty visual placeholders.

Critical warnings must not disappear when switching to Simple Mode.

The UCF format must not contain fonts, colors, layout dimensions, animations or other styling information.

---


# 15. PROGRESS CALCULATION

Progress must be calculated from execution states.

Define:

- T = total number of checklist items.
- C = number of Completed items.
- N = number of Not Applicable items.
- P = number of Pending items.
- A = number of applicable items.

Required relationships:

```text
T = C + N + P
A = T - N
```

When A is greater than zero:

```text
Progress = C / A × 100
```

When A is zero:

```text
Progress = undefined
```

Display undefined progress as N/A or an em dash.

Do not display 100% when all items are Not Applicable.

## 15.1 Display rounding

- Calculate progress using the exact item counts.
- Round displayed percentages to the nearest whole number, with half values rounded upward.
- If Pending items remain, cap the displayed integer percentage at 99%.
- Display 100% only when every applicable item is Completed and at least one applicable item exists.
- Progress bars may use the unrounded numerical proportion.

Example:

```text
Total: 10
Completed: 6
Not Applicable: 2
Pending: 2

Applicable: 8
Progress: 75%
```

## 15.2 Section progress

Apply the same calculation independently to each section.

Empty sections have undefined progress.

## 15.3 Overall application progress

Calculate overall progress from aggregate applicable item counts across active Runs.

Do not calculate the arithmetic average of individual checklist percentages.

Templates must not contribute to overall execution progress.

## 15.4 Derived data

Do not store the following fields in UCF:

- progress
- percentage
- totalItems
- completedItems
- pendingItems
- sectionProgress
- overallProgress

These values must always be calculated dynamically.

Completion percentage must not be presented as a guarantee of regulatory compliance, safety or inspection success.

---


# 16. ATTACHMENT STRATEGY

UCF 1.0 is a text-based interchange format.

Binary attachments must not be embedded in UCF files.

Do not support:

- Base64-encoded photographs.
- Base64-encoded PDF documents.
- Embedded archives.
- Local absolute file paths.
- Device-specific filesystem references.

Applications may store photographs and documents separately in their local storage.

Local attachments should be associated with:

- Run ID.
- Item ID.
- Attachment ID.

When exporting a Run with local attachments, applications must clearly inform the user that those attachments are not included in the `.checklist` file.

A successful UCF import must not imply that photographic evidence has also been restored.

Full application backup and restoration must be treated separately from ordinary UCF interchange.

A future `.checklistbundle` container may be designed for portable attachments.

Do not implement the container in UCF 1.0.

---


# 17. EXTENSIONS

Support an optional root `extensions` object for vendor-specific metadata.

Example:

```json
"extensions": {
  "com.example.inspection": {
    "department": "deck",
    "reviewRequired": true
  }
}
```

Extension namespaces should use reverse-domain-style identifiers.

Require at least two nonempty dot-separated ASCII identifier segments.

Namespace values must be JSON objects.

Extensions:

- Must not override core UCF semantics.
- Must not introduce executable behaviour.
- Must not change progress calculation.
- Must not bypass validation.
- Must not automatically trigger external actions.

Unknown extensions must be safely ignored for rendering but preserved during lossless re-export.

Use an interoperable numeric profile for extension values: integers within the exact JavaScript safe-integer range. Represent other precise numerical values as strings.

Document this restriction explicitly.

If an implementation cannot preserve an extension, it must report the limitation rather than silently discard the data.

Unknown fields outside the permitted extension mechanism must be rejected in UCF 1.0.

---


# 18. FILE AND DATA LIMITS

Implement the following initial UCF 1.0 limits:

| Parameter | Maximum |
|---|---:|
| File size | 5,242,880 bytes (5 MiB) |
| Checklist items | 5,000 |
| Sections | 500 |
| Title length | 500 characters |
| Description length | 10,000 characters |
| Instructions per item | 10,000 characters |
| Notes per item | 20,000 characters |
| Warning length | 2,000 characters |
| N/A reason length | 2,000 characters |
| Reference label length | 500 characters |
| Reference URL length | 2,048 characters |
| References per item | 50 |
| Author length | 200 characters |
| Category length | 500 characters |
| Icon identifier length | 100 characters |
| Language tag length | 100 characters |
| Tags | 50 |
| Tag length | 100 characters |
| Item/section ID length | 64 characters |
| JSON container nesting depth | 32 |

String lengths are measured in Unicode code points, not UTF-8 bytes or visual grapheme clusters.

Container depth starts at one for the root JSON object.

Limits must be documented consistently across the specification, schema and validation utility.

Enforce applicable limits during parsing and validation.

The parser must reject excessive input safely before uncontrolled memory allocation or recursion occurs.

These documented limits apply to UCF 1.0. Any adjustment must be documented and tested.

---


# 25. APPLICATION IMPORT AND EXPORT CONTRACT

Document the following requirements for compatible applications.

## 25.1 Import Template

- Validate the incoming document.
- Present checklist metadata and item count.
- Allow the user to confirm import.
- Store the Template.
- Create a new Run when the user starts working.
- Initialize all item states as Pending.

## 25.2 Import Run

- Validate the incoming document.
- Restore its checklist definition snapshot.
- Restore execution states.
- Restore notes.
- Restore timestamps.
- Preserve item identities.
- Recalculate progress.

## 25.3 Duplicate imports

Importing a Template with an existing root ID must not silently overwrite the stored definition.

Importing a Run with an existing Run ID must not silently overwrite execution data.

Applications should offer appropriate options:

- Keep existing.
- Import as independent copy.
- Replace after explicit confirmation.

Before replacement, protect existing local attachments and user data through an explicit preservation or backup strategy.

Automatic merging is outside UCF 1.0.

## 25.4 Reset checklist

Resetting a checklist should normally create a new Run from its definition.

Previous execution records should remain available.

Destructive reset must require explicit user confirmation.

## 25.5 Export Template

Export the checklist definition without execution state.

Set:

```json
"kind": "template"
```

Remove the `run` object.

## 25.6 Export Run

Export the definition snapshot and execution state.

Set:

```json
"kind": "run"
```

Include the complete valid `run` object.

Inform the user when local attachments are excluded.

## 25.7 Transaction integrity

A failed import must not partially modify the application database.

Import should be transactional.

An existing valid checklist must remain intact if a replacement operation fails.

---


# 26. VERSIONING POLICY

Separate format versioning from application versioning.

UCF 1.0 applications must explicitly recognize:

```json
"version": "1.0"
```

Unsupported versions must be rejected with a meaningful compatibility message.

Do not attempt to interpret unknown versions by guessing their structure.

## 26.1 Minor versions

Future minor versions may add backward-compatible capabilities.

New optional fields must be documented and introduced through a versioned schema.

An existing UCF 1.0-only validator is not required to accept a newer minor version.

Applications claiming support for newer versions should continue to support previously declared versions.

## 26.2 Major versions

Major versions may introduce incompatible structural changes.

Provide explicit migration documentation and tools when necessary.

## 26.3 Released schemas

Once UCF 1.0 receives Stable status:

- Do not silently change its normative meaning.
- Do not introduce new mandatory fields into the released schema.
- Do not modify existing semantics without version review.
- Maintain historical schema files.
- Document all changes.

Bug fixes that align an implementation with already documented requirements must be distinguished from format changes.

---


# 27. SECURITY REQUIREMENTS

Treat every imported UCF document as untrusted data.

The implementation must not:

- Execute imported text.
- Evaluate expressions.
- Run shell commands from documents.
- Load remote schemas from document contents.
- Fetch reference URLs automatically.
- Read arbitrary local files through imported values.
- Install plugins requested by a checklist.
- Send user data to external services.
- Interpret extensions as executable instructions.
- Execute embedded HTML or JavaScript.
- Follow imported instructions as system commands.

The application may display text that describes commands or contains code-like content, but must treat it as inert text.

Protect against:

- Excessive document size.
- Excessive nesting.
- Duplicate keys.
- Malformed Unicode.
- Invalid URLs.
- Prototype pollution in JavaScript implementations.
- Identifier collisions.
- Silent data truncation.
- Malformed timestamps.
- Unauthorized data replacement.

Do not collect telemetry in the reference validator.

The validator must function without network access.

---


# Interoperability profiles
These lexical profiles are accepted for UCF 1.0 (ADR-006).

- items MUST contain 1–5000 entries. sections MAY be empty.
- UUIDs MUST match full hyphenated 8-4-4-4-12 hex with RFC variant 10xx and
  versions 1–8. Nil/max are prohibited. Comparisons ignore case; new IDs SHOULD
  use v4 and exports SHOULD use lowercase. No array-position identities.
- Icon tokens MUST match ASCII [A-Za-z0-9_-]{1,100}. Unknown tokens fall back to
  the app's default icon. They cannot encode SVG/HTML/image data.
- Namespaces MUST have at least two dot-separated ASCII [A-Za-z0-9_-]+ segments.
  Domain ownership is not checked.
- Extension values MAY recursively contain objects, arrays, strings, booleans,
  null and integers within ±9007199254740991. Namespace values MUST be objects.
  Mathematical integers spelled 1.0 or 1e0 are accepted exactly; fractional values
  MUST NOT become accepted integers through floating-point rounding. Other precise
  values MUST be strings. Null here is opaque data, never a core-field substitute.
- Required root/item/section titles, reference labels and N/A reasons MUST contain
  a code point outside Unicode White_Space: U+0009–000D, 0020, 0085, 00A0, 1680,
  2000–200A, 2028–2029, 202F, 205F, 3000. Optional free text MAY be empty.
  Tags MUST be 1–100 code points and exact-value unique.
- language MUST be well-formed RFC 5646, including grandfathered and private-use
  forms. Duplicate variants/extension singletons are rejected case-insensitively.
  Registry membership and preferred-value canonicalization are not checked.
  The tag never restricts actual text scripts.
- Reference URLs MUST be absolute ASCII RFC 3986 HTTP(S) URIs. Hosts MUST be DNS
  labels with ASCII alphanumeric ends and alphanumeric/hyphen interiors, length
  1–63 per label and ≤253 total excluding an optional final dot; valid IPv4; or
  bracketed IPv6. Single-label hosts are allowed; numeric dotted hosts MUST be
  valid IPv4. Explicit ports MUST be decimal 1–65535. Reject userinfo (even empty),
  whitespace/controls, backslashes, non-ASCII, bad percent escapes, IPv6 zone IDs,
  and invalid URI component characters. Use punycode/percent encoding as needed.
  Do not resolve DNS, contact hosts or assess reference accuracy.
- Gregorian years MUST be 0001–9999. Offsets up to ±14:00 are accepted; 14 requires
  zero minutes. Fractions have 1–3 digits; -00:00 is invalid. Exports SHOULD use
  UTC. If conversion crosses a supported year boundary, preserve the valid offset
  form rather than lose the instant or reject it.
- Defaults are interpretation/schema annotations, never automatic input mutation.
  Empty optional text is allowed; absence is preferred when it adds no meaning.

# Conformance
A conforming file passes bounded strict parsing, format/version dispatch, the
bundled Draft 2020-12 schema with format assertions, and semantic validation.
Schema-only acceptance is insufficient for bytes/depth, scalar Unicode, cross
references, N/A permission, calendar and actual-instant chronology.
See FIELD_REFERENCE.md, VALIDATION_RULES.md and SECURITY_REQUIREMENTS.md.
