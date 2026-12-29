"""CLI to download external benchmark datasets into git-ignored ``data/<domain>/``.

Examples:
    .venv/bin/python -m shared.data.fetch --all
    .venv/bin/python -m shared.data.fetch --domain tsp vrp top
    .venv/bin/python -m shared.data.fetch --domain portfolio knapsack pfsp rcpsp
"""

from __future__ import annotations

import argparse

from shared.data.fetchers import FETCHERS, fetch_domain


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Fetch benchmark datasets into local git-ignored data/ directories."
    )
    parser.add_argument(
        "--domain",
        nargs="+",
        choices=sorted(FETCHERS),
        help="One or more dataset domains to download.",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Download default suites for all registered domains (A + B).",
    )
    parser.add_argument(
        "--names",
        nargs="+",
        help="Optional explicit instance names (valid when fetching a single domain).",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-download even if files already exist locally.",
    )
    args = parser.parse_args(argv)

    domains = sorted(FETCHERS) if args.all or not args.domain else args.domain
    if args.names and len(domains) != 1:
        parser.error("--names can only be used with a single --domain.")

    for dom in domains:
        report = fetch_domain(dom, names=args.names, force=args.force)
        print(
            f"[{report.domain:<9}] target={report.target_dir} | "
            f"downloaded={len(report.downloaded)} cached={len(report.skipped)}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
