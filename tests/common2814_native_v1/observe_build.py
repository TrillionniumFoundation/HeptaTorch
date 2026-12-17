#!/usr/bin/env python3
"""Execute the complete original fourteen-cold and actual private seed-cold admission."""
import argparse
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import binding as b


def main():
    b.c.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
             "use isolated Python -I -S -B with all assertions")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    b.arguments(parser)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    try:
        result = b.bind(args)
        result["status"] = "PASS_COMPLETE_ACTUAL_COLD_ADMISSION_ONLY"
        b.c.save(args.output / "report.json", result)
        print(json.dumps(dict(status=result["status"], source_sha256=result["source_sha256"],
            native_sha256=result["native_sha256"], actual_cold_builds=result["total_actual_cold_builds"],
            source_files=len(result["all_physical_producers"]), units=result["units"], processes=result["processes"],
            report=b.c.identity(args.output / "report.json")), sort_keys=True), flush=True)
        return 0
    except BaseException:
        b.c.save(args.output / "failure.json", dict(status="FAIL_COMPLETE_ACTUAL_COLD_ADMISSION",
            traceback=traceback.format_exc(), argv=sys.argv, numerical_qualification_claimed=False))
        raise


if __name__ == "__main__":
    raise SystemExit(main())
