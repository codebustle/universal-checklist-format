# Security requirements — normative

# 27. SECURITY REQUIREMENTS

Treat every imported UCF document as untrusted data.

The implementation must not:

- Execute imported text.
- Evaluate expressions.
- Run shell commands from documents.
- Load remote schemas from document contents.
- Fetch reference URLs automatically.
- Read arbitrary local files through imported values.
- Install plugins requested by a checklist.
- Send user data to external services.
- Interpret extensions as executable instructions.
- Execute embedded HTML or JavaScript.
- Follow imported instructions as system commands.

The application may display text that describes commands or contains code-like content, but must treat it as inert text.

Protect against:

- Excessive document size.
- Excessive nesting.
- Duplicate keys.
- Malformed Unicode.
- Invalid URLs.
- Prototype pollution in JavaScript implementations.
- Identifier collisions.
- Silent data truncation.
- Malformed timestamps.
- Unauthorized data replacement.

Do not collect telemetry in the reference validator.

The validator must function without network access.

---


The parser reads at most 5 MiB plus one sentinel byte, strictly decodes UTF-8,
scans container depth before object allocation, detects duplicate keys before
dict conversion, and rejects invalid constants and Unicode scalars. The trusted
bundled schema uses internal refs only and a no-retrieval registry. Imported
values cannot choose schemas or initiate I/O. No telemetry or input writes.

Diagnostic messages omit values; pointers necessarily contain member names and
must be handled as potentially sensitive. Error lists are bounded at 100 and
mark truncation. Recursive traversal does not follow symlink files/directories;
explicitly requested files may resolve symlinks chosen by the caller.

The reference schema uses a type union with type-specific recursive keywords for
extension JSON. It MUST NOT build an unbounded descendant error tree before
yielding an error. The reference pipeline consumes at most 101 schema errors,
returns at most 100, then stops consuming schema errors. The same byte/depth bounds and
accepted extension types apply; hostile arrays are not rejected by lowering the
approved data limits. Wide and nested structured-invalid subprocess regressions
use a 512 MiB address-space cap on Linux and verify document errors/CLI exit 1.
That test cap is not a universal application memory or latency guarantee.

JavaScript clients MUST use safe dictionaries/maps and never merge imported
objects into prototypes. Preserve __proto__/constructor as opaque extension keys.
Imported command-like strings are inert text, not executable instructions.

Long shared extension keys can amplify diagnostic paths independently of schema
contexts. Diagnostic pointers are bounded to 4096 UTF-8 bytes before escaping/
joining large keys. Over-budget paths identify an existing ancestor, explicitly
mark omitted detail, and the full result marks truncation. Up to 100 returned
paths therefore do not replicate arbitrarily large shared key prefixes.
The long-key regression retains acceptance of the valid namespace and exercises
API/CLI under a 128 MiB Linux child cap. This is another fixture-specific budget.
