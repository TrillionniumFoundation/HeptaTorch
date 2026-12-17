#!/usr/bin/env python3
"""Run the unchanged command58 observer on the nontrivial numeric population."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "f64_partial_matmul_v1/native.py"


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--identity", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--support", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--population", type=Path, default=HERE)
    parser.add_argument("--limit", type=int)
    options = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated native execution with no Torch import")
    original_raw = ORIGINAL.read_bytes()
    original = load(ORIGINAL, "f64_numeric_unchanged_native")
    identity_raw = options.identity.read_bytes(); identity = json.loads(identity_raw)
    source = (options.build / "runtime.hepta").read_bytes()
    binary = (options.build / "heptatorch").read_bytes()
    build_raw = (options.build / "build.json").read_bytes(); build = json.loads(build_raw)
    need(pin(source)["sha256"] == identity["source_sha256"]
         and pin(binary)["sha256"] == identity["native_sha256"]
         and build["status"] == "PASS_NATIVE_BUILD_ONLY"
         and build["functions"] == identity["functions"]
         and build["source_sha256"] == identity["source_sha256"]
         and build["native_sha256"] == identity["native_sha256"], "explicit frozen source and native identity")
    case_path = options.population / "cases.json"
    cases_raw = case_path.read_bytes(); cases = json.loads(cases_raw)["cases"]
    reference_raw = options.reference.read_bytes(); reference = json.loads(reference_raw)
    need(reference["status"] == "PASS" and reference["cases"] == len(cases)
         and reference["case_source"] == pin(cases_raw)
         and len(reference["oracle_provenance"]["checks"]) == 11
         and all(reference["oracle_provenance"]["checks"].values()), "unchanged complete fixed reference")
    support = {p.name: pin(p.read_bytes()) for p in sorted(options.support.glob("*.py"))}
    modules = [original.module(options.support, name) for name in ("protocol", "memory", "lifetime", "probe")]
    options.output.mkdir(parents=True, exist_ok=False)
    count = len(cases) if options.limit is None else options.limit
    need(1 <= count <= len(cases), "diagnostic prefix within fixed population")
    rows = []
    for index, (case, actual) in enumerate(zip(cases[:count], reference["rows"][:count])):
        row = original.execute((options.build / "heptatorch").resolve(), options.output / f"{index:02d}",
                               case, actual, modules)
        rows.append(row)
        print(json.dumps(dict(index=index, name=row["name"], status=row["status"],
                              differences=len(row["differences"]), error=row["error"])), flush=True)
    need(ORIGINAL.read_bytes() == original_raw and options.reference.read_bytes() == reference_raw
         and case_path.read_bytes() == cases_raw, "original observer, reference and cases unchanged")
    need((options.build / "runtime.hepta").read_bytes() == source
         and (options.build / "heptatorch").read_bytes() == binary, "actual runtime unchanged")
    need({p.name: pin(p.read_bytes()) for p in sorted(options.support.glob("*.py"))} == support,
         "original complete Owner support unchanged")
    failures = [row["name"] for row in rows if row["status"] != "PASS"]
    result = dict(schema="heptatorch.f64-unary-numeric.native.v1", status="FAIL" if failures else "PASS",
                  cases=len(rows), full_scope=len(cases), diagnostic_prefix=count != len(cases), failed=failures,
                  rows=rows, source=pin(source), native=pin(binary), build=pin(build_raw), identity=pin(identity_raw),
                  fixed_reference=pin(reference_raw), reused_native_observer=pin(original_raw), support=support,
                  case_source=pin(cases_raw), case_path=str(case_path),
                  frames=sum(row["frames"] for row in rows),
                  complete_owner_endpoints=sum(row["owners"] for row in rows),
                  exact_logical_and_storage_bits=True, exact_layout_and_versions=True,
                  unchanged_execute_function=True, native_executed=True,
                  full_pytorch_rewrite_complete=False)
    (options.output / "report.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ("status", "cases", "failed", "frames", "complete_owner_endpoints")}), flush=True)
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
