# ADR-005-VERSIONING: Explicit dispatch

Status: Accepted for UCF 1.0. See the [verification summary](../reports/VERIFICATION_SUMMARY.md). Profiles, limits and compatibility are unchanged.

## Decision
Accept exactly UCF and string version 1.0; preserve released schemas.

## Context
Strict unknown core fields require versioned changes.

## Alternatives considered
Guess compatibility, ignore unknown core fields.

## Reasoning
Prevent silent misinterpretation/data loss.

## Consequences
Future versions require explicit schema and migration review.
