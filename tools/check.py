"""CI/local acceptance checks: meta-schema, every example and fixture manifest."""
import base64
import json
from pathlib import Path

from .validate import schema_validator, validate_bytes

def main():
    schema_validator()
    root = Path(__file__).resolve().parent.parent
    entries = json.loads((root/"tests/expected_results.json").read_text(encoding="utf-8"))
    failures = []
    counts = {True:0,False:0}
    for entry in entries:
        data = (root/entry["path"]).read_bytes()
        if entry.get("encoding") == "base64":
            data = base64.b64decode(data)
        result = validate_bytes(data)
        counts[entry["valid"]] += 1
        if result.valid != entry["valid"] or {e.code for e in result.errors} != set(entry["errors"]):
            failures.append({"path":entry["path"],**result.as_dict()})
    print(json.dumps({"meta_schema":"passed","valid_fixtures":counts[True],
                      "invalid_fixtures":counts[False],"failures":failures},indent=2))
    return 1 if failures else 0

if __name__ == "__main__":
    raise SystemExit(main())
