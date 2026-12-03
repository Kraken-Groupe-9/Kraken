
"""Generate an Airflow DAG from a Kraken job manifest."""

import argparse
import json
import re
import sys
from pathlib import Path

import yaml
from croniter import croniter
from jsonschema import validate
from jsonschema.exceptions import ValidationError


TEMPLATE = """from datetime import datetime, timedelta

from airflow.providers.docker.operators.docker import DockerOperator
from airflow.sdk import DAG

with DAG(
    dag_id={dag_id},
    schedule={schedule},
    start_date=datetime(2026, 11, 1),
    catchup=False,
    default_args={{
        "retries": {retries},
        "retry_delay": timedelta(minutes={retry_delay}),
    }},
    tags=["kraken", {commit_tag}],
):
    DockerOperator(
        task_id="run_job",
        image={image},
        execution_timeout=timedelta(minutes={timeout}),
        mount_tmp_dir=False,
        auto_remove="success",
        environment={env},
    )
"""


def render(manifest, dag_id, image, commit):
    schema_path = (
        Path(__file__).resolve().parent.parent
        / "schema"
        / "kraken.schema.json"
    )

    schema = json.loads(
        schema_path.read_text(encoding="utf-8")
    )

    validate(instance=manifest, schema=schema)

    schedule = manifest["schedule"]

    if (
        len(schedule.split()) != 5
        or not croniter.is_valid(schedule)
    ):
        raise ValueError(f"Invalid cron: {schedule}")

    if not re.fullmatch(r"[A-Za-z0-9_.-]+", dag_id):
        raise ValueError(f"Invalid DAG ID: {dag_id}")

    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError(f"Invalid commit SHA: {commit}")

    if not re.fullmatch(
        r"ghcr\.io/[a-z0-9._-]+/[a-z0-9._-]+:[0-9a-f]{40}",
        image,
    ):
        raise ValueError(f"Invalid image: {image}")

    if image.rsplit(":", 1)[1] != commit:
        raise ValueError("Image tag does not match commit SHA")

    return TEMPLATE.format(
        dag_id=repr(dag_id),
        schedule=repr(schedule),
        retries=manifest.get("retries", 0),
        retry_delay=manifest.get("retry_delay_minutes", 5),
        timeout=manifest.get("timeout_minutes", 60),
        env=repr(manifest.get("env", {})),
        image=repr(image),
        commit_tag=repr(f"commit:{commit}"),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)

    parser.add_argument("--manifest", required=True)
    parser.add_argument("--dag-id", required=True)
    parser.add_argument("--image", required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--out-dir", required=True)

    args = parser.parse_args()

    try:
        manifest = yaml.safe_load(
            Path(args.manifest).read_text(encoding="utf-8")
        )

        code = render(
            manifest,
            args.dag_id,
            args.image,
            args.commit,
        )

        out_file = Path(args.out_dir) / f"{args.dag_id}.py"
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out_file.write_text(code, encoding="utf-8")

        print(f"DAG generated: {out_file}")

    except (
        OSError,
        ValueError,
        yaml.YAMLError,
        ValidationError,
    ) as err:
        print(f"ERROR: {err}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
