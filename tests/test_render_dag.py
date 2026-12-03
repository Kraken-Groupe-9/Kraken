
import ast
import subprocess
import sys
from pathlib import Path

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "scripts"
    / "render_dag.py"
)


def test_render_dag(tmp_path):
    manifest = tmp_path / "kraken.yml"

    manifest.write_text(
        'schedule: "0 6 * * *"\n'
        "retries: 2\n"
        "retry_delay_minutes: 5\n"
        "timeout_minutes: 30\n"
        "env:\n"
        '  MODE: "test"\n',
        encoding="utf-8",
    )

    sha = "a" * 40
    image = f"ghcr.io/kraken-groupe-9/test-job:{sha}"
    out_dir = tmp_path / "dags"
    out_dir.mkdir()

    subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--manifest", str(manifest),
            "--dag-id", "test-job",
            "--image", image,
            "--commit", sha,
            "--out-dir", str(out_dir),
        ],
        check=True,
    )

    dag = out_dir / "test-job.py"

    assert dag.exists()

    content = dag.read_text(encoding="utf-8")

    ast.parse(content)

    assert image in content
    assert "0 6 * * *" in content
    assert '"retries": 2' in content
    assert "timedelta(minutes=30)" in content
    assert "MODE" in content
    assert "DockerOperator" in content
