"""Structured hostile JSON must be rejected before diagnostic amplification."""
import json
import subprocess
import sys
import tempfile
import unittest
from itertools import islice
from pathlib import Path

from tests.common import ROOT, example
from tools.errors import MAX_ERRORS
from tools.validate import schema_validator


PROBE = r'''
import json, sys, time
if sys.platform == "linux":
    import resource
    resource.setrlimit(resource.RLIMIT_AS, (512 * 1024**2, 512 * 1024**2))
    resource.setrlimit(resource.RLIMIT_CPU, (20, 20))
from tools.validate import main, validate_file
if sys.argv[2] == "cli":
    raise SystemExit(main([sys.argv[1], "--json"]))
start = time.monotonic()
result = validate_file(sys.argv[1])
output = result.as_dict()
output["seconds"] = time.monotonic() - start
if sys.platform == "linux":
    output["rss_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
print(json.dumps(output))
'''


class ResourceLimitTests(unittest.TestCase):
    def test_recursive_extension_errors_are_streamed_without_context_trees(self):
        doc = example()
        value = [0.1] * 200
        for _ in range(12):
            value = {"child": value}
        doc["extensions"] = {"org.audit": {"data": value}}
        errors = list(islice(schema_validator().iter_errors(doc), MAX_ERRORS + 1))
        work = list(errors)
        internal_count = 0
        while work:
            error = work.pop()
            internal_count += 1
            work.extend(error.context)
        self.assertLessEqual(internal_count, MAX_ERRORS + 1)
        self.assertEqual(len(errors), MAX_ERRORS + 1)

    def test_wide_and_nested_invalid_extensions_under_memory_limit(self):
        # A regression budget for these fixtures, not a universal device budget.
        for depth in (0, 20):
            with self.subTest(depth=depth), tempfile.TemporaryDirectory() as temp:
                doc = example()
                value = [0.1] * 100_000
                for _ in range(depth):
                    value = {"child": value}
                doc["extensions"] = {"org.audit": {"data": value}}
                path = Path(temp) / "invalid.checklist"
                path.write_text(json.dumps(doc, separators=(",", ":")), encoding="utf-8")
                for mode in ("api", "cli"):
                    child = subprocess.run([sys.executable, "-c", PROBE, str(path), mode],
                                           cwd=ROOT, capture_output=True, text=True, timeout=25)
                    self.assertEqual(child.returncode, 0 if mode == "api" else 1,
                                     child.stderr)
                    result = json.loads(child.stdout)
                    if mode == "cli":
                        result = result["results"][0]
                    self.assertFalse(result["valid"])
                    self.assertTrue(result["truncated"])
                    self.assertEqual(len(result["errors"]), MAX_ERRORS)
                    self.assertEqual({e["code"] for e in result["errors"]},
                                     {"INVALID_EXTENSION_VALUE"})
                    self.assertEqual({e["stage"] for e in result["errors"]}, {"schema"})
                    self.assertTrue(all(e["path"].startswith("/extensions/org.audit/data/")
                                        for e in result["errors"]))
                    if "rss_kib" in result:
                        self.assertLess(result["rss_kib"], 256 * 1024)

    def test_wide_valid_extension_is_not_rejected_to_bound_work(self):
        with tempfile.TemporaryDirectory() as temp:
            doc = example()
            doc["extensions"] = {"org.audit": {"data": [0] * 100_000,
                                 "types": [None, True, "text", [], {}, -9007199254740991]}}
            path = Path(temp) / "valid.checklist"
            path.write_text(json.dumps(doc, separators=(",", ":")), encoding="utf-8")
            child = subprocess.run([sys.executable, "-c", PROBE, str(path), "api"],
                                   cwd=ROOT, capture_output=True, text=True, timeout=25)
            self.assertEqual(child.returncode, 0, child.stderr)
            self.assertTrue(json.loads(child.stdout)["valid"])

    def test_long_shared_keys_cannot_amplify_diagnostic_paths(self):
        # One long shared namespace otherwise repeats in every error pointer.
        # Linux additionally checks a tighter 128 MiB fixture-specific cap.
        with tempfile.TemporaryDirectory() as temp:
            doc = example()
            namespace = "org." + "x" * 1_000_000
            doc["extensions"] = {namespace: {"data": [0.1] * (200 if sys.platform == "linux" else 2)}}
            path = Path(temp) / "long-key.checklist"
            path.write_text(json.dumps(doc, separators=(",", ":")), encoding="utf-8")
            probe = PROBE.replace("512 * 1024**2", "128 * 1024**2")
            for mode in ("api", "cli"):
                child = subprocess.run([sys.executable, "-c", probe, str(path), mode],
                                       cwd=ROOT, capture_output=True, text=True, timeout=25)
                self.assertEqual(child.returncode, 0 if mode == "api" else 1, child.stderr)
                result = json.loads(child.stdout)
                if mode == "cli":
                    result = result["results"][0]
                self.assertFalse(result["valid"])
                self.assertTrue(result["truncated"])
                self.assertEqual({e["path"] for e in result["errors"]}, {"/extensions"})
                self.assertEqual({e["code"] for e in result["errors"]},
                                 {"INVALID_EXTENSION_VALUE"})
                self.assertTrue(all("ancestor" in e["message"] for e in result["errors"]))
                self.assertLess(len(child.stdout), 10_000)
            # A long namespace is valid data; the diagnostic budget must not ban it.
            doc["extensions"][namespace]["data"] = [0]
            from tools.validate import validate_document
            self.assertTrue(validate_document(doc).valid)
