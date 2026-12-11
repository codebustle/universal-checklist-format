import unittest
from copy import deepcopy

from tests.common import example, run, valid, invalid
from tools.validate import schema_validator, validate_document

class SchemaTests(unittest.TestCase):
    def test_meta_schema_and_local_refs(self):
        validator = schema_validator()
        validator.check_schema(validator.schema)
        def visit(value):
            if isinstance(value, dict):
                for key, child in value.items():
                    if key == "$ref":
                        self.assertTrue(child.startswith("#/"))
                    visit(child)
            elif isinstance(value, list):
                for child in value:
                    visit(child)
        visit(validator.schema)

    def test_minimal_full_run_and_no_mutation(self):
        for name in ("simple", "advanced", "sectioned", "extensions", "multilingual", "in-progress"):
            doc = example(name)
            original = deepcopy(doc)
            valid(self, doc)
            self.assertEqual(doc, original)
        self.assertNotIn("priority", example()["items"][0])

    def test_missing_fields(self):
        for field in ("kind", "title", "items"):
            d = example()
            del d[field]
            invalid(self, d, "MISSING_REQUIRED_FIELD")
        for field, code in (("format", "INVALID_FORMAT"), ("version", "UNSUPPORTED_VERSION")):
            d = example()
            del d[field]
            invalid(self, d, code)

    def test_unknowns_every_core_object(self):
        cases = [
            (example(), lambda d: d),
            (example(), lambda d: d["items"][0]),
            (example("sectioned"), lambda d: d["sections"][0]),
            (example("advanced"), lambda d: d["items"][0]["references"][0]),
            (run(), lambda d: d["run"]),
            (run(), lambda d: d["run"]["states"]["guard"]),
        ]
        for doc, target in cases:
            target(doc)["unknown"] = 1
            invalid(self, doc, "UNKNOWN_PROPERTY")

    def test_types_nulls_conditionals(self):
        for field, value in (("title", 1), ("items", {}), ("description", None),
                             ("tags", [None]), ("sections", [None]), ("kind", "other")):
            d = example()
            d[field] = value
            self.assertFalse(validate_document(d).valid)
        d = example()
        d["items"][0]["allowNotApplicable"] = 1
        invalid(self, d, "SCHEMA_VALIDATION_FAILED")
        d = example()
        d["run"] = run()["run"]
        invalid(self, d, "SCHEMA_VALIDATION_FAILED")
        d = example()
        d["kind"] = "run"
        invalid(self, d, "MISSING_REQUIRED_FIELD")

    def test_item_count_and_sections(self):
        d = example()
        d["items"] = [{"id": str(i), "title": "Task"} for i in range(5000)]
        valid(self, d)
        d["items"].append({"id": "extra", "title": "Extra"})
        invalid(self, d, "SCHEMA_VALIDATION_FAILED")
        d["items"] = []
        invalid(self, d, "SCHEMA_VALIDATION_FAILED")
        d = example()
        d["sections"] = [{"id": str(i), "title": "Section"} for i in range(500)]
        valid(self, d)
        d["sections"].append({"id": "extra", "title": "Section"})
        invalid(self, d, "SCHEMA_VALIDATION_FAILED")

    def test_all_text_limits(self):
        cases = [
            ("root", "title", 500), ("root", "description", 10000),
            ("root", "category", 500), ("root", "author", 200),
            ("root", "warning", 2000), ("root", "icon", 100),
            ("item", "title", 500), ("item", "instructions", 10000),
            ("item", "warning", 2000), ("section", "title", 500),
            ("reference", "label", 500), ("state", "notes", 20000),
            ("na", "notApplicableReason", 2000)
        ]
        for location, field, limit in cases:
            with self.subTest(location=location, field=field):
                d = run()
                d["sections"] = [{"id": "s", "title": "Section"}]
                targets = {"root": d, "item": d["items"][0],
                           "section": d["sections"][0],
                           "reference": d["items"][0]["references"][0],
                           "state": d["run"]["states"]["guard"]}
                if location == "na":
                    d["items"][0]["allowNotApplicable"] = True
                    d["run"]["states"]["guard"] = {"status": "not_applicable", field: "x"}
                    target = d["run"]["states"]["guard"]
                else:
                    target = targets[location]
                target[field] = "x" * limit
                valid(self, d)
                target[field] += "x"
                self.assertFalse(__import__("tools.validate", fromlist=["validate_document"]).validate_document(d).valid)

    def test_id_tags_reference_language_url_limits(self):
        d = example()
        d["items"][0]["id"] = "x" * 64
        valid(self, d)
        d["items"][0]["id"] += "x"
        invalid(self, d, "INVALID_IDENTIFIER")
        for n, ok in ((50, True), (51, False)):
            d = example()
            d["tags"] = [str(i) for i in range(n)]
            self.assertEqual(__import__("tools.validate", fromlist=["validate_document"]).validate_document(d).valid, ok)
        d = example()
        d["tags"] = ["x" * 100]
        valid(self, d)
        d["tags"][0] += "x"
        invalid(self, d, "SCHEMA_VALIDATION_FAILED")
        d["tags"] = ["same", "same"]
        invalid(self, d, "SCHEMA_VALIDATION_FAILED")
        d = example("advanced")
        d["items"][0]["references"] = [{"label": "Manual"}] * 50
        valid(self, d)
        d["items"][0]["references"].append({"label": "Manual"})
        invalid(self, d, "SCHEMA_VALIDATION_FAILED")
        d = example()
        d["language"] = "x" + "-abcdefgh" * 11
        self.assertEqual(len(d["language"]), 100)
        valid(self, d)
        d["language"] += "-a"
        invalid(self, d, "INVALID_LANGUAGE")
        d = example("advanced")
        url = "https://example.org/" + "a" * (2048 - len("https://example.org/"))
        d["items"][0]["references"][1]["url"] = url
        valid(self, d)
        d["items"][0]["references"][1]["url"] += "x"
        invalid(self, d, "INVALID_REFERENCE_URL")

    def test_codepoints_not_graphemes_or_bytes(self):
        d = example()
        d["title"] = "😀" * 500
        valid(self, d)
        d["title"] += "😀"
        invalid(self, d, "SCHEMA_VALIDATION_FAILED")
        d["title"] = "e\u0301" * 250
        valid(self, d)

    def test_specified_state_fields_and_permissions(self):
        d = run()
        state = d["run"]["states"]["guard"]
        state["notApplicableReason"] = "Not allowed for completed"
        invalid(self, d, "SCHEMA_VALIDATION_FAILED")
        state.clear()
        state.update(status="pending", notApplicableReason="Stale")
        invalid(self, d, "SCHEMA_VALIDATION_FAILED")
        state.clear()
        state.update(status="not_applicable", notApplicableReason="No unit",
                     completedAt="2026-12-02T08:30:00Z")
        d["items"][0]["allowNotApplicable"] = True
        invalid(self, d, "SCHEMA_VALIDATION_FAILED")
        d["run"]["states"]["guard"] = {"status":"completed"}
        invalid(self, d, "COMPLETION_TIMESTAMP_REQUIRED")

    def test_priority_and_state_enum_values(self):
        for priority in ("low","normal","high","critical"):
            d = example()
            d["items"][0]["priority"] = priority
            valid(self, d)
        for value in ("urgent","Critical","",None,1):
            d = example()
            d["items"][0]["priority"] = value
            invalid(self, d, "INVALID_PRIORITY")

    def test_optional_empty_fields_are_not_defaults(self):
        d = example()
        d.update(description="", category="", author="", warning="", tags=[], sections=[])
        d["items"][0].update(instructions="", references=[], warning="")
        valid(self, d)
        self.assertNotIn("priority",d["items"][0])
        d["items"][0]["references"] = [{"label":""}]
        invalid(self, d, "BLANK_TEXT")

    def test_fully_populated_template_and_every_required_core_field(self):
        import json
        from tests.common import ROOT
        valid(self, json.loads((ROOT/"tests/valid/fully-populated-template.checklist").read_text()))
        cases = [
            (example(), (), "id"),
            (example(), ("items",0), "id"), (example(), ("items",0), "title"),
            (example("sectioned"), ("sections",0), "id"),
            (example("sectioned"), ("sections",0), "title"),
            (example("advanced"), ("items",0,"references",0), "label"),
            (run(), ("run",), "id"), (run(), ("run",), "startedAt"),
            (run(), ("run",), "updatedAt"), (run(), ("run",), "states"),
            (run(), ("run","states","guard"), "status"),
        ]
        for doc, path, field in cases:
            target = doc
            for key in path:
                target = target[key]
            del target[field]
            invalid(self, doc, "MISSING_REQUIRED_FIELD")

    def test_all_nonblank_text_locations(self):
        cases = [
            (example(), (), "title"), (example(), ("items",0), "title"),
            (example("sectioned"), ("sections",0), "title"),
            (example("advanced"), ("items",0,"references",0), "label"),
        ]
        for doc,path,field in cases:
            target = doc
            for key in path:
                target = target[key]
            target[field] = "\t \u00a0\u2003\u3000\n"
            invalid(self, doc, "BLANK_TEXT")
