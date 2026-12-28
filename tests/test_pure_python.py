# SPDX-FileCopyrightText: 2026 Andre Günther <andre.guenther01@sap.com>
#
# SPDX-License-Identifier: Apache-2.0

import os
import subprocess
import sys
import tarfile
from enum import Enum
from pathlib import Path

import pyrfc
import pytest
from pyrfc._exception import (
    ABAPApplicationError,
    ABAPRuntimeError,
    CommunicationError,
    ExternalApplicationError,
    ExternalAuthorizationError,
    ExternalRuntimeError,
    LogonError,
    RcCodeText,
    RFCError,
    RFCLibError,
    RFCTypeError,
)
from pyrfc._utils import enum_names, enum_values

REPO_ROOT = Path(__file__).resolve().parent.parent


class _SampleEnum(Enum):
    ALPHA = 10
    BETA = 20


def test_package_version_metadata():
    assert isinstance(pyrfc.__version__, str)
    assert pyrfc.__version__
    assert pyrfc.__version_info__ == tuple(pyrfc.__version__.split("."))


def test_enum_utils():
    assert enum_names(_SampleEnum) == {"ALPHA", "BETA"}
    assert enum_values(_SampleEnum) == {10, 20}


@pytest.mark.parametrize(
    "exc_cls",
    [
        ABAPApplicationError,
        ABAPRuntimeError,
        CommunicationError,
        ExternalApplicationError,
        ExternalAuthorizationError,
        ExternalRuntimeError,
        LogonError,
        RFCTypeError,
    ],
)
def test_exception_inheritance(exc_cls):
    err = exc_cls("boom")
    assert isinstance(err, RFCLibError)
    assert isinstance(err, RFCError)
    assert isinstance(err, Exception)


def test_rfclib_error_formatting_known_unknown_and_none_codes():
    known = RFCLibError(
        message="Invalid handle",
        code=RcCodeText.RFC_INVALID_HANDLE.value,
        key="RFC_INVALID_HANDLE",
        msg_class="SR",
        msg_type="E",
        msg_number="001",
        msg_v1="V1",
    )
    rendered_known = str(known)
    assert f"rc={RcCodeText.RFC_INVALID_HANDLE.value}" in rendered_known
    assert "key=RFC_INVALID_HANDLE" in rendered_known
    assert "message=Invalid handle" in rendered_known
    assert "class=SR, type=E, number=001, v1-4:=V1;None;None;None" in rendered_known

    none_code = RFCLibError(message="Unspecified")
    assert "(rc=None): key=None, message=Unspecified" in str(none_code)

    unknown_code = RFCLibError(message="Mystery", code=9999, key="CUSTOM")
    assert str(unknown_code).startswith("?? (rc=9999): key=CUSTOM, message=Mystery")


def test_logon_error_defaults():
    err = LogonError("Name or password is incorrect")
    assert err.code == 2
    assert err.key == "RFC_LOGON_FAILURE"
    assert err.message == "Name or password is incorrect"


def test_setup_py_requires_sapnwrfc_home():
    env = os.environ.copy()
    env.pop("SAPNWRFC_HOME", None)
    proc = subprocess.run(
        [sys.executable, "setup.py", "--name"],
        cwd=REPO_ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode != 0
    assert "Environment variable SAPNWRFC_HOME not set." in proc.stderr


def test_sdist_build_and_archive_contents(tmp_path):
    env = os.environ.copy()
    env["SAPNWRFC_HOME"] = str(tmp_path / "placeholder-sdk")
    proc = subprocess.run(
        [sys.executable, "setup.py", "sdist", "--dist-dir", str(tmp_path)],
        cwd=REPO_ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr

    archives = list(tmp_path.glob("pyrfc-*.tar.gz"))
    assert len(archives) == 1

    with tarfile.open(archives[0], "r:gz") as tar:
        pkg_files = [
            Path(member.name).name
            for member in tar.getmembers()
            if member.isfile() and "/src/pyrfc/" in member.name
        ]
    exts = {fn.rsplit(".", 1)[-1] for fn in pkg_files}
    assert {"py", "pxd", "pyx"}.issubset(exts)
    assert "so" not in exts
    assert "pyd" not in exts
