# Provider-independent UCF generation
UCF is data, not an AI-provider API or application scripting language.
Use [the normative specification](../specification/UCF-1.0.md) and the bundled
schema; see [all fields and limits](../specification/FIELD_REFERENCE.md).
No provider, cloud, model name or account is required.

## Generate a Template
Return exactly one UTF-8 JSON object as a .checklist file when file creation is
available. Otherwise return JSON without extra prose in the data. Required root:
format "UCF", version string "1.0", kind "template", a new hyphenated RFC UUID
(prefer v4), title (1–500 code points), and items (1–5000). Each item needs only
id and title. Use unique stable ASCII [A-Za-z0-9_-]{1,64} IDs, not mutable positions.
UUID variants/versions, all text limits and optional metadata follow the field
reference. Preserve requested language and technical terms. Text may contain
multiple scripts; language is optional and does not restrict content.

Prefer short, clear actionable tasks with no duplicates. Omit metadata that adds
no value. Use ordered sections only when grouping helps; section IDs are unique
and every sectionId points to an existing section. Items without a section remain
valid. No nesting, dependencies, formulas, styling or embedded binary evidence.

## Advanced metadata
Use instructions for plain-text task guidance, references for supplied/reliable
supporting sources, and category/tags/author only when useful. A reference needs
a nonblank label; its optional URL must be absolute credential-free HTTP(S) under
the UCF URL profile. Never invent regulatory citations or treat links as verified.

Choose normal priority by default, high for important work, critical for a task
whose omission merits a persistent critical indicator; priority never weights
progress. Include applicable root/item warnings in plain text. Do not assert
safety or compliance from completion percentages. Allow N/A only when legitimate
inapplicability is plausible; default is false and execution requires a reason.

## Execution honesty
Generate Templates by default, with no run object, states, notes or completion
timestamps. Do not invent verification results or mark tasks complete without
supplied evidence or explicit direction. If a Run is expressly requested with
sufficient supplied execution data, preserve the definition root ID, use a fresh
Run UUID and valid restricted timestamps; never guess missing evidence. If
necessary, provide a Template and explain missing execution data outside the file.

## Validate the result
Generation is not validation. If the reference validator is available, run:
```sh
python -m tools.validate generated.checklist --json
```
Only report "validated" after successful strict parsing, schema and semantic checks
on the exact bytes delivered. If no validator is available, label the output
"generated; validation not performed" outside the JSON. Correction of generated
output is the generator's job; the validator does not silently repair files.

Common mistakes: numeric version, unknown core fields, display mode/progress fields,
duplicated IDs/keys, blank titles, markdown inside the JSON file, run state in a
Template, timestamps without timezones, N/A without permission/reason, local paths,
HTML UI, base64 evidence, fractional/unsafe extension numbers and fabricated links.
Maximum size 5 MiB, container depth 32. Optional namespaces must be ASCII dot
segments and object-valued; do not use extensions to bypass core rules.
Unknown extensions are preserved and ignored for rendering.

This guide/prompt can inform a future Checklist Generator Skill. No Skill is
implemented or published here. Cross-provider generation quality requires actual
provider-produced files and tool validation; reference examples are not that test.
