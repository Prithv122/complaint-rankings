import argparse

from . import data


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="complaint-rankings")
    parser.add_argument("command", choices=["fetch"])
    parser.parse_args(argv)
    target = data.ROOT / "data" / "raw" / "complaint_rankings.csv"
    digest = data.fetch(target)
    print(f"saved {target}\nsha256 {digest}")
    if digest == data.SHA256:
        print("identical to the committed snapshot")
    else:
        print("differs from the committed snapshot: the publisher has changed the table")
