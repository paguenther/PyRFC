# SPDX-FileCopyrightText: 2026 Andre Günther <andre.guenther01@sap.com>
#
# SPDX-License-Identifier: Apache-2.0

import importlib
import os
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TESTS_DIR.parent

LIVE_ABAP_TEST_FILES = frozenset(
    {
        "test_client_config.py",
        "test_connection.py",
        "test_datatypes.py",
        "test_errors.py",
        "test_errors_abap.py",
        "test_function_group_mrfc.py",
        "test_function_group_stfc.py",
        "test_options.py",
        "test_rfcsdk.py",
        "test_server.py",
        "test_table_type.py",
        "test_throughput.py",
        "test_timeout.py",
        "test_wsrfc.py",
    }
)


def _has_cyrfc() -> bool:
    try:
        importlib.import_module("pyrfc._cyrfc")
    except Exception:
        return False
    return True


HAS_CYRFC = _has_cyrfc()
RUN_LIVE_TESTS = (
    HAS_CYRFC
    and os.environ.get("PYRFC_RUN_LIVE_TESTS") == "1"
    and (TESTS_DIR / "sapnwrfc.ini").is_file()
)


def pytest_ignore_collect(collection_path: Path) -> bool:
    name = collection_path.name
    if not name.startswith("test_") or collection_path.suffix != ".py":
        return False

    if name == "test_package.py":
        return not (REPO_ROOT / ".tox" / "pack" / "tmp").is_dir()

    if name in LIVE_ABAP_TEST_FILES:
        return not RUN_LIVE_TESTS

    if name.startswith("test_pure_"):
        return False

    return not HAS_CYRFC
