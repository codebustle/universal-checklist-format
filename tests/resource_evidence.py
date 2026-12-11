"""Print reproducible resource evidence for the independent audit's 400183-byte case."""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from tests.common import ROOT
from tests.test_resource_limits import PROBE


def main():
    doc = {"format": "UCF", "version": "1.0", "kind": "template",
           "id": "11111111-1111-4111-8111-111111111111", "title": "Test",
           "items": [{"id": "a", "title": "Task"}],
           "extensions": {"org.audit": {"data": [0.1] * 100_000}}}
    data = json.dumps(doc, separators=(",", ":")).encode("utf-8")
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "resource.checklist"
        path.write_bytes(data)
        child = subprocess.run([sys.executable, "-c", PROBE, str(path), "api"],
                               cwd=ROOT, capture_output=True, text=True, timeout=25)
    if child.returncode:
        print(child.stderr, file=sys.stderr)
        return 1
    result = json.loads(child.stdout)
    codes = sorted({error["code"] for error in result["errors"]})
    if result["valid"] or codes != ["INVALID_EXTENSION_VALUE"] or not result["truncated"]:
        raise RuntimeError("Resource regression did not reject the document correctly")
    evidence = {"input_bytes": len(data), "input_sha256": hashlib.sha256(data).hexdigest(),
                "source_commit": os.environ.get("GITHUB_SHA", "local-working-copy"),
                "platform": sys.platform, "python": sys.version.split()[0],
                "valid": result["valid"], "error_codes": codes,
                "error_count": len(result["errors"]), "truncated": result["truncated"],
                "seconds": result["seconds"],
                "address_space_cap_mib": 512 if sys.platform == "linux" else None}
    if "rss_kib" in result:
        evidence["peak_rss_kib"] = result["rss_kib"]
    print("RESOURCE_EVIDENCE " + json.dumps(evidence, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
