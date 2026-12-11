# ADR-002-TEMPLATE-AND-RUN: Template and Run separation

Status: Accepted for UCF 1.0. See the [verification summary](../reports/VERIFICATION_SUMMARY.md). Profiles, limits and compatibility are unchanged.

## Decision
Runs contain a definition snapshot and current state; Templates contain no run.

## Context
Definition edits must not corrupt prior execution.

## Alternatives considered
Shared mutable definition, state-only file.

## Reasoning
Snapshots remain readable without their original Template.

## Consequences
New run IDs, immutable snapshot separation; no merge or historical event log.
