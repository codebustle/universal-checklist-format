import unittest
from copy import deepcopy

from tests.common import ROOT, example, run, valid
from tools.parser import parse
from tools.profiles import timestamp
from tools.progress import calculate
from tools.serializer import serialize
from tools.validate import validate_bytes
from tools.errors import UCFError

class RoundtripTests(unittest.TestCase):
    def test_all_examples_and_state_preservation(self):
        paths = list((ROOT/"examples").glob("*.checklist")) + list((ROOT/"tests/valid").glob("*.checklist"))
        for path in paths:
            with self.subTest(path=path.name):
                doc = parse(path.read_bytes())
                before = deepcopy(doc)
                valid(self, doc)
                data = serialize(doc)
                self.assertTrue(data.endswith(b"\n"))
                self.assertFalse(data.startswith(b"\xef\xbb\xbf"))
                result = validate_bytes(data)
                self.assertTrue(result.valid, result.as_dict())
                self.assertEqual(doc, before)
                self.assertEqual(result.document, before)
                self.assertEqual(calculate(doc), calculate(result.document))
        self.assertIn("中文".encode(), serialize({"format":"UCF","version":"1.0","kind":"template",
             "id":example()["id"],"title":"中文","items":[{"id":"a","title":"😀"}]}))

    def test_uuid_and_timestamp_semantic_normalization(self):
        d = run()
        d["id"] = d["id"].upper()
        d["run"]["id"] = d["run"]["id"].upper()
        d["run"].update(startedAt="2026-12-02T16:00:00+08:00",
                        updatedAt="2026-12-02T17:00:00+08:00")
        d["run"]["states"]["guard"]["completedAt"] = "2026-12-02T16:30:00.10+08:00"
        output = parse(serialize(d))
        self.assertEqual(output["id"], d["id"].lower())
        self.assertEqual(output["run"]["id"], d["run"]["id"].lower())
        for key in ("startedAt","updatedAt"):
            self.assertEqual(timestamp(output["run"][key]), timestamp(d["run"][key]))
        self.assertEqual(timestamp(output["run"]["states"]["guard"]["completedAt"]),
                         timestamp(d["run"]["states"]["guard"]["completedAt"]))

    def test_year_boundary_and_fraction(self):
        for value in ("0001-01-01T00:00:00+14:00", "9999-12-31T23:59:59-14:00",
                      "0001-01-02T00:00:00.001Z"):
            d = run()
            d["run"].update(startedAt=value, updatedAt=value, states={})
            out = parse(serialize(d))
            self.assertEqual(timestamp(out["run"]["startedAt"]), timestamp(value))

    def test_opaque_extension_keys_and_integral_numbers(self):
        d = example("extensions")
        d["extensions"]["org.unknown.vendor"]["__proto__"] = {"constructor":"inert"}
        self.assertEqual(parse(serialize(d)), d)
        text = serialize(d).replace(b'9007199254740991', b'9007199254740991.0')
        parsed = parse(text)
        self.assertEqual(parse(serialize(parsed)), d)

    def test_invalid_input_no_success(self):
        d = example()
        d["items"] = []
        with self.assertRaises(UCFError):
            serialize(d)

    def test_formatted_output_size_is_enforced(self):
        from tools.parser import MAX_BYTES, encode_bounded
        d = example()
        d["extensions"] = {"com.example": {"large": ""}}
        overhead = len(encode_bounded(d))
        d["extensions"]["com.example"]["large"] = "x" * (MAX_BYTES - overhead)
        self.assertEqual(len(encode_bounded(d)), MAX_BYTES)
        with self.assertRaises(UCFError) as caught:
            serialize(d)
        self.assertEqual(caught.exception.error.code, "FILE_TOO_LARGE")
