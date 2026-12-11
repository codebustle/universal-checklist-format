Generate a Universal Checklist Format 1.0 checklist for the user's request.

Use one UTF-8 JSON object: format="UCF", version="1.0" (string), kind="template",
id=new hyphenated UUID v4, title=nonblank string, items=array of 1–5000 tasks.
Each task needs id=unique stable ASCII [A-Za-z0-9_-]{1,64} and title=nonblank
actionable text. Root/task/section titles: at most 500 Unicode code points.
Preserve the requested language and technical terminology; avoid duplicate tasks.

Omit optional fields unless useful. Optional root fields: description, category,
language (BCP 47), icon (ASCII token), author, tags, warning, sections, extensions.
Optional task fields: sectionId, instructions, references, priority,
allowNotApplicable, warning. Sections contain only unique id and title.
References contain nonblank label and optional absolute credential-free HTTP(S)
url. Do not invent regulations or references. Priority: low/normal/high/critical;
default normal. allowNotApplicable defaults false. Warnings stay plain text.

No run object or completion data unless expressly requested with sufficient
supplied execution evidence. Never invent completion, timestamps or verification.
No derived progress, custom fields, styling, dependencies, executable behavior,
binary attachments, base64 images or device file paths. Use the full repository
UCF-1.0 specification/schema for field limits, lexical profiles and Run requests.
Maximum file size 5 MiB; container depth 32. Extensions: dot-separated ASCII
namespace keys, object values, exact safe-integer numbers only.

Create a .checklist file when possible, otherwise return valid JSON alone.
Validate the exact file with the UCF reference validator when available.
Outside the file, say whether schema AND semantic validation actually ran and
passed. If no validator ran, say "Generated; validation not performed."

AI generates.
App renders.
User completes.

Simplicity by design.
