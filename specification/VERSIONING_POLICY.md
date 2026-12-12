# Versioning policy — normative

Release metadata: format version 1.0; release designation Stable. Format versioning is independent of publication dates and repository revision identifiers.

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


The existing lexical decisions are part of UCF 1.0. Format version 1.0 is distinct from tool and RC revisions. No migration utility is added in this version.
