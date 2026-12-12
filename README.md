# Universal Checklist Format

Universal Checklist Format (UCF) is an open, platform-neutral file format for moving checklists from the tools that create them to the apps people use to complete them. A `.checklist` file carries structured tasks an app can render and, for a checklist already underway, the state it needs to resume the work.

**AI generates.**\
**App renders.**\
**User completes.**

*Simplicity by design.*

UCF 1.0 Stable defines the format described by this specification and its reference materials.

Each `.checklist` file is one UTF-8 JSON object. Write it by hand, export it from your own software, or generate it with an AI tool of your choice. Compatible apps can read and write the files offline.

[Specification](specification/UCF-1.0.md) · [JSON Schema](schema/ucf-v1.0.schema.json) · [AI prompt](ai/GENERATION_PROMPT.md) · [Integration guide](integration/IMPLEMENTATION_GUIDE.md)

## Create and validate a checklist

Save the following as `packing.checklist` in the root of a local copy of this project. This Template has one item and uses only the required fields. Give each new checklist definition its own UUID.

```json
{
  "format": "UCF",
  "version": "1.0",
  "kind": "template",
  "id": "0266780b-3fed-4b8f-9ae6-7297d68723f1",
  "title": "Weekend packing",
  "items": [
    { "id": "pack-charger", "title": "Pack a phone charger" }
  ]
}
```

On macOS or Linux, use Python 3.11–3.14 from the project root.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r tools/requirements.txt
.venv/bin/python -m tools.validate packing.checklist
```

On Windows PowerShell, with the Python launcher and Python 3.11 installed, select that supported version explicitly:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r tools/requirements.txt
.\.venv\Scripts\python.exe -m tools.validate packing.checklist
```

An exit code of `0` means every selected file is valid. Add `--json` for machine-readable results. Validation runs offline after [dependency setup](tools/DEPENDENCIES.md), which also covers installation from a local wheelhouse.

## Templates, Runs, and views

A **Template** is the reusable definition of a checklist. It can carry optional sections, instructions, references, priorities, and warnings. A **Run** records one execution. It contains its own snapshot of the definition, an execution ID, and item states with any recorded notes, completion timestamps, and Not Applicable reasons. A Run remains readable on its own. Later edits to the Template leave existing Runs intact.

Simple and Advanced are presentation modes over the same data. An app can show a compact list in Simple mode and surface more detail in Advanced mode. Warnings and critical indicators remain visible in both, and switching views preserves the same item identities, state, and calculated progress.

Explore the [example files](examples/README.md), including an [in-progress Run](examples/in-progress.checklist) and a [multilingual Template](examples/multilingual.checklist).

## Generate a checklist with AI

Give your AI tool the [reusable generation prompt](ai/GENERATION_PROMPT.md), the linked specification and schema, and a request such as “Create a weekend packing checklist for a train trip.” Ask for a Template when planning work. Save the returned JSON alone as a `.checklist` file if the tool returns text, then validate the exact file you intend to import.

The [generation guide](ai/AI_GENERATION_GUIDE.md) covers optional fields, supplied execution evidence, and how to report validation. See the [example requests](ai/EXAMPLE_REQUESTS.md) for ways to specify language, grouping, and detail.

## Integrate UCF

Start with the [implementation guide](integration/IMPLEMENTATION_GUIDE.md) and [import/export contract](integration/IMPORT_EXPORT_GUIDE.md). The [Python reference tools](tools/) include a parser, validator, serializer, and progress calculator. The format is language-independent, so you can implement the same rules in your own stack.

Full validation combines bounded, strict JSON parsing, explicit format and version checks, Draft 2020-12 JSON Schema validation with format assertions, and semantic checks. For example, a section reference must resolve to a section in the same file. Use the [validation rules](specification/VALIDATION_RULES.md) and [field reference](specification/FIELD_REFERENCE.md) when building your own validator. Preserve unknown namespaced extensions when re-exporting and keep binary attachments in application storage.

A UCF 1.0 file declares `"version": "1.0"` as a string. Reject unsupported versions explicitly and consult the [versioning policy](specification/VERSIONING_POLICY.md) when adding support for further versions.

The schema's canonical `$id` is `https://github.com/codebustle/universal-checklist-format/blob/main/schema/ucf-v1.0.schema.json`. It identifies the schema; the GitHub HTML view is not a raw JSON download endpoint. The reference validator loads the bundled `schema/ucf-v1.0.schema.json` locally and does not retrieve remote schemas. The raw JSON retrieval address is `https://raw.githubusercontent.com/codebustle/universal-checklist-format/main/schema/ucf-v1.0.schema.json`. The retrieval address and canonical identifier serve different purposes; offline validation uses the bundled schema, not a network request.

## Verification

All 74 test methods passed locally on the standalone distribution. The initial private distribution snapshot `1ce6aef55762af1201602b54d7dad7e1945ab1a5` subsequently passed its 12-job automatic CI matrix on Linux, Windows and macOS Intel with Python 3.11–3.14 (run `48795308867`, attempt 1). Those CI results apply only to that snapshot; later tracked edits require CI for their exact commit. The [verification summary](reports/VERIFICATION_SUMMARY.md) distinguishes those records from the earlier independent functional and resource assessments. Verification of output from external AI providers, independent two-way interoperability, and native or web clients remains open.

## Contributing and licensing

See the [contribution guide](CONTRIBUTING.md) before proposing format changes. Run the full set of checks listed in the [validation workflow](.github/workflows/validate.yml) before submitting changes.

The [MIT License](LICENSES/MIT.txt) covers the reference tools, schema, examples, tests, configuration, and reusable code, JSON, and command snippets in documentation. [CC BY 4.0](LICENSES/CC-BY-4.0.txt) covers the specification prose, documentation, and AI prompts, subject to the snippet exception and applicable third-party terms. See the [licensing scope](LICENSING.md).

Copyright (c) 2026 Codebustle · [Codebustle on GitHub](https://github.com/codebustle)
