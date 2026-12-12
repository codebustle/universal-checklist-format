# Changelog

## 1.0

Universal Checklist Format v1.0 Stable.

The initial private distribution snapshot `1ce6aef55762af1201602b54d7dad7e1945ab1a5` passed its 12-job automatic CI matrix (run `48795308867`, attempt 1). Subsequent tracked edits require CI on the resulting commit.

- Defines `.checklist` as UTF-8 JSON with reusable Templates and self-contained Runs. Simple and Advanced presentations share one data model.
- Includes the Draft 2020-12 JSON Schema and Python reference tools for strict parsing, full validation, serialization, and progress calculation.
- Ships eight example files, including sectioned and multilingual Templates and Runs with recorded execution state. Includes provider-independent AI guidance and application integration guides.
- Adapts the distribution completeness check to the standalone public file inventory and its licensing notices. All 74 test methods passed locally on the resulting distribution. See the [verification summary](reports/VERIFICATION_SUMMARY.md) for the scope of that run and the earlier source verification.
- Documents the material-specific [licensing scope](LICENSING.md) under MIT and CC BY 4.0.

## Earlier release candidates

### 1.0 RC2 — 2026-12-02

Bounded validation diagnostics, corrected handling for exact JSON zero and Not Applicable reason errors, and clarified the boundary between supplemental semantic checks and full validation. Aligned example identities with the Template and Run rules. Added regression coverage for these changes.

### 1.0 RC1 — 2026-12-02

Initial candidate covering the format specification, schema, reference validator, serializer, progress calculator, examples, and AI and integration guides.
