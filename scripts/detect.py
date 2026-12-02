
import argparse
import sys
from pathlib import Path


def detect(root: Path) -> str:
    types = []

    if (root / "dbt_project.yml").is_file():
        types.append("dbt")

    if (root / "main.ipynb").is_file():
        types.append("notebook")

    if (
        (root / "requirements.txt").is_file()
        and (root / "app/main.py").is_file()
    ):
        types.append("python")

    if len(types) != 1:
        detected = ", ".join(types) if types else "aucun"

        raise ValueError(
            f"kraken: {len(types)} types détectés ({detected}) "
            "— un dépôt doit correspondre à exactement un type."
        )

    return types[0]


def main():
    parser = argparse.ArgumentParser(
        description="Détecter le type d'un job Kraken"
    )
    parser.add_argument("root", nargs="?", default=".")
    args = parser.parse_args()

    try:
        job_type = detect(Path(args.root))
    except ValueError as err:
        print(err, file=sys.stderr)
        sys.exit(1)

    print(job_type)


if __name__ == "__main__":
    main()
