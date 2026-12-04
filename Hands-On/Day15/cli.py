
import argparse
import sys
import logging
from pathlib import Path

from gradebook.models import TraineeRecord
from gradebook.errors import GradebookError
from gradebook.reports import list_records, summarise
from gradebook.storage import save, load
from gradebook.services import fetch


logging.basicConfig(level=logging.WARNING)

DATA_FILE = Path("trainees.json")


def add_command(args):
    records = load(DATA_FILE) if DATA_FILE.exists() else []

    trainee = TraineeRecord(
        name=args.name,
        score=args.score
    )

    records.append(trainee)
    save(records, DATA_FILE)

    print(f"Added trainee: {trainee.name}")


def list_command(args):
    records = load(DATA_FILE)

    result = list_records(
        records,
        passing_only=args.passing_only
    )

    for trainee in result:
        print(trainee)


def summary_command(args):
    records = load(DATA_FILE)

    result = summarise(records)

    print(result)


def save_command(args):
    records = load(DATA_FILE)

    save(records, args.path)

    print(f"Records saved to {args.path}")


def load_command(args):
    records = load(args.path)

    for trainee in records:
        print(trainee)

    print(f"Loaded {len(records)} records")


def fetch_command(args):
    result = fetch(args.trainee_id)

    if result is None:
        print("Unable to fetch trainee information")
        return

    print(result)


def create_parser():

    parser = argparse.ArgumentParser(
        description="Gradebook CLI application"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True
    )

    # 1. Add command
    add_parser = subparsers.add_parser(
        "add",
        help="Add a new trainee"
    )

    add_parser.add_argument("name")
    add_parser.add_argument("score", type=float)
    add_parser.set_defaults(func=add_command)

    # 2. List command
    list_parser = subparsers.add_parser(
        "list",
        help="List trainee records"
    )

    list_parser.add_argument(
        "--passing-only",
        action="store_true"
    )

    list_parser.set_defaults(func=list_command)

    # 3. Summary command
    summary_parser = subparsers.add_parser(
        "summary",
        help="Show gradebook summary"
    )

    summary_parser.set_defaults(func=summary_command)

    # 4. Save command
    save_parser = subparsers.add_parser(
        "save",
        help="Save records to a JSON file"
    )

    save_parser.add_argument(
        "path",
        help="Destination JSON file"
    )

    save_parser.set_defaults(func=save_command)

    # 5. Load command
    load_parser = subparsers.add_parser(
        "load",
        help="Load records from a JSON file"
    )

    load_parser.add_argument(
        "path",
        help="Source JSON file"
    )

    load_parser.set_defaults(func=load_command)

    # 6. Fetch command
    fetch_parser = subparsers.add_parser(
        "fetch",
        help="Fetch trainee information from API"
    )

    fetch_parser.add_argument(
        "trainee_id",
        type=int
    )

    fetch_parser.set_defaults(func=fetch_command)

    return parser


def main():

    parser = create_parser()

    args = parser.parse_args()

    try:
        args.func(args)

    except GradebookError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
