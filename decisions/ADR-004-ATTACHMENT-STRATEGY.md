# ADR-004-ATTACHMENT-STRATEGY: Attachments

Status: Accepted for UCF 1.0. See the [verification summary](../reports/VERIFICATION_SUMMARY.md). Profiles, limits and compatibility are unchanged.

## Decision
Keep evidence outside UCF, keyed by Run/item/attachment IDs; no bundle.

## Context
Portable text must not expose device paths or embed binary evidence.

## Alternatives considered
Base64, absolute paths, archive container.

## Reasoning
Simple bounded interchange.

## Consequences
Export discloses evidence exclusion; full backup is separate.
