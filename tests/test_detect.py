
import pytest

from scripts.detect import detect


def test_detect_python(tmp_path):
    (tmp_path / "requirements.txt").touch()
    (tmp_path / "app").mkdir()
    (tmp_path / "app/main.py").touch()

    assert detect(tmp_path) == "python"


def test_detect_dbt(tmp_path):
    (tmp_path / "dbt_project.yml").touch()

    assert detect(tmp_path) == "dbt"


def test_detect_notebook(tmp_path):
    (tmp_path / "main.ipynb").touch()

    assert detect(tmp_path) == "notebook"


def test_detect_no_type(tmp_path):
    with pytest.raises(ValueError):
        detect(tmp_path)


def test_detect_multiple_types(tmp_path):
    (tmp_path / "dbt_project.yml").touch()
    (tmp_path / "main.ipynb").touch()

    with pytest.raises(ValueError):
        detect(tmp_path)


def test_requirements_alone_is_not_python(tmp_path):
    (tmp_path / "requirements.txt").touch()

    with pytest.raises(ValueError):
        detect(tmp_path)
