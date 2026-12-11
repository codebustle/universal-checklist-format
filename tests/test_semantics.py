import unittest
from copy import deepcopy

from tests.common import example, run, invalid, valid
from tools.semantic_validator import validate_semantics

class SemanticTests(unittest.TestCase):
    def test_independent_duplicate_references_and_nonmutation(self):
        d = example("sectioned")
        d["items"].append(deepcopy(d["items"][0]))
        d["sections"].append(deepcopy(d["sections"][0]))
        d["items"][1]["sectionId"] = "unknown"
        original = deepcopy(d)
        codes = {e.code for e in validate_semantics(d)}
        self.assertTrue({"DUPLICATE_ITEM_ID", "DUPLICATE_SECTION_ID",
                         "UNKNOWN_SECTION_REFERENCE"} <= codes)
        self.assertEqual(d, original)

    def test_independent_conditional_errors(self):
        d = run()
        d["run"]["states"]["unknown"] = {"status": "not_applicable"}
        d["run"]["states"]["guard"] = {"status": "completed"}
        codes = {e.code for e in validate_semantics(d)}
        self.assertTrue({"UNKNOWN_ITEM_REFERENCE", "NA_REASON_REQUIRED",
                         "COMPLETION_TIMESTAMP_REQUIRED"} <= codes)

    def test_na_and_missing_states(self):
        d = run()
        d["run"]["states"] = {}
        valid(self, d)
        d["run"]["states"]["guard"] = {"status": "not_applicable", "notApplicableReason": "No unit"}
        invalid(self, d, "NA_NOT_ALLOWED")
        d["items"][0]["allowNotApplicable"] = True
        valid(self, d)
        for reason in ("", " \t", "\u2003\u3000"):
            d["run"]["states"]["guard"]["notApplicableReason"] = reason
            invalid(self, d, "NA_REASON_REQUIRED")

    def test_timestamp_rejections(self):
        values = ["2026-02-29T00:00:00Z", "2024-04-31T00:00:00Z",
                  "2026-12-02T08:00:60Z", "2026-12-02t08:00:00z",
                  "2026-12-02T08:00:00", "2026-12-02T08:00:00-00:00",
                  "2026-12-02T08:00:00+14:01", "2026-12-02T08:00:00-15:00",
                  "2026-12-02T24:00:00Z", "2026-12-02T08:60:00Z", "2026-12-02T08:00:00.1234Z",
                  "0000-01-01T00:00:00Z", "2026-12-02T08:00:00Z\n"]
        for value in values:
            with self.subTest(value=value):
                d = run()
                d["run"]["startedAt"] = value
                invalid(self, d, "INVALID_TIMESTAMP")

    def test_timestamp_instants_not_strings_or_current_clock(self):
        d = run()
        d["run"].update(startedAt="2099-01-01T12:00:00+14:00",
                        updatedAt="2099-01-01T00:00:00Z", states={
                            "guard": {"status": "completed", "completedAt": "2099-01-01T12:30:00+14:00"}})
        valid(self, d)
        d["run"]["states"]["guard"]["completedAt"] = "2099-01-01T00:00:00.001Z"
        invalid(self, d, "INCONSISTENT_TIMESTAMP")
        d = run()
        d["run"]["updatedAt"] = "2026-12-02T07:00:00Z"
        invalid(self, d, "INCONSISTENT_TIMESTAMP")

    def test_url_profiles(self):
        good = ["https://example.org/manual?q=1#part", "http://localhost:8080/",
                "https://[2001:db8::1]:443/a", "https://127.0.0.1/",
                "https://xn--bcher-kva.example/%E2%82%AC", "HTTPS://EXAMPLE.ORG/",
                "https://example.org./", "https://example.org/?x=a/b?c",
                "https://example.org:000080/"]
        bad = ["file:///tmp/file", "javascript:alert(1)", "https://",
               "https://user@example.org", "https://:pass@example.org", "https://@example.org",
               "https://example.org:0", "https://example.org:65536", "https://example.org:",
               "https://bad_host/", "https://-bad.example/", "https://a..b/",
               "https://999.0.0.1/", "https://[bad]/", "https://[fe80::1%25en0]/",
               "https://example.org/\\path", "https://example.org/%zz",
               "https://example.org/space here", "https://example.org/中文",
               "https://example.org/\n", "https://example.org/<tag>"]
        for url in good + bad:
            with self.subTest(url=url):
                d = example()
                d["items"][0]["references"] = [{"label": "Reference", "url": url}]
                if url in good:
                    valid(self, d)
                else:
                    invalid(self, d, "INVALID_REFERENCE_URL")

    def test_uuid_profiles_and_namespaces(self):
        for version in range(1, 9):
            d = example()
            d["id"] = f"4BC4184F-5974-{version}5AB-9C90-324623AD81A0"
            valid(self, d)
        for identifier in ("ffffffff-ffff-ffff-ffff-ffffffffffff", "0"*32,
                           "{4bc4184f-5974-45ab-9c90-324623ad81a0}",
                           "4bc4184f-5974-95ab-9c90-324623ad81a0"):
            d = example()
            d["id"] = identifier
            invalid(self, d, "INVALID_UUID")
        for namespace in ("com", "com..test", ".com.test", "com.test\n", "é.test"):
            d = example()
            d["extensions"] = {namespace: {}}
            invalid(self, d, "INVALID_EXTENSION_NAMESPACE")
        d = example()
        d["extensions"] = {"com.example_1-2": {"null": None, "array": [-9007199254740991, True]}}
        valid(self, d)

    def test_language_profiles(self):
        good = ["en", "ru", "uk", "en-GB", "pt-BR", "zh-Hans", "zh-cmn-Hans-CN",
                "de-CH-1901", "sl-rozaj-biske-1994", "en-a-foo-b-bar-x-private",
                "x-ship", "i-klingon", "sgn-BE-FR"]
        bad = ["", "en_US", "e", "en-", "en-a", "en-a-foo-a-bar",
               "sl-rozaj-rozaj", "en--GB", "en-GB\n", "中文"]
        for value in good + bad:
            d = example()
            d["language"] = value
            if value in good:
                valid(self, d)
            else:
                invalid(self, d, "INVALID_LANGUAGE")

    def test_case_sensitive_ids_and_separate_namespaces(self):
        d = example()
        d["sections"] = [{"id": "milk", "title": "Group"}]
        d["items"][0]["sectionId"] = "milk"
        d["items"].append({"id": "Milk", "title": "Different identity"})
        valid(self, d)
        d["items"][0]["sectionId"] = "MILK"
        invalid(self, d, "UNKNOWN_SECTION_REFERENCE")

    def test_independent_exact_extension_number_diagnostic(self):
        from tools.parser import parse
        from tests.common import raw
        data = raw(example())[:-1] + b',"extensions":{"com.example":{"n":1.00000000000000000001}}}'
        self.assertIn("INVALID_EXTENSION_VALUE", {e.code for e in validate_semantics(parse(data))})
