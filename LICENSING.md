# Licensing scope and attribution

Copyright (c) 2026 Codebustle

Public attribution name: [Codebustle](https://github.com/codebustle).

## Scope and precedence

The licenses below apply to the original project material included in this
distribution. They are category-specific grants, not an option to choose either
license for any file. Third-party terms take precedence for third-party material;
the embedded-snippet exception below then takes precedence over a documentation
file's default license. No existing third-party notice is removed or replaced.

### MIT software and reusable examples

The complete [MIT License](LICENSES/MIT.txt) applies to:

- `tools/`: reference implementation, CLI tools, Python package files and
  `requirements.txt`; **except `tools/DEPENDENCIES.md`**, which is documentation.
- `schema/`: the UCF JSON Schema and reusable schema material.
- `examples/`: `.checklist` example files; **except `examples/README.md`**, which
  is documentation.
- `tests/`: test source, helper code, expected-results data, valid and invalid
  fixtures, and encoded malformed-input fixtures.
- Repository/build/development/CI configuration: `pyproject.toml`, `.gitattributes`,
  `.gitignore`, and `.github/workflows/validate.yml`.
- Reusable software, command examples, JSON/checklist examples, JSON Schema
  fragments, and implementation snippets embedded in any documentation file,
  including the specification, integration guides, AI guides, prompts, and ADRs.
  This exception covers the reusable example/snippet itself, not the surrounding
  prose or an entire document merely because it contains code blocks.

### CC BY 4.0 documentation

The complete [CC BY 4.0 legal code](LICENSES/CC-BY-4.0.txt) applies to original
documentation, subject to the MIT snippet exception above:

- Root documentation: `README.md`, `CHANGELOG.md`, `CONTRIBUTING.md`, and
  `SECURITY.md`.
- All specification prose in `specification/`.
- All integration documentation in `integration/`.
- AI documentation, example request prose, and the reusable natural-language
  generation prompt in `ai/`. A natural-language prompt is documentation, not
  MIT software merely because it is reusable or shown in a code block.
- All architectural decision records in `decisions/`.
- The public verification summary `reports/VERIFICATION_SUMMARY.md` and the
  documentary licensing inventory `reports/LICENSING_SCOPE.json`. An inventory's
  JSON serialization does not make it a reusable software/example snippet.
- `examples/README.md` and `tools/DEPENDENCIES.md`.
- The original explanatory text in `LICENSE.md`, this `LICENSING.md`, and approved
  licensing scope/inventory documentation, including the complete per-file
  [scope inventory](reports/LICENSING_SCOPE.json). The inventory is CC BY 4.0
  documentation; reusable software/JSON examples embedded within it retain the
  MIT snippet exception. Reproduced canonical legal texts are not relicensed as
  project-authored documentation.

These categories cover the distribution's software, examples, fixtures,
configuration, and original documentation. A future material type outside these
categories requires an explicit scope decision; directory placement alone does
not authorize relicensing third-party content.

### Canonical legal texts

- `LICENSES/MIT.txt` contains the complete MIT license body from the
  [Open Source Initiative](https://opensource.org/license/mit), with the approved
  project copyright notice.
- `LICENSES/CC-BY-4.0.txt` is an unmodified copy of the complete official
  [Creative Commons legal text](https://creativecommons.org/licenses/by/4.0/legalcode.txt).

These files are legal-text carriers. Do not treat the Creative Commons license
text as Codebustle-authored material or alter its terms through the scope rules.
The full applicable license controls; summaries here do not replace it or add
conditions to its grant.

## Reuse and attribution

For MIT material, retain the copyright and permission notices as required by the
MIT License. This includes reusable snippets copied out of documentation.

For CC BY 4.0 material, credit **Codebustle**, retain supplied copyright, license,
and warranty-disclaimer notices, link to the license and to the source material
where reasonably practicable, and indicate modifications while retaining previous
modification indications as required by the license. Attribution may be supplied
in a reasonable manner appropriate to the medium and context. For example:

> Universal Checklist Format, Copyright (c) 2026 Codebustle
> (https://github.com/codebustle), CC BY 4.0
> (https://creativecommons.org/licenses/by/4.0/). Changes: describe modifications.

When sharing material, include its actual source URI where reasonably practicable;
the attribution profile above does not replace that source URI. Do not imply
endorsement. Both licenses contain warranty disclaimers and liability limitations;
see their complete terms.

## Rights and third-party material

To the best of Codebustle's knowledge, Codebustle owns or is authorized to license
the original material within this scope, subject to applicable law and third-party
rights. This is not a claim to rights Codebustle does not hold or cannot grant.

Referenced standards, external libraries, GitHub Actions, quoted third-party
material, and other third-party works retain their respective licenses and
notices. Merely referencing or depending on them does not place them under this
distribution's MIT or CC BY 4.0 grants. Consult dependency distributions for their
license terms; `tools/DEPENDENCIES.md` documents dependencies but is not a substitute
for their license notices. These grants do not relicense trademarks or imply
endorsement by third parties.

Only the files included in this distribution and listed in its licensing inventory
are within the package's scope. Excluded materials are not incorporated by
reference or made available under these notices.

This documentation creates no contributor license agreement, copyright assignment,
or new contributor rights policy.
