import contextlib
import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tests.common import ROOT, example, raw
from tools.validate import main

def cli(*args):
    return subprocess.run([sys.executable,"-m","tools.validate",*map(str,args)],
                          cwd=ROOT, capture_output=True, check=False)

class CLITests(unittest.TestCase):
    def test_valid_invalid_missing_human_json(self):
        good = ROOT/"examples/simple.checklist"
        bad = ROOT/"tests/invalid/unknown-root.checklist"
        for args, expected in (((good,),0), ((bad,),1), (("does-not-exist.checklist",),2)):
            p = cli(*args,"--json")
            self.assertEqual(p.returncode,expected,p.stderr)
            data = json.loads(p.stdout)
            self.assertEqual(data["valid"],expected==0)
            self.assertIn("errors",data["results"][0])
        p = cli(bad)
        self.assertEqual(p.returncode,1)
        self.assertIn(b"UNKNOWN_PROPERTY",p.stdout)
        self.assertNotIn(b"Traceback",p.stderr)
        p = cli(good)
        self.assertIn(b"VALID",p.stdout)

    def test_batch_precedence_recursive_and_no_writes(self):
        good = ROOT/"examples/simple.checklist"
        bad = ROOT/"tests/invalid/unknown-root.checklist"
        before = hashlib.sha256(good.read_bytes()).hexdigest()
        self.assertEqual(cli(good,bad).returncode,1)
        self.assertEqual(cli(good,bad,"absent.checklist").returncode,2)
        p = cli(ROOT/"examples","--recursive","--json")
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertEqual(len(json.loads(p.stdout)["results"]),8)
        self.assertEqual(hashlib.sha256(good.read_bytes()).hexdigest(),before)
        self.assertEqual(cli(ROOT/"examples").returncode,2)

    def test_empty_directory_and_nested_unicode_path(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            self.assertEqual(cli(directory,"--recursive").returncode,2)
            (directory/"nested").mkdir()
            (directory/"nested"/"中文.checklist").write_bytes(raw(example()))
            (directory/"ignored.txt").write_text("invalid")
            p = cli(directory,"--recursive","--json")
            self.assertEqual(p.returncode,0,p.stderr)
            self.assertEqual(len(json.loads(p.stdout)["results"]),1)

    def test_symlinks_are_not_followed_recursively(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root/"a.checklist").write_bytes(raw(example()))
            try:
                os.symlink(root, root/"loop", target_is_directory=True)
                os.symlink(root/"a.checklist", root/"link.checklist")
            except OSError as exc:
                self.skipTest("Symlink creation unavailable: " + type(exc).__name__)
            p = cli(root,"--recursive","--json")
            self.assertEqual(p.returncode,0,p.stderr)
            self.assertEqual(len(json.loads(p.stdout)["results"]),1)

    def test_configuration_failure_is_exit_two(self):
        output = io.StringIO()
        with patch("tools.validate.schema_validator", side_effect=ImportError), contextlib.redirect_stdout(output):
            code = main([str(ROOT/"examples/simple.checklist"),"--json"])
        self.assertEqual(code,2)
        self.assertEqual(json.loads(output.getvalue())["results"][0]["errors"][0]["code"],"TOOL_ERROR")
        output = io.StringIO()
        with patch("pathlib.Path.is_dir", side_effect=PermissionError), contextlib.redirect_stdout(output):
            code = main([str(ROOT/"examples/simple.checklist"),"--json"])
        self.assertEqual(code,2)
        self.assertEqual(json.loads(output.getvalue())["results"][0]["errors"][0]["code"],"IO_ERROR")

    def test_human_output_escapes_untrusted_keys(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/"in.checklist"
            d = example()
            d["bad\u001b[31m\nkey"] = "secret"
            path.write_bytes(raw(d))
            p = cli(path)
            self.assertEqual(p.returncode,1)
            self.assertNotIn(b"\x1b",p.stdout)
            self.assertNotIn(b"secret",p.stdout)

    def test_invalid_trusted_schema_configuration_returns_tool_error(self):
        import tools.validate as module
        schemas = ['{"type":42}', '{"$ref":"https://untrusted.invalid/schema"}',
                   '{"$schema":"https://json-schema.org/draft/2020-12/schema","$ref":"#/$defs/missing"}']
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/"schema.json"
            try:
                for schema in schemas + [None]:
                    if schema is None:
                        path.unlink()
                    else:
                        path.write_text(schema,encoding="utf-8")
                    module.schema_validator.cache_clear()
                    output = io.StringIO()
                    with patch.object(module,"SCHEMA_PATH",path), contextlib.redirect_stdout(output):
                        code = module.main([str(ROOT/"examples/simple.checklist"),"--json"])
                    self.assertEqual(code,2)
                    data = json.loads(output.getvalue())
                    self.assertEqual(data["results"][0]["errors"][0]["code"],"TOOL_ERROR")
            finally:
                module.schema_validator.cache_clear()
