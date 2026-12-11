# Field reference — normative
All core objects reject unknown fields. Core null is invalid; omit optional fields.
Lengths count Unicode code points, not bytes or grapheme clusters.
Identifiers match [A-Za-z0-9_-]{1,64} in full and are case-sensitive.
Item/section namespaces are separate; each is unique within its array.

| Object | Field | Type | Required | Constraints/default |
|---|---|---|---|---|
| root | format | string | Yes | UCF |
| root | version | string | Yes | 1.0 string |
| root | kind | string | Yes | template or run |
| root | id | UUID | Yes | 36 chars; full UUID profile |
| root | title | string | Yes | 1–500; nonblank |
| root | description | string | No | 0–10000 |
| root | category | string | No | 0–500; unrestricted classification |
| root | language | string | No | 1–100; well-formed BCP 47 |
| root | icon | string | No | 1–100; ASCII token |
| root | author | string | No | 0–200 |
| root | tags | string[] | No | ≤50; entries 1–100; unique |
| root | warning | string | No | 0–2000; visible in both modes |
| root | sections | section[] | No | 0–500; ordered |
| root | items | item[] | Yes | 1–5000; ordered |
| root | run | run object | kind=run | Forbidden in Template |
| root | extensions | object | No | Namespace keys; object values |
| section | id | string | Yes | 1–64; full ASCII identifier |
| section | title | string | Yes | 1–500; nonblank |
| item | id | string | Yes | 1–64; full ASCII identifier |
| item | title | string | Yes | 1–500; nonblank |
| item | sectionId | string | No | Existing section ID |
| item | instructions | string | No | 0–10000; plain text; multiline |
| item | references | reference[] | No | 0–50; default empty |
| item | priority | string | No | low/normal/high/critical; default normal |
| item | allowNotApplicable | boolean | No | Default false |
| item | warning | string | No | 0–2000; visible in both modes |
| reference | label | string | Yes | 1–500; nonblank |
| reference | url | string | No | 1–2048; HTTP(S) URL profile |
| run | id | UUID | Yes | Unique execution UUID |
| run | startedAt | timestamp | Yes | Restricted RFC 3339 |
| run | updatedAt | timestamp | Yes | ≥startedAt and completions |
| run | states | object | Yes | Existing item IDs → state; missing=Pending |
| state | status | string | Yes | pending/completed/not_applicable |
| state | notes | string | No | 0–20000; preserve on transitions |
| state | completedAt | timestamp | completed only | Mandatory for completed; otherwise forbidden |
| state | notApplicableReason | string | N/A only | 1–2000 nonblank; otherwise forbidden |

File limit: 5,242,880 UTF-8 bytes. Root container depth is 1; maximum is 32.
Object property order is irrelevant; array order is semantic.
All strings and member names must be Unicode scalar values. No BOM, duplicate
keys, comments, trailing commas, NaN, Infinity, trailing content or multiple roots.
Extension recursive JSON is subject to the same file/depth/scalar constraints
and the safe-integer profile. See UCF-1.0.md for full lexical and application rules.
