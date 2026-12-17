#!/usr/bin/env python3
"""Run the unchanged normal108 observations against a fresh local pinned Torch.

This is a new execution. It does not reuse the desktop reference's historical
custody qualification or claim to reproduce its byte-identical output.
"""
import argparse
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def provenance(root, output):
    argv, cwd = list(sys.argv), os.getcwd()
    path = root / "tests/pytorch_oracle.py"
    source = path.read_bytes()
    try:
        os.chdir(root)
        sys.argv = [str(path), "/unused-native-reference-only", str(output / "oracle-import-failure.json"),
                    str(root / "compatibility/pytorch-oracle-lock.json")]
        oracle = load(path, "layout2835_unchanged_pytorch_oracle")
    finally:
        sys.argv, _ = argv, os.chdir(cwd)
    assert path.read_bytes() == source
    assert oracle.PROVENANCE["status"] == "PASS"
    assert len(oracle.PROVENANCE["checks"]) == 11 and all(oracle.PROVENANCE["checks"].values())
    return oracle.torch, dict(oracle=oracle.PROVENANCE, original_source=pin(source),
                             same_process=True, actual_pid=os.getpid())


def reference(project, oracle_root, output):
    torch, proof = provenance(oracle_root, output)
    directory = project / "tests/lowrank_half_clone108_reference_v1"
    collector = load(directory / "collect.py", "layout2835_original_halfclone_collector")
    population = (directory / "cases.json").read_bytes()
    recipes = json.loads(population)["cases"]
    assert len(recipes) == 108
    rows = []
    for index, recipe in enumerate(recipes):
        row = collector.observe_case(torch, recipe)
        assert row["status"] == "PASS_NORMAL_ACTUAL_TORCH_HALF_CLONE"
        raw = json.dumps(row, sort_keys=True).encode()
        name = "%03d.json.gz" % index
        compressed = gzip.compress(raw, compresslevel=1, mtime=0)
        (output / name).write_bytes(compressed)
        rows.append(dict(index=index, name=name, recipe=recipe, raw=pin(raw), compressed=pin(compressed)))
    report = dict(status="PASS_FRESH_NORMAL108_REFERENCE_WITH_ORIGINAL11", cases=108,
                  rows=rows, provenance=proof, population=pin(population),
                  collector=pin((directory / "collect.py").read_bytes()),
                  torch_version=str(torch.__version__), torch_git=torch.version.git_version,
                  actual_Torch_executed=True, historical_reference_qualification_transferred=False,
                  complete_fixed_private_environment_verified=False)
    save(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "cases", "torch_version")}), flush=True)


def native(project, binary, reference_root, output):
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    directory = project / "tests/lowrank_half_clone108_native2833_v1"
    driver = load(directory / "driver.py", "layout2835_original_halfclone_driver")
    probe, wire, memory, life = [load(directory / (name + ".py"), "layout2835_" + name)
                                for name in ("probe", "protocol", "memory", "lifetime")]
    ref_raw = (reference_root / "report.json").read_bytes()
    reference_data = json.loads(ref_raw)
    assert reference_data["status"] == "PASS_FRESH_NORMAL108_REFERENCE_WITH_ORIGINAL11"
    assert reference_data["cases"] == len(reference_data["rows"]) == 108
    image = pin(binary.read_bytes())
    sources = {str(path): pin(path.read_bytes()) for path in directory.iterdir() if path.is_file()}
    results, failures, differences = [], [], {}
    for binding in reference_data["rows"]:
        compressed = (reference_root / binding["name"]).read_bytes()
        assert pin(compressed) == binding["compressed"]
        raw = gzip.decompress(compressed)
        assert pin(raw) == binding["raw"]
        expected = json.loads(raw)
        row = driver.one_case(binary, output / ("%03d" % binding["index"]), binding["recipe"], expected,
                              probe, wire, memory, life)
        if row["status"] != "PASS_NORMAL108_CASE_ALL14_FIELDS_AND_OWNER":
            failures.append(binding["index"])
        for difference in row["differences"]:
            differences[difference["field"]] = differences.get(difference["field"], 0) + 1
        result = dict(index=binding["index"], status=row["status"], frames=row["frames"], owners=row["owners"],
                      differences=len(row["differences"]), exit_code=row["exit_code"])
        results.append(result)
        print(json.dumps(result), flush=True)
    assert pin(binary.read_bytes()) == image and (reference_root / "report.json").read_bytes() == ref_raw
    assert all(pin(Path(path).read_bytes()) == identity for path, identity in sources.items())
    report = dict(status="PASS_NORMAL108_STRICT14_OWNER" if not failures else "FAIL_NORMAL108_STRICT14_OWNER",
                  cases=len(results), failures=failures, differences_by_field=differences, rows=results,
                  frames=sum(row["frames"] for row in results), owners=sum(row["owners"] for row in results),
                  native=image, reference=pin(ref_raw), sources=sources, actual_native_executed=True,
                  all_inputs_unchanged=True, complete_fixed_private_environment_verified=False,
                  historical_reference_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    save(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "cases", "failures", "differences_by_field", "frames", "owners")}), flush=True)
    assert not failures


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--mode", choices=("reference", "native"), required=True)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--oracle-root", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--binary", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    if args.mode == "reference":
        reference(args.project, args.oracle_root, args.output)
    else:
        native(args.project, args.binary, args.reference, args.output)


if __name__ == "__main__":
    main()
