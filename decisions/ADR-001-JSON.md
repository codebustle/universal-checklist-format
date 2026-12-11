# ADR-001-JSON: JSON and platform independence

Status: Accepted for UCF 1.0. See the [verification summary](../reports/VERIFICATION_SUMMARY.md). Profiles, limits and compatibility are unchanged.

## Decision
Use strict UTF-8 RFC 8259 JSON and Draft 2020-12 schema.

## Context
Portable AI-generated documents must work offline across clients.

## Alternatives considered
XML, YAML, binary serialization.

## Reasoning
Broad tooling, small data model.

## Consequences
Strict parser adds duplicate-key, size/depth and Unicode checks beyond ordinary decoding.
