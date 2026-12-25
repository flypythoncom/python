import json

import pytest

from tools import verify_paths


@pytest.mark.parametrize(
    ("kind", "key"),
    [("course", "course"), ("module", "ref")],
)
@pytest.mark.parametrize(
    "fields",
    [{}, {"value": ""}, {"value": "   "}, {"value": None}, {"value": 123}],
)
def test_invalid_reference(tmp_path, monkeypatch, kind, key, fields):
    monkeypatch.setattr(verify_paths, "ROOT", tmp_path)
    (tmp_path / "courses").mkdir()

    data = dict.fromkeys(verify_paths.REQUIRED_FIELDS, "test")
    data["badge"] = {
        "id": "test",
        "name_en": "test",
        "name_zh": "test",
    }

    module = {
        "id": "test",
        "order": 0,
        "kind": kind,
        "points": 10,
    }

    if "value" in fields:
        module[key] = fields["value"]

    data["modules"] = [module]

    path_file = tmp_path / "path.json"
    path_file.write_text(json.dumps(data), encoding="utf-8")

    problems = verify_paths.check_path(path_file)

    assert any(f"invalid {kind} reference" in problem for problem in problems)
