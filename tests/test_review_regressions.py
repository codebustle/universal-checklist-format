"""Interoperability and API-boundary regressions from independent RC1 review."""
import json
import unittest
from copy import deepcopy

from tests.common import ROOT, example, raw
from tools.parser import parse
from tools.semantic_validator import validate_semantics
from tools.serializer import serialize
from tools.validate import validate_bytes, validate_document


class ReviewRegressionTests(unittest.TestCase):
    def test_exact_zero_with_large_exponents_is_accepted_and_preserved(self):
        tokens = ["0e9999999999999999999", "0e-9999999999999999999",
                  "-0.000e+9999999999999999999", "0E+" + "9" * 1000,
                  "-0.0e-" + "9" * 1000, "0.000e0", "-0", "0"]
        for token in tokens:
            with self.subTest(token=token[:40]):
                data = raw(example())[:-1] + (
                    ',"extensions":{"org.audit":{"n":' + token + '}}}').encode()
                result = validate_bytes(data)
                self.assertTrue(result.valid, result.as_dict())
                self.assertEqual(result.document["extensions"]["org.audit"]["n"], 0)
                self.assertEqual(parse(serialize(result.document)), result.document)

    def test_large_nonzero_exponents_and_malformed_zero_remain_invalid(self):
        for token in ("1e9999999999999999999", "1e-9999999999999999999",
                      "0e", "00e1", "0.e3", "0e+-3"):
            data = raw(example())[:-1] + (
                ',"extensions":{"org.audit":{"n":' + token + '}}}').encode()
            self.assertFalse(validate_bytes(data).valid)

    def test_na_reason_length_has_a_structural_diagnostic(self):
        for character in ("x", "😀"):
            doc = example("not-applicable")
            state = doc["run"]["states"]["battery"]
            state["notApplicableReason"] = character * 2000
            self.assertTrue(validate_document(doc).valid)
            state["notApplicableReason"] += character
            result = validate_document(doc)
            self.assertFalse(result.valid)
            self.assertEqual([(e.code, e.path, e.stage) for e in result.errors],
                             [("SCHEMA_VALIDATION_FAILED",
                               "/run/states/battery/notApplicableReason", "schema")])

    def test_na_reason_missing_blank_and_type_diagnostics(self):
        for value, expected in (("", "NA_REASON_REQUIRED"),
                                ("\u2003\t", "NA_REASON_REQUIRED"),
                                (None, "SCHEMA_VALIDATION_FAILED"),
                                (42, "SCHEMA_VALIDATION_FAILED"),
                                ({}, "SCHEMA_VALIDATION_FAILED")):
            doc = example("not-applicable")
            doc["run"]["states"]["battery"]["notApplicableReason"] = value
            self.assertEqual({e.code for e in validate_document(doc).errors}, {expected})
        doc = example("not-applicable")
        del doc["run"]["states"]["battery"]["notApplicableReason"]
        self.assertEqual({e.code for e in validate_document(doc).errors},
                         {"NA_REASON_REQUIRED"})

    def test_supplemental_semantics_is_not_a_full_conformance_verdict(self):
        template_with_run = example("in-progress")
        template_with_run["run"]["states"] = {}
        template_with_run["kind"] = "template"
        run_missing_states = example("in-progress")
        del run_missing_states["run"]["states"]
        for doc in (template_with_run, run_missing_states):
            before = deepcopy(doc)
            self.assertEqual(validate_semantics(doc), [])
            self.assertFalse(validate_document(doc).valid)
            self.assertEqual(doc, before)

    def test_example_definition_families_and_execution_identities(self):
        families = [
            ("simple", "completed", "extensions"),
            ("advanced", "in-progress", "not-applicable"),
            ("sectioned",), ("multilingual",),
        ]
        family_ids = []
        for family in families:
            documents = [example(name) for name in family]
            identifiers = {d["id"].lower() for d in documents}
            self.assertEqual(len(identifiers), 1)
            family_ids.extend(identifiers)
            for doc in documents[1:]:
                self.assertEqual(doc["title"], documents[0]["title"])
                self.assertEqual(doc["items"], documents[0]["items"])
        self.assertEqual(len(family_ids), len(set(family_ids)))
        runs = [example(name) for name in ("completed", "in-progress", "not-applicable")]
        runs.append(json.loads((ROOT / "tests/valid/all-not-applicable.checklist").read_text()))
        run_ids = [doc["run"]["id"].lower() for doc in runs]
        self.assertEqual(len(run_ids), len(set(run_ids)))
        full = json.loads((ROOT / "tests/valid/fully-populated-template.checklist").read_text())
        self.assertEqual(full["id"].lower(), example("advanced")["id"].lower())
