# Example identities
Related Templates and Run snapshots keep their definition identity. Unrelated
families use distinct root IDs; each sample execution has a distinct Run ID.
These examples do not deliberately demonstrate import conflicts.

| Family | Files | Root ID |
|---|---|---|
| Shopping | simple, extensions, completed | 4bc4184f-5974-45ab-9c90-324623ad81a0 |
| Equipment | advanced, in-progress, not-applicable | ee856883-1f81-4d64-8068-147a2202e507 |
| Property | sectioned | aa336c43-e904-4220-95cc-e86b068f193e |
| Travel | multilingual | b6b8d8dd-1f62-48fa-b01c-cb090f8ac955 |

The fully populated fixture enriches the equipment family with sections and
extensions. The all-N/A fixture is a self-contained shopping snapshot whose item
definitions explicitly allow N/A; the default shopping Template does not grant
that permission. Follow the duplicate-import contract for related snapshots.
