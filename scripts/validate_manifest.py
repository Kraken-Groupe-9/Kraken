
import argparse
import json
import sys
from pathlib import Path

import yaml
from croniter import croniter
from jsonschema import validate
from jsonschema.exceptions import ValidationError


def main():
    parser = argparse.ArgumentParser(
        description="Validate a Kraken manifest"
    )
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()

    manifest_path = args.manifest

    if not manifest_path.exists():
        print("No kraken.yml: deployment will be skipped.")
        return

    schema_path = (
        Path(__file__).resolve().parent.parent
        / "schema"
        / "kraken.schema.json"
    )

    try:
        schema = json.loads(
            schema_path.read_text(encoding="utf-8")
        )

        manifest = yaml.safe_load(
            manifest_path.read_text(encoding="utf-8")
        )

        validate(instance=manifest, schema=schema)

        schedule = manifest["schedule"]

        if (
            len(schedule.split()) != 5
            or not croniter.is_valid(schedule)
        ):
            raise ValueError(
                f"Invalid cron expression: {schedule}"
            )

    except ValidationError as err:
        field = ".".join(map(str, err.absolute_path)) or "manifest"

        print(
            f"Invalid manifest ({field}): {err.message}",
            file=sys.stderr,
        )
        sys.exit(1)

    except (ValueError, yaml.YAMLError, OSError) as err:
        print(f"Invalid manifest: {err}", file=sys.stderr)
        sys.exit(1)

    print("Kraken manifest is valid.")


if __name__ == "__main__":
    main()
