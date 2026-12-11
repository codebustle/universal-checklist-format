# ADR-007-EXTENSIONS-AND-PROGRESS: Extensions and progress

Status: Accepted for UCF 1.0. See the [verification summary](../reports/VERIFICATION_SUMMARY.md). Profiles, limits and compatibility are unchanged.

## Decision
Preserve unknown namespace objects, ignore for rendering. Equal-weight applicable counts, half-up rounding, 99 cap, undefined at zero applicable. Aggregate counts from supplied active Runs, excluding Templates.

## Context
Preserve metadata and avoid false completion.

## Alternatives considered
Discard unknown fields, weighted priorities, average percentages, all-N/A 100%.

## Reasoning
Lossless interchange and honest progress.

## Consequences
Extensions cannot override core semantics. Progress is not a safety/compliance assessment.
