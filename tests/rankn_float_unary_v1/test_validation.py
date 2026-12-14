#!/usr/bin/env python3
"""Verify source admission and reference-reader refusal of malformed evidence."""
import argparse
import copy
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec"), value.__dict__)
    return value


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def source_controls(parent, output):
    original = ROOT / "tools/current_runtime/rankn_float_unary_v1"
    composer = module(original / "compose.py", "unary_source_control_baseline")
    _, report = composer.compose(parent)
    assert report["source_sha256"] == "e2536fd5c8c29b1628fb8b756172474d1ce9fdf8ff7b4c4e7f58e5e0ed758167"
    mutations = {
        "f32-neg-sign-bit": ("added/rankn_f32_unary_value.hepta", b'"value":2147483648', b'"value":1073741824'),
        "f64-sign-nan": ("added/rankn_f64_unary_value.hepta", b'bool.or(is_zero,is_nan)', b'bool.and(is_zero,is_nan)'),
        "f32-load-width": ("added/rankn_f32_unary_fill.hepta", b'width:u64 = const() {"value":4}', b'width:u64 = const() {"value":8}'),
        "f64-bool-output": ("added/rankn_f64_unary_tensor.hepta", b'dtype:u64 = const() {"value":4}', b'dtype:u64 = const() {"value":1}'),
        "dispatch-opcode": ("after/command.hepta", b'"value":170', b'"value":169'),
        "missing-function": None,
        "extra-function-file": None,
        "parent-whole-byte": None,
    }
    records = []
    for index, (name, mutation) in enumerate(mutations.items()):
        stage = output / name
        directory = stage / "rankn_float_unary_v1"
        shutil.copytree(original, directory)
        inherited = stage / "rankn_f64_division_v1"
        inherited.mkdir()
        shutil.copyfile(original.parent / "rankn_f64_division_v1/compose.py", inherited / "compose.py")
        supplied_parent = parent
        if mutation is not None:
            relative, before, after = mutation
            path = directory / relative
            raw = path.read_bytes()
            assert raw.count(before) == 1
            path.write_bytes(raw.replace(before, after))
        elif name == "missing-function":
            (directory / "added/rankn_f64_unary_value.hepta").unlink()
        elif name == "extra-function-file":
            (directory / "added/unregistered.hepta").write_text("fn unregistered() -> (u64) effects(trap) entry(start)\nblock start()\n  ret()\nend\n")
        else:
            supplied_parent = stage / "changed-parent.hepta"
            supplied_parent.write_bytes(parent.read_bytes() + b"\n")
        mutated = module(directory / "compose.py", "unary_source_control_" + str(index))
        try:
            mutated.compose(supplied_parent)
        except (ValueError, OSError) as error:
            records.append(dict(name=name, status="REFUSED", exception=type(error).__name__, reason=str(error)))
        else:
            raise AssertionError("source mutant admitted: " + name)
    return records


def reference_controls(reference, output):
    reader = module(HERE / "read_reference.py", "unary_reference_control_reader")
    original_report, original_rows = reader.read(reference)
    mutations = ("logical-value", "physical-value", "input-storage-alias", "output-storage-alias", "missing-case",
                 "survivor-version", "input-retained", "duplicate-finalizer", "loaded-core", "child-exit")
    results = []
    for name in mutations:
        directory = output / name
        shutil.copytree(reference, directory)
        report = copy.deepcopy(original_report)
        rows = copy.deepcopy(original_rows)
        process = json.loads((directory / "process.json").read_bytes())
        row, call = rows[0], rows[0]["calls"][0]
        if name == "logical-value":
            call["snapshot"]["logical_hex"] = "00" + call["snapshot"]["logical_hex"][2:]
            # The selected first word may already start with zero: force one bit.
            value = bytearray.fromhex(call["snapshot"]["logical_hex"])
            value[0] ^= 1
            call["snapshot"]["logical_hex"] = value.hex()
        elif name == "physical-value":
            value = bytearray.fromhex(call["snapshot"]["physical_hex"])
            value[0] ^= 1
            call["snapshot"]["physical_hex"] = value.hex()
        elif name == "input-storage-alias":
            call["identity"]["storage_impl"] = row["initial"]["identity"]["storage_impl"]
        elif name == "output-storage-alias":
            row["calls"][1]["identity"]["storage_impl"] = call["identity"]["storage_impl"]
        elif name == "missing-case":
            rows.pop()
        elif name == "survivor-version":
            row["after_input_released"]["out_neg"]["snapshot"]["version"] += 1
        elif name == "input-retained":
            row["weak_alive_after_input"]["input"] = True
        elif name == "duplicate-finalizer":
            row["collected_callbacks"].append("input")
        elif name == "loaded-core":
            for field in ("loaded_members_before", "loaded_members_after"):
                report[field]["torch/lib/libtorch_cpu.so"]["sha256"] = "0" * 64
        elif name == "child-exit":
            process["exit_code"] = 1
        raw = b"".join((json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n").encode() for row in rows)
        encoded = gzip.compress(raw, mtime=0)
        (directory / "observations.jsonl.gz").write_bytes(encoded)
        report["observations_sha256"] = sha(encoded)
        (directory / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        stdout = (json.dumps(report, sort_keys=True) + "\n").encode()
        (directory / "process.stdout").write_bytes(stdout)
        process.update(stdout_bytes=len(stdout), stdout_sha256=sha(stdout))
        (directory / "process.json").write_text(json.dumps(process, indent=2, sort_keys=True) + "\n")
        try:
            reader.read(directory)
        except (AssertionError, ValueError, KeyError, IndexError) as error:
            results.append(dict(name=name, status="REFUSED", exception=type(error).__name__, reason=str(error)))
        else:
            raise AssertionError("reference mutant admitted: " + name)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    sources = source_controls(args.parent.resolve(), args.output / "source-controls")
    references = reference_controls(args.reference.resolve(), args.output / "reference-controls")
    report = dict(status="PASS_UNARY_SOURCE_AND_REFERENCE_REFUSAL_CONTROLS",
                  source_mutants=len(sources), source_refusals=sources,
                  reference_mutants=len(references), reference_refusals=references,
                  native_executed=False, torch_executed=False, full_pytorch_rewrite_complete=False)
    (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
