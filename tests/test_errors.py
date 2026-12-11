import base64
import json
import unittest

from tests.common import ROOT
from tools.validate import validate_bytes

class ManifestTests(unittest.TestCase):
    def test_fixture_manifest_exact_intended_codes(self):
        manifest = json.loads((ROOT/"tests/expected_results.json").read_text())
        listed = set()
        for entry in manifest:
            with self.subTest(path=entry["path"]):
                path = ROOT/entry["path"]
                listed.add(path)
                data = path.read_bytes()
                if entry.get("encoding") == "base64":
                    data = base64.b64decode(data, validate=False)
                r = validate_bytes(data)
                self.assertEqual(r.valid,entry["valid"],r.as_dict())
                self.assertEqual({e.code for e in r.errors},set(entry["errors"]),r.as_dict())
        actual = set((ROOT/"examples").glob("*.checklist"))
        actual.update((ROOT/"tests/valid").glob("*"))
        actual.update((ROOT/"tests/invalid").glob("*"))
        self.assertEqual(listed,actual)

    def test_documented_error_codes_have_test_or_contract_evidence(self):
        # Parsing/IO/tool errors are generated; fixture codes are exact assertions.
        from tests.common import example, invalid
        invalid(self, b" " * 5242881, "FILE_TOO_LARGE")
        invalid(self, b'{"x":' * 33 + b"0" + b"}" * 33, "MAX_DEPTH_EXCEEDED")
        doc = example()
        doc["items"][0]["id"] = "x\n"
        invalid(self, doc, "INVALID_IDENTIFIER")

    def test_required_repository_deliverables_and_source_preservation(self):
        import hashlib
        required = [
            "README.md","CHANGELOG.md","CONTRIBUTING.md","SECURITY.md","LICENSE.md",
            "LICENSING.md","LICENSES/MIT.txt","LICENSES/CC-BY-4.0.txt",
            "reports/VERIFICATION_SUMMARY.md","reports/LICENSING_SCOPE.json",
            "schema/ucf-v1.0.schema.json",
            "specification/UCF-1.0.md","specification/FIELD_REFERENCE.md",
            "specification/VALIDATION_RULES.md","specification/PROGRESS_CALCULATION.md",
            "specification/VERSIONING_POLICY.md","specification/SECURITY_REQUIREMENTS.md",
            "tools/parser.py","tools/validate.py","tools/semantic_validator.py",
            "tools/progress.py","tools/serializer.py","tools/requirements.txt",
            "ai/AI_GENERATION_GUIDE.md","ai/GENERATION_PROMPT.md","ai/EXAMPLE_REQUESTS.md",
            "integration/IMPLEMENTATION_GUIDE.md","integration/IOS_INTEGRATION_GUIDE.md",
            "integration/IMPORT_EXPORT_GUIDE.md",".github/workflows/validate.yml",
        ]
        for path in required:
            self.assertTrue((ROOT/path).is_file(),path)
        scope = json.loads((ROOT/"reports/LICENSING_SCOPE.json").read_text(encoding="utf-8"))
        entries = scope["files"]
        paths = [entry["path"] for entry in entries]
        self.assertEqual(len(paths),111)
        self.assertEqual(len(set(paths)),111)
        self.assertTrue(set(required).issubset(paths))
        directories = {"specification","schema","tools","examples","tests","ai",
                       "integration","decisions","LICENSES",".github","reports"}
        root_files = {"README.md","LICENSE.md","LICENSING.md","CHANGELOG.md",
                      "CONTRIBUTING.md","SECURITY.md","pyproject.toml",
                      ".gitignore",".gitattributes"}
        for path in paths:
            self.assertFalse(path.startswith("/"),path)
            self.assertNotIn("\\",path)
            self.assertNotIn("..",path.split("/"))
            if "/" in path:
                self.assertIn(path.split("/",1)[0],directories)
            else:
                self.assertIn(path,root_files)
            self.assertTrue((ROOT/path).is_file(),path)
        self.assertTrue(root_files.issubset(paths))
        self.assertEqual({path for path in paths if path.startswith("reports/")},
                         {"reports/VERIFICATION_SUMMARY.md","reports/LICENSING_SCOPE.json"})
        counts = {license_id:sum(entry["material_license"] == license_id for entry in entries)
                  for license_id in ("MIT","CC-BY-4.0","canonical-license-text")}
        self.assertEqual(counts,{"MIT":79,"CC-BY-4.0":30,"canonical-license-text":2})
        self.assertEqual(scope["counts"],counts)
        for path, digest in (
                ("LICENSES/MIT.txt","6558310795a41746eed287b6b80804ee2de64f0506e60a5db64f41bdc8698c60"),
                ("LICENSES/CC-BY-4.0.txt","9ba9550ad48438d0836ddab3da480b3b69ffa0aac7b7878b5a0039e7ab429411")):
            self.assertEqual(hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),digest)

    def test_field_limits_match_schema(self):
        from tools.validate import schema_validator
        s = schema_validator().schema
        self.assertEqual(s["properties"]["items"]["minItems"],1)
        self.assertEqual(s["properties"]["items"]["maxItems"],5000)
        self.assertEqual(s["properties"]["sections"]["maxItems"],500)
        self.assertEqual(s["$defs"]["item"]["properties"]["references"]["maxItems"],50)
        for field, maximum in (("description",10000),("title",500),("warning",2000),
                               ("author",200),("category",500),("icon",100),("language",100)):
            self.assertEqual(s["properties"][field]["maxLength"],maximum)
        self.assertEqual(s["$defs"]["state"]["properties"]["notes"]["maxLength"],20000)
