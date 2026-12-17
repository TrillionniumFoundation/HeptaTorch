#!/usr/bin/env python3
"""Execute all unchanged original 54 clone-input matmul test bodies on this image."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

SOURCE = "4836bfe73403e3cbd3e46d7f0310d54a0ccf8853095d59b5b79a25421d329441"
NATIVE = "ef84710a882734b793872a94b959f17e84f3d93e5a9e2305aed9c60d74f03725"
ORIGINAL = "21b0c37324eea3518c66b790b5db67e2739ad028895a568842e0cd3a1c101a01"


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--support", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    options = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "original actual native test transport executes in isolated Python")
    source = (options.build / "runtime.hepta").read_bytes()
    native = (options.build / "heptatorch").read_bytes()
    build_raw = (options.build / "build.json").read_bytes(); build = json.loads(build_raw)
    need(pin(source)["sha256"] == SOURCE and pin(native)["sha256"] == NATIVE
         and build["source_sha256"] == SOURCE and build["native_sha256"] == NATIVE
         and build["functions"] == 2962 and build["status"] == "PASS_NATIVE_BUILD_ONLY",
         "exact complete successor native source and executable")
    original = options.support / "native48.py"
    need(pin(original.read_bytes())["sha256"] == ORIGINAL, "complete unchanged original 54-case test")
    sources = {path.name: pin(path.read_bytes()) for path in options.support.glob("*.py")}
    spec = importlib.util.spec_from_file_location("f64_unary_matmul_original54", original)
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    cases = module.literals(); need(len(cases) == 54, "all original 54 literal cases")
    wire, memory, lifetime, observer = [module.mod(name) for name in ("protocol", "memory", "lifetime", "probe")]
    options.output.mkdir(parents=True, exist_ok=False)
    rows = []
    for index, case in enumerate(cases):
        row = module.execute((options.build / "heptatorch").resolve(), options.output / f"{index:02d}",
                             index, case, wire, memory, lifetime, observer)
        rows.append(row)
        print(json.dumps(dict(index=index, name=row["name"], status=row["status"], error=row["error"])), flush=True)
    need(sources == {path.name: pin(path.read_bytes()) for path in options.support.glob("*.py")},
         "every original support source unchanged")
    need((options.build / "runtime.hepta").read_bytes() == source
         and (options.build / "heptatorch").read_bytes() == native
         and (options.build / "build.json").read_bytes() == build_raw, "complete candidate build unchanged")
    failed = [row["name"] for row in rows if row["status"] != "PASS_ACTUAL_NATIVE_EXACT_INTEGER_F64_LEAF_MATMUL_AD"]
    report = dict(schema="heptatorch.f64-unary-input-matmul.original54.v1", status="FAIL" if failed else "PASS",
                  failed=failed, cases=54, rows=rows, source=pin(source), native=pin(native), build=pin(build_raw),
                  original_sources=sources, original_execute_and_expect_functions_unmodified=True,
                  frames=sum(row["frames"] for row in rows),
                  complete_owner_endpoints=sum(row["complete_Owner_endpoints"] for row in rows),
                  native_executed=True, actual_PyTorch_reference_executed=False,
                  original_integer_oracle_does_not_qualify_versions_or_zero_sign=True,
                  full_pytorch_rewrite_complete=False)
    (options.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "cases", "failed", "frames", "complete_owner_endpoints")}), flush=True)
    return int(bool(failed))


if __name__ == "__main__":
    raise SystemExit(main())
