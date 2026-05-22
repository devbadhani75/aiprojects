#!/usr/bin/env python3
"""
Local testing script for the LLM Rankings service.
Runs the data fetcher and outputs CSV to stdout or a local file.
"""

import argparse
import importlib.util
import sys
from pathlib import Path

# Direct import to avoid triggering azure.functions import from __init__.py
def import_module_from_path(module_name: str, file_path: Path):
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module

project_root = Path(__file__).parent.parent
fetcher_module = import_module_from_path(
    "llm_data_fetcher",
    project_root / "llm_rankings_timer" / "llm_data_fetcher.py"
)
LLMDataFetcher = fetcher_module.LLMDataFetcher


def main():
    parser = argparse.ArgumentParser(
        description="Test LLM Rankings data fetcher locally"
    )
    parser.add_argument(
        "-o", "--output",
        type=str,
        default=None,
        help="Output file path (default: stdout)"
    )
    parser.add_argument(
        "-n", "--limit",
        type=int,
        default=20,
        help="Number of LLMs to fetch (default: 20)"
    )
    args = parser.parse_args()

    fetcher = LLMDataFetcher()
    rankings = fetcher.get_top_llms(limit=args.limit)

    if not rankings:
        print("Error: No rankings retrieved", file=sys.stderr)
        sys.exit(1)

    csv_content = fetcher.to_csv(rankings)

    if args.output:
        output_path = Path(args.output)
        output_path.write_text(csv_content, encoding="utf-8")
        print(f"CSV written to: {output_path}")
    else:
        print(csv_content)

    print(f"\nRetrieved {len(rankings)} LLM rankings", file=sys.stderr)


if __name__ == "__main__":
    main()
