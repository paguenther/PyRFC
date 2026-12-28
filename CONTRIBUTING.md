# Contributing to This PyRFC Fork

This repository is a personal, best-effort fork of [`SAP-archive/PyRFC`](https://github.com/SAP-archive/PyRFC). While full-scale project maintenance is out of scope, focused pull requests—such as targeted bug fixes, Python/Cython compatibility updates, or bindings for newer SAP NW RFC SDK features—are welcome.

## Scope & Expectations

- **Focused changes**: Keep pull requests small, self-contained, and accompanied by tests where possible. You can also open an [issue](https://github.com/paguenther/PyRFC/issues) to report a bug or discuss a small change beforehand.
- **Best-effort review**: Reviews happen asynchronously without guaranteed response times. External pull requests require passing CI checks and maintainer approval before merging into `main`.
- **No proprietary SDK files**: Never commit headers, shared libraries, traces, credentials, or internal hostnames from the SAP NetWeaver RFC SDK or SAP systems.

## Licensing & REUSE Compliance

Contributions to this fork are provided under the repository's [Apache-2.0](LICENSES/Apache-2.0.txt) license (no separate CLA is required). Any new files must include SPDX headers at the top so `reuse lint` passes:

```python
# SPDX-FileCopyrightText: <year> <Your Name>
#
# SPDX-License-Identifier: Apache-2.0
```

## Local Verification

### 1. SDK-free checks (same checks run in GitHub Actions CI)

Even without `SAPNWRFC_HOME`, you can run linting, Cython-to-C++ transpilation, REUSE license checks, and pure-Python unit tests:

```shell
ruff check src setup.py tests examples
ruff format --check src setup.py tests/conftest.py tests/test_pure_python.py
cython --cplus -3 -Werror -I src src/pyrfc/_cyrfc.pyx -o /tmp/_cyrfc.cpp
reuse lint
SAPNWRFC_HOME=/nonexistent python setup.py egg_info
PYTHONPATH=src pytest -v
```

### 2. Full local Cython build & offline SDK tests

When you have a local SAP NetWeaver RFC SDK (`SAPNWRFC_HOME`), build the C++ extension and run the offline SDK test suite:

```shell
export SAPNWRFC_HOME=/path/to/nwrfcsdk
export LD_LIBRARY_PATH="$SAPNWRFC_HOME/lib:${LD_LIBRARY_PATH:-}"
python -m pip install --no-build-isolation -e .
pytest -v
```
