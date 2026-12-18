"""Score a resume against one or more job descriptions.

Usage:
    python cli.py samples/resume_ml_engineer.txt samples/jd_*.txt
"""
from __future__ import annotations

import argparse
from pathlib import Path

from matcher import match
from matcher.io import read_file


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("resume")
    parser.add_argument("jobs", nargs="+")
    args = parser.parse_args()

    resume = read_file(args.resume)
    reports = sorted(((Path(j).stem, match(resume, read_file(j))) for j in args.jobs),
                     key=lambda x: x[1].score, reverse=True)

    for name, r in reports:
        print(f"\n{name}: {r.score:.0f}/100 — {r.verdict}")
        print(f"  required covered : {r.required_coverage:.0%}  {', '.join(r.matched_required) or '-'}")
        print(f"  missing required : {', '.join(r.missing_required) or 'none'}")
        print(f"  missing preferred: {', '.join(r.missing_preferred) or 'none'}")
        for tip in r.suggestions:
            print(f"  • {tip}")


if __name__ == "__main__":
    main()
