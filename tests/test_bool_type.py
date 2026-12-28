# SPDX-FileCopyrightText: 2026 Andre Günther <andre.guenther01@sap.com>
#
# SPDX-License-Identifier: Apache-2.0

import pyrfc
import pytest
from pyrfc import FunctionDescription, RfcFieldType, TypeDescription

_roundtrip_function_container = pyrfc._cyrfc._roundtrip_function_container


def _build_bool_function_description():
    struct_desc = TypeDescription("ZBOOL_STRUCT", nuc_length=8, uc_length=8)
    struct_desc.add_field(
        name="FLAG_A",
        field_type="RFCTYPE_BOOL",
        nuc_length=1,
        uc_length=1,
        nuc_offset=0,
        uc_offset=0,
    )
    struct_desc.add_field(
        name="FLAG_B",
        field_type="RFCTYPE_BOOL",
        nuc_length=1,
        uc_length=1,
        nuc_offset=1,
        uc_offset=1,
    )
    struct_desc.add_field(
        name="COUNT",
        field_type="RFCTYPE_INT",
        nuc_length=4,
        uc_length=4,
        nuc_offset=4,
        uc_offset=4,
    )

    func_desc = FunctionDescription("Z_TEST_ABAP_BOOL_B")
    func_desc.add_parameter(
        name="IV_TRUE",
        parameter_type="RFCTYPE_BOOL",
        direction="RFC_IMPORT",
        nuc_length=1,
        uc_length=1,
    )
    func_desc.add_parameter(
        name="IV_FALSE",
        parameter_type="RFCTYPE_BOOL",
        direction="RFC_IMPORT",
        nuc_length=1,
        uc_length=1,
    )
    func_desc.add_parameter(
        name="EV_UNSET",
        parameter_type="RFCTYPE_BOOL",
        direction="RFC_EXPORT",
        nuc_length=1,
        uc_length=1,
    )
    func_desc.add_parameter(
        name="CV_TOGGLE",
        parameter_type="RFCTYPE_BOOL",
        direction="RFC_CHANGING",
        nuc_length=1,
        uc_length=1,
    )
    func_desc.add_parameter(
        name="IS_FLAGS",
        parameter_type="RFCTYPE_STRUCTURE",
        direction="RFC_IMPORT",
        nuc_length=8,
        uc_length=8,
        type_description=struct_desc,
    )
    func_desc.add_parameter(
        name="IT_FLAGS",
        parameter_type="RFCTYPE_TABLE",
        direction="RFC_TABLES",
        nuc_length=8,
        uc_length=8,
        type_description=struct_desc,
    )
    return func_desc


def test_rfc_field_type_exposes_bool():
    assert RfcFieldType.RFCTYPE_BOX.value == 41
    assert RfcFieldType.RFCTYPE_GENERIC_BOX.value == 42
    assert RfcFieldType.RFCTYPE_BOOL.value == 43
    assert RfcFieldType(43) is RfcFieldType.RFCTYPE_BOOL


def test_bool_container_roundtrip_and_metadata():
    func_desc = _build_bool_function_description()
    wrapped_desc, wrapped_values = _roundtrip_function_container(
        func_desc,
        {
            "IV_TRUE": True,
            "IV_FALSE": False,
            "CV_TOGGLE": True,
            "IS_FLAGS": {"FLAG_A": True, "FLAG_B": False, "COUNT": 7},
            "IT_FLAGS": [
                {"FLAG_A": False, "FLAG_B": True, "COUNT": 1},
                {"FLAG_A": True, "FLAG_B": True, "COUNT": 2},
            ],
        },
    )

    params_by_name = {param["name"]: param for param in wrapped_desc.parameters}
    assert params_by_name["IV_TRUE"]["parameter_type"] == "RFCTYPE_BOOL"
    assert params_by_name["IV_TRUE"]["nuc_length"] == 1
    assert params_by_name["IV_TRUE"]["uc_length"] == 1
    struct_fields = {
        field["name"]: field
        for field in params_by_name["IS_FLAGS"]["type_description"].fields
    }
    assert struct_fields["FLAG_A"]["field_type"] == "RFCTYPE_BOOL"
    assert struct_fields["FLAG_B"]["field_type"] == "RFCTYPE_BOOL"

    assert wrapped_values["IV_TRUE"] is True
    assert wrapped_values["IV_FALSE"] is False
    assert wrapped_values["EV_UNSET"] is False
    assert wrapped_values["CV_TOGGLE"] is True
    assert type(wrapped_values["IV_TRUE"]) is bool
    assert type(wrapped_values["EV_UNSET"]) is bool

    assert wrapped_values["IS_FLAGS"] == {"FLAG_A": True, "FLAG_B": False, "COUNT": 7}
    assert wrapped_values["IS_FLAGS"]["FLAG_A"] is True
    assert wrapped_values["IS_FLAGS"]["FLAG_B"] is False
    assert wrapped_values["IT_FLAGS"] == [
        {"FLAG_A": False, "FLAG_B": True, "COUNT": 1},
        {"FLAG_A": True, "FLAG_B": True, "COUNT": 2},
    ]


@pytest.mark.parametrize("bad_value", [1, 0, "X", "", "true", 1.0, None])
def test_bool_parameter_rejects_non_bool(bad_value):
    func_desc = _build_bool_function_description()
    with pytest.raises(TypeError) as ex:
        _roundtrip_function_container(func_desc, {"IV_TRUE": bad_value})
    error = ex.value
    assert error.args[0] == "a boolean required, received"
    assert error.args[1] == bad_value
    assert error.args[2] == "of type"
    assert error.args[3] is type(bad_value)
    assert error.args[4] == "IV_TRUE"


def test_bool_structure_and_table_fields_attach_field_path_on_type_error():
    func_desc = _build_bool_function_description()

    with pytest.raises(TypeError) as struct_ex:
        _roundtrip_function_container(func_desc, {"IS_FLAGS": {"FLAG_A": "X"}})
    assert struct_ex.value.args == (
        "a boolean required, received",
        "X",
        "of type",
        str,
        "FLAG_A",
        "IS_FLAGS",
    )

    with pytest.raises(TypeError) as table_ex:
        _roundtrip_function_container(func_desc, {"IT_FLAGS": [{"FLAG_B": 1}]})
    assert table_ex.value.args == (
        "a boolean required, received",
        1,
        "of type",
        int,
        "FLAG_B",
        "IT_FLAGS",
    )


def test_int_field_still_rejects_bool():
    func_desc = _build_bool_function_description()
    with pytest.raises(TypeError) as ex:
        _roundtrip_function_container(func_desc, {"IS_FLAGS": {"COUNT": True}})
    assert ex.value.args == (
        "an integer required, received",
        True,
        "of type",
        bool,
        "COUNT",
        "IS_FLAGS",
    )
