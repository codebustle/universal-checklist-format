import unittest

from tools.errors import UCFError
from tools.parser import MAX_BYTES, MAX_DEPTH, parse, read_bounded
from tests.common import ROOT, example, invalid, raw
from unittest.mock import patch
from io import BytesIO

class ParserTests(unittest.TestCase):
    def test_utf8_and_scalar_pair(self):
        self.assertEqual(parse(b'{"x":"\\ud83d\\ude00"}')["x"], "😀")
        self.assertEqual(parse('{"x":"中文 العربية café"}'.encode())["x"], "中文 العربية café")

    def test_invalid_forms(self):
        cases = [
            (b"\xff", "INVALID_ENCODING"), (b"\xef\xbb\xbf{}", "INVALID_ENCODING"),
            (b'{"a":}', "INVALID_JSON"), (b'{"a":1,"a":2}', "DUPLICATE_JSON_KEY"),
            (b'{"x":[{"a":1,"a":2}]}', "DUPLICATE_JSON_KEY"),
            (b'{"a":NaN}', "INVALID_JSON"), (b'{"a":Infinity}', "INVALID_JSON"),
            (b'{"a":-Infinity}', "INVALID_JSON"), (b'[]', "INVALID_JSON"),
            (b'null', "INVALID_JSON"), (b'{} {}', "INVALID_JSON"),
            (b'{"a":1,}', "INVALID_JSON"), (b'{/*x*/}', "INVALID_JSON"),
            (b'{"x":"\\ud800"}', "INVALID_UNICODE"),
            (b'{"\\udfff":1}', "INVALID_UNICODE"),
        ]
        for data, code in cases:
            with self.subTest(data=data):
                invalid(self, data, code)

    def test_depth_and_quoted_braces(self):
        for depth in (MAX_DEPTH, MAX_DEPTH + 1):
            data = ('{"a":' * depth + "0" + "}" * depth).encode()
            if depth == MAX_DEPTH:
                parse(data)
            else:
                invalid(self, data, "MAX_DEPTH_EXCEEDED")
        parse(raw({"quote": "{[}]", "escaped": 'a"b', "x": []}))

    def test_exact_byte_limit(self):
        data = raw(example())
        parse(data + b" " * (MAX_BYTES - len(data)))
        invalid(self, data + b" " * (MAX_BYTES + 1 - len(data)), "FILE_TOO_LARGE")

    def test_read_is_bounded(self):
        class Stream(BytesIO):
            def read(self, size=-1):
                self_size.append(size)
                return super().read(size)
        self_size = []
        with patch("pathlib.Path.open", return_value=Stream(b"x" * (MAX_BYTES + 8))):
            with self.assertRaises(UCFError):
                read_bounded(ROOT / "ignored")
        self.assertEqual(self_size, [MAX_BYTES + 1])

    def test_syntax_location_and_pointer(self):
        r = invalid(self, b'{\n"a":\n}', "INVALID_JSON")
        self.assertEqual((r.errors[0].line, r.errors[0].column), (3, 1))
        r = invalid(self, b'{"a/b":{"~x":1,"~x":2}}', "DUPLICATE_JSON_KEY")
        self.assertEqual(r.errors[0].path, "/a~1b/~0x")

    def test_exact_number_profile(self):
        self.assertEqual(parse(b'{"x":1e0}')["x"], 1)
        self.assertEqual(parse(b'{"x":-9007199254740991}')["x"], -9007199254740991)
        for token in ("9007199254740991.1", "1.0000000000000000000000000001",
                      "1e999999", "-1e999999", "0.000000000000000001"):
            data = raw(example())[:-1] + (',"extensions":{"com.example":{"x":' + token + '}}}').encode()
            invalid(self, data, "INVALID_EXTENSION_VALUE")
