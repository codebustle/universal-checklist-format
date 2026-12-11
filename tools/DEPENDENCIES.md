# Dependencies
Python 3.11–3.14; standard-library unittest. All direct/transitive dependencies
are pinned in requirements.txt. jsonschema 4.26.0 supplies Draft 2020-12 validation;
referencing and jsonschema-specifications supply local schema resolution/meta-schemas;
attrs, rpds-py and typing_extensions support those libraries. Ruff is a development
quality check, not a runtime requirement. No optional format extras: UCF supplies
its own explicit format checkers for the normative profiles.

Install from PyPI or prepare an offline wheelhouse on a connected compatible OS:
```sh
python -m pip download -r tools/requirements.txt -d wheelhouse
python -m pip install --no-index --find-links wheelhouse -r tools/requirements.txt
```
Wheels may be platform/Python specific (rpds-py). Pin updates require full CI and
dependency review. Vendoring a schema implementation is avoided. Exact pinning
is not a guarantee of absence of vulnerabilities; no external vulnerability
database audit is claimed.

Primary references:
- https://pypi.org/project/jsonschema/4.26.0/
- https://python-jsonschema.readthedocs.io/en/stable/validate/
- https://pypi.org/project/referencing/0.37.0/
- https://pypi.org/project/jsonschema-specifications/2025.9.1/
- https://pypi.org/project/attrs/25.4.0/
- https://pypi.org/project/rpds-py/0.30.0/
