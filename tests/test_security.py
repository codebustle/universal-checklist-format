import json
import random
import unittest
from copy import deepcopy
from unittest.mock import patch

from tests.common import example, invalid, raw, valid
from tools.errors import UCFError
from tools.parser import MAX_DEPTH, encode_bounded
from tools.serializer import serialize
from tools.validate import validate_bytes, validate_document

class SecurityTests(unittest.TestCase):
    def test_inert_text_and_no_network_or_execution(self):
        d = example()
        d["title"] = "<script>example only</script>"
        d["items"][0]["instructions"] = "$(example-command) /private/file; never execute"
        d["items"][0]["references"] = [{"label":"Link","url":"https://example.org/"}]
        d["extensions"] = {"com.example":{"format":"OTHER","progress":100,"__proto__":{"x":1}}}
        before = deepcopy(d)
        with patch("socket.socket", side_effect=AssertionError("Network used")), \
             patch("urllib.request.urlopen", side_effect=AssertionError("URL fetched")), \
             patch("subprocess.Popen", side_effect=AssertionError("Process executed")), \
             patch("os.system", side_effect=AssertionError("Command executed")):
            valid(self, d)
            self.assertEqual(json.loads(serialize(d)), before)
        self.assertEqual(d, before)

    def test_schema_injection_and_unknown_core(self):
        d = example()
        d["$schema"] = "https://untrusted.invalid/schema"
        with patch("socket.socket", side_effect=AssertionError("Network used")):
            invalid(self, d, "UNKNOWN_PROPERTY")
        d = example()
        d["extensions"] = {"com.example":{"priority":"critical","status":"completed"}}
        valid(self, d)
        self.assertNotIn("run", d)

    def test_depth_extensions_and_in_memory_cycles(self):
        for depth, ok in ((MAX_DEPTH, True), (MAX_DEPTH+1, False)):
            d = example()
            # root / extensions / namespace gives depth 3.
            nested = {}
            d["extensions"] = {"com.example": nested}
            for _ in range(depth-3):
                nested["child"] = {}
                nested = nested["child"]
            r = validate_document(d)
            self.assertEqual(r.valid, ok, r.as_dict())
        cycle = example()
        cycle["extensions"] = {"com.example":cycle}
        invalid(self, cycle, "INVALID_JSON")
        with self.assertRaises(UCFError):
            encode_bounded({1:"non-string key"})

    def test_malformed_inputs_do_not_crash(self):
        rng = random.Random(20261202)
        with patch("socket.socket", side_effect=AssertionError("Network used")):
            for _ in range(300):
                data = bytes(rng.randrange(256) for _ in range(rng.randrange(0,200)))
                result = validate_bytes(data)
                self.assertIsInstance(result.valid, bool)
                self.assertFalse(result.valid)

    def test_safe_diagnostics_and_error_bound(self):
        secret = "PRIVATE-DOCUMENT-TEXT"
        d = example()
        d["items"] = [{"id":"x" + str(i), "title":secret, "unexpected":secret} for i in range(200)]
        r = validate_document(d)
        self.assertFalse(r.valid)
        self.assertTrue(r.truncated)
        self.assertLessEqual(len(r.errors),100)
        self.assertNotIn(secret, json.dumps(r.as_dict()))

    def test_extension_numeric_values_and_scalar_keys(self):
        for n in (float("nan"), float("inf"), 0.1, 9007199254740992):
            d = example()
            d["extensions"] = {"com.example":{"value":n}}
            self.assertFalse(validate_document(d).valid)
        d = example()
        d["extensions"] = {"com.example":{"\ud800":"bad key"}}
        invalid(self, d, "INVALID_UNICODE")

    def test_no_mutation_during_failure(self):
        d = example()
        d["items"][0]["sectionId"] = "unknown"
        before = deepcopy(d)
        validate_bytes(raw(d))
        self.assertEqual(d,before)

    def test_independent_semantics_cyclic_and_non_json_inputs(self):
        from tools.semantic_validator import validate_semantics
        d = example()
        d["extensions"] = {"com.example": d}
        self.assertTrue(validate_semantics(d))
        for value in ({"x": {1: "key"}}, [], None):
            self.assertTrue(validate_semantics(value))

    def test_cold_schema_validation_is_offline(self):
        from tools.validate import schema_validator
        schema_validator.cache_clear()
        with patch("socket.socket", side_effect=AssertionError("Network used")), \
             patch("urllib.request.urlopen", side_effect=AssertionError("URL fetched")):
            valid(self, example("extensions"))
            serialize(example("in-progress"))
