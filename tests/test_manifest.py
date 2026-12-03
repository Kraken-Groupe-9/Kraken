
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "scripts"
    / "validate_manifest.py"
)


def validate(tmp_path, content):
    manifest = tmp_path / "kraken.yml"
    manifest.write_text(content, encoding="utf-8")

    return subprocess.run(
    [sys.executable, str(SCRIPT), str(manifest)],
    check=False,
    capture_output=True,
    text=True,
    )


def test_valid_manifest(tmp_path):
    result = validate(
        tmp_path,
        'schedule: "0 6 * * *"\nretries: 2\n',
    )

    assert result.returncode == 0


@pytest.mark.parametrize(
    "content",
    [
        'schedule: "invalid cron"\n',
        'schedule: "0 6 * * *"\nretries: -1\n',
        'schedule: "0 6 * * *"\nretries: deux\n',
        'schedule: "0 6 * * *"\ntimeout_minutes: 0\n',
        'schedule: "0 6 * * *"\nretry_delay_minutes: 0\n',
        'schedule: "0 6 * * *"\nenv:\n  VALUE: 123\n',
        "retries: 2\n",
    ],
)
def test_invalid_manifest(tmp_path, content):
    result = validate(tmp_path, content)

    assert result.returncode != 0


def test_missing_manifest(tmp_path):
    result = subprocess.run(
    [
        sys.executable,
        str(SCRIPT),
        str(tmp_path / "kraken.yml"),
    ],
    check=False,
    capture_output=True,
    text=True,
    )

    assert result.returncode == 0
