# ADR-006-VALIDATION-PROFILES: Conservative RC profiles

Status: Accepted for UCF 1.0. See the [verification summary](../reports/VERIFICATION_SUMMARY.md). Profiles, limits and compatibility are unchanged.

## Decision
Require 1–5000 items. UUID: full hyphenated RFC variant 10xx, versions 1–8; no nil/max. Icon: ASCII [A-Za-z0-9_-]{1,100}. Namespace: at least two dot-separated [A-Za-z0-9_-]+ segments. Language: RFC 5646 well-formedness including grandfathered/private use; no registry lookup. Required title/label/reason text must not consist solely of Unicode White_Space. URL: ASCII RFC 3986 absolute HTTP(S), valid DNS/IPv4/bracketed IPv6 host, ports 1–65535, no userinfo/controls/backslashes/bad escapes. Extensions may contain opaque null; all numbers have exact mathematical safe-integer value, including 1.0/1e0 spellings.

## Context
The source leaves empty items and some lexical profiles implicit; sections may explicitly be empty. Extension JSON is opaque; core null remains prohibited.

## Alternatives considered
Empty checklists, online registries, permissive URLs, binary float rounding.

## Reasoning
Bounded, reversible choices without new workflow capabilities.

## Consequences
Syntax checking cannot verify language registry membership, URL reachability or factual references. No network checks.
