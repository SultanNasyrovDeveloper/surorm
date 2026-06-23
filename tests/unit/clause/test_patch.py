from surorm.clause import PatchClause


def test_patch_single_operation():
    assert (
        PatchClause([{'op': 'replace', 'path': '/age', 'value': 31}]).sql()
        == 'PATCH [{ op: "replace", path: "/age", value: 31 }]'
    )


def test_patch_multiple_operations():
    ops = [
        {'op': 'replace', 'path': '/age', 'value': 31},
        {'op': 'remove', 'path': '/city'},
    ]
    assert (
        PatchClause(ops).sql()
        == 'PATCH [{ op: "replace", path: "/age", value: 31 }, { op: "remove", path: "/city" }]'
    )


def test_patch_with_string_target():
    assert (
        PatchClause([{'op': 'replace', 'path': '/age', 'value': 31}], target='user').sql()
        == 'PATCH [{ op: "replace", path: "/age", value: 31 }]'
    )
