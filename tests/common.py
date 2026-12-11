import json
from copy import deepcopy
from pathlib import Path

from tools.validate import validate_bytes, validate_document

ROOT = Path(__file__).resolve().parent.parent

def example(name="simple"):
    return json.loads((ROOT / "examples" / (name + ".checklist")).read_text(encoding="utf-8"))

def run():
    return example("in-progress")

def codes(result):
    return {e.code for e in result.errors}

def raw(document):
    return json.dumps(document, ensure_ascii=True).encode("utf-8")

def changed(document, action):
    copy = deepcopy(document)
    action(copy)
    return copy

def valid(test, document):
    result = validate_document(document)
    test.assertTrue(result.valid, result.as_dict())
    return result

def invalid(test, document, code):
    result = validate_bytes(document) if isinstance(document, bytes) else validate_document(document)
    test.assertFalse(result.valid)
    test.assertIn(code, codes(result), result.as_dict())
    return result
