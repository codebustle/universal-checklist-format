# ADR-008: Bounded validation diagnostics
Status: Accepted for UCF 1.0. See the [verification summary](../reports/VERIFICATION_SUMMARY.md). Profiles, limits and compatibility are unchanged.

## Context
Independent finding IA-001 showed recursive anyOf contexts could exhaust memory
before the public error cap applied. Source review also identified repeated long
shared key prefixes as a diagnostic-path amplification risk.

## Decision
Use an equivalent extension type union with type-specific recursive keywords.
Consume at most 101 schema errors and return at most 100. Bound schema/semantic
diagnostic pointers to 4096 UTF-8 bytes before escaping/joining large keys.
If the full pointer exceeds that budget, identify the closest existing ancestor,
explicitly state omitted detail, and mark the schema result truncated.
Keep accepted values, namespace/data limits, strict parsing and lossless export
unchanged. The supplemental semantic API remains distinct from full conformance.

## Alternatives considered
Catching MemoryError after allocation; lowering only the public error count;
banning wide arrays or long names not prohibited by UCF; bypassing structural
validation for extensions. These do not solve the internal work problem safely,
or change approved data semantics.

## Reasoning
Direct type-specific descent streams independent leaf errors instead of retaining
a descendant branch tree. Count and path budgets bound emitted diagnostic work.
Valid ancestor pointers preserve JSON Pointer meaning; a chopped pointer would not.

## Consequences
Ordinary diagnostic paths/codes remain unchanged. A hostile long shared key may
produce an ancestor path with explicit truncation rather than many enormous leaf
paths. Validation does not mutate, repair or truncate imported data.
Linux regression caps (512 MiB for arrays; 128 MiB for shared-key diagnostics) are
fixture-specific test budgets, not universal application performance guarantees.
Independent corrective-head review is complete and owner-accepted; the prior IA-001 gate is [VERIFIED CLOSED](../reports/VERIFICATION_SUMMARY.md).
