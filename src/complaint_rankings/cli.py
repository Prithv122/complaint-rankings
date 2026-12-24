import argparse
from pathlib import Path

from . import analysis, data


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="complaint-rankings")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("fetch", help="download the current table and compare it with the snapshot")
    analyse = commands.add_parser("analyse", help="run the protocol and write results/")
    analyse.add_argument("--data", type=Path, default=data.SNAPSHOT)
    analyse.add_argument("--out", type=Path, default=data.ROOT / "results")
    analyse.add_argument("--replications", type=int, default=500, help="simulation replications")
    dev = commands.add_parser("dev", help="reproduce the development-year choices")
    dev.add_argument("--data", type=Path, default=data.SNAPSHOT)
    dev.add_argument("--out", type=Path, default=data.ROOT / "results")
    args = parser.parse_args(argv)

    if args.command == "fetch":
        target = data.ROOT / "data" / "raw" / "complaint_rankings.csv"
        digest = data.fetch(target)
        print(f"saved {target}\nsha256 {digest}")
        if digest == data.SHA256:
            print("identical to the committed snapshot")
        else:
            print("differs from the committed snapshot: the publisher has changed the table")
        return

    if args.command == "dev":
        result = analysis.development(data.load(args.data))
        args.out.mkdir(parents=True, exist_ok=True)
        analysis.write(args.out / "development.json", result)
        for size, entry in result["sizes"].items():
            print(f"minimum premium ${size}m")
            for key, value in entry.items():
                print(f"  {key}: {'-' if value is None else f'{value:.5f}'}")
        return

    results = analysis.run(args.data, args.out, args.replications)
    latest = max(results["q1"]["all_insurers"], key=int)
    one = results["q1"]["all_insurers"][latest]
    print(
        f"Q1 {latest}: {one['adjacent_distinguishable']} of {one['adjacent_pairs']} "
        "neighbouring pairs distinguishable"
    )
    comparison = results["q2"]["main"]["comparisons"]["shrunk_vs_raw"]
    print(
        f"Q2 shrunk vs raw: {comparison['improvement']:.1%} "
        f"[{comparison['low']:.1%}, {comparison['high']:.1%}], "
        f"pass rule {'met' if results['q2']['passed'] else 'not met'}"
    )
    print(f"results written to {args.out}")
