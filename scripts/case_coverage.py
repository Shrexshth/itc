#!/usr/bin/env python3
"""
Case Coverage Scanner for 7teen ITC Follow-up Portal.
Parses docs/MASTER.md for all edge case IDs in Section 3 (R, F, U, A, B, O series)
and scans test suites (Python pytest & TypeScript vitest/playwright) for coverage.
"""

import os
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MASTER_DOC = REPO_ROOT / "docs" / "MASTER.md"
TEST_DIRS = [
    REPO_ROOT / "apps" / "api" / "tests",
    REPO_ROOT / "apps" / "web" / "tests",
    REPO_ROOT / "apps" / "web" / "src",
]

CASE_ID_PATTERN = re.compile(r"^\|\s*([RFUABO]\d{2})\s*\|")


def extract_case_ids(master_file: Path) -> dict[str, list[str]]:
    if not master_file.exists():
        print(f"Error: Master file not found at {master_file}", file=sys.stderr)
        sys.exit(1)

    categories: dict[str, list[str]] = {
        "U": [],
        "R": [],
        "F": [],
        "A": [],
        "B": [],
        "O": [],
    }

    with open(master_file, "r", encoding="utf-8") as f:
        for line in f:
            match = CASE_ID_PATTERN.match(line.strip())
            if match:
                case_id = match.group(1)
                prefix = case_id[0]
                if prefix in categories and case_id not in categories[prefix]:
                    categories[prefix].append(case_id)

    return categories


def find_covered_case_ids(test_dirs: list[Path]) -> set[str]:
    covered = set()
    test_file_extensions = {".py", ".ts", ".tsx", ".js", ".jsx"}

    for tdir in test_dirs:
        if not tdir.exists():
            continue
        for root, _, files in os.walk(tdir):
            for file in files:
                ext = Path(file).suffix
                if ext in test_file_extensions:
                    filepath = Path(root) / file
                    try:
                        content = filepath.read_text(encoding="utf-8", errors="ignore")
                        for match in re.finditer(r"\b([RFUABO]\d{2})\b", content):
                            covered.add(match.group(1))
                    except Exception as e:
                        print(f"Warning: could not read {filepath}: {e}", file=sys.stderr)

    return covered


def main():
    strict = "--strict" in sys.argv or os.environ.get("STRICT_CASE_COVERAGE") == "1"
    categories = extract_case_ids(MASTER_DOC)
    covered = find_covered_case_ids(TEST_DIRS)

    total_cases = 0
    total_covered = 0

    print("=" * 60)
    print(" 7teen ITC Follow-up Portal: Edge-Case Test Coverage")
    print("=" * 60)

    category_names = {
        "U": "Uploads & Parsing (U)",
        "R": "Reconciliation Core (R)",
        "F": "Follow-up & Channels (F)",
        "A": "Access & Security (A)",
        "B": "Billing & Limits (B)",
        "O": "Operations & Schedulers (O)",
    }

    untested_all = []

    for prefix, name in category_names.items():
        case_list = categories.get(prefix, [])
        cat_total = len(case_list)
        cat_covered = [cid for cid in case_list if cid in covered]
        cat_untested = [cid for cid in case_list if cid not in covered]

        total_cases += cat_total
        total_covered += len(cat_covered)
        untested_all.extend(cat_untested)

        pct = (len(cat_covered) / cat_total * 100) if cat_total > 0 else 0.0
        print(f"\n{name}: {len(cat_covered)}/{cat_total} covered ({pct:.1f}%)")
        if cat_untested:
            print(f"  Missing: {', '.join(cat_untested[:15])}{'...' if len(cat_untested) > 15 else ''}")

    print("\n" + "-" * 60)
    overall_pct = (total_covered / total_cases * 100) if total_cases > 0 else 0.0
    print(f"TOTAL COVERAGE: {total_covered}/{total_cases} ({overall_pct:.1f}%)")
    print("-" * 60)

    if untested_all and strict:
        print(f"\nFAILED: {len(untested_all)} edge case IDs are untested (strict mode enabled).", file=sys.stderr)
        sys.exit(1)
    else:
        if untested_all:
            print(f"\nINFO: Non-blocking mode (Phase P0-P17). {len(untested_all)} case IDs pending implementation.")
        else:
            print("\nSUCCESS: All edge case IDs have automated test coverage!")
        sys.exit(0)


if __name__ == "__main__":
    main()
