#!/usr/bin/env python3
"""Bind every canonical2483 source and both fresh cold images before original backward tests."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = dict(bytes=7734059, sha256="43783e6332706cbf05d57f882d552b915d7a479070c93e752041e019709b7284")
NATIVE = dict(bytes=9396224, sha256="acd5a359169744d85c2456abcf98860aca0c9edf2d7c3073089ce345b85243dd")
CANONICAL = "tests/canonical_leaf2483_binary_v1/binding.py"
CANONICAL_PIN = dict(bytes=36510, sha256="36f4d4bae55fb1b29609e6b2f64f2941c01ed5b91064f68d3dc039797dc9af89")
PHYSICAL = "tests/unified_autograd_recorded_v1/run.py"
PHYSICAL_PIN = dict(bytes=15479, sha256="e9f701389222e79d4eca3a2b142ec18339a02e94933496f2aff806867308dc18")
OLD_LINKER = "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"
IMAGE16 = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"


def need(ok, message):
    if not ok:
        raise AssertionError("complete canonical2483 backward422 admission: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name, raw):
    path = Path(path).resolve(strict=True)
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def bind_application(application, repository, output):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "original unoptimized isolated Python -I -S -B")
    repository = Path(repository).resolve(strict=True)
    application = Path(application).resolve(strict=True)
    output = Path(output).absolute()
    need(repository == ROOT and not output.exists(), "actual complete repository and fresh admission receipt")
    canonical_path = repository / CANONICAL
    canonical_raw = canonical_path.read_bytes()
    need(identity(canonical_raw) == CANONICAL_PIN, "whole immutable shared canonical binding")
    canonical = load(canonical_path, "backward422_complete_canonical_binding", canonical_raw)
    inputs = canonical.Inputs()
    inputs.read(canonical_path, CANONICAL_PIN)
    inputs.read(Path(__file__).resolve())
    source_path = HERE / "sources.py"
    source_reader = load(source_path, "backward422_complete_receiving_sources", inputs.read(source_path))
    source_proof = source_reader.check(inputs)
    current, inverse, binary, cold = canonical.admit_application(application, inputs)
    candidate = inputs.json(application / "candidate.json")
    need(binary == application / "cold-a/heptatorch"
         and current["source_sha256"] == cold["source_sha256"] == SOURCE["sha256"]
         and current["native_sha256"] == cold["native_sha256"] == NATIVE["sha256"]
         and candidate["source"] == SOURCE and candidate["native"] == NATIVE
         and candidate["functions"] == current["functions"] == 2483
         and candidate["complete_object_count"] == current["units"] == 44
         and candidate["native_tool_processes"] == 90
         and inverse["every_original_artifact_and_cold_predicate_reexecuted"] is True
         and inverse["every_complete_native_object_and_ELF_recompared"] is True
         and inverse["all_newer_IEEE_typed_compare_bitwise_and_F32_source_bodies_preserved"] is True
         and inverse["original_numerical_qualification_transferred"] is False
         and cold["compared_files"] == 138
         and cold["actual_artifacts_compared_byte_for_byte"] is True
         and cold["shared_artifact_inodes_rejected"] is True
         and cold["receipts_independently_bound"] is True,
         "complete actual ancestry, both cold images and every original artifact predicate")
    physical_path = repository / PHYSICAL
    original = inputs.read(physical_path, PHYSICAL_PIN)
    before = ('LINKER_SHA = "' + OLD_LINKER + '"').encode()
    after = ('LINKER_SHA = "' + IMAGE16 + '"').encode()
    need(original.count(before) == 1 and after not in original,
         "one complete original image16 tool-identity substitution")
    derived = original.replace(before, after, 1)
    need(derived.count(after) == 1 and derived.replace(after, before, 1) == original,
         "entire original physical build reader inverse")
    physical = load(physical_path, "backward422_original_complete_physical_reader", derived)
    admissions = {}
    for label in ("cold-a", "cold-b"):
        admissions[label] = physical.bind_build(inputs, application / label / "heptatorch",
                                               SOURCE["sha256"], NATIVE["sha256"])
        report = inputs.json(application / label / "build.json")
        need(admissions[label]["source"] == SOURCE and admissions[label]["native"] == NATIVE
             and admissions[label]["functions"] == 2483 and admissions[label]["units"] == 44
             and admissions[label]["compiler_linker_processes"] == 45
             and report["limits"]["image_bytes"] == 16777216
             and report["limits"]["link_bytes"] == 33554432
             and report["limits"]["stack_bytes"] == 8388608
             and report["linker_image16_derivation"]["complete_original_source_inverse"]
             and report["linker_image16_derivation"][
                 "all_original_compiler_object_module_stack_abi_and_process_predicates_preserved"],
             "whole original physical source/object/process/stream reader executes on each cold")
    need(admissions["cold-a"] == admissions["cold-b"]
         and sum(row["compiler_linker_processes"] for row in admissions.values()) == 90,
         "two equal complete original physical admissions and all ninety tool processes")
    need(source_reader.check(inputs) == source_proof, "every complete receiving source predicate remains equal")
    result = dict(schema="heptatorch.canonical2483.backward422.complete-two-cold-admission.v1",
        status="PASS_COMPLETE_CANONICAL2483_BACKWARD422_SOURCE_AND_COLD_ADMISSION_ONLY",
        source=SOURCE, native=NATIVE, source_sha256=SOURCE["sha256"], native_sha256=NATIVE["sha256"],
        functions=2483, units=44, current_cold_images=2, native_tool_processes=90,
        complete_receiving_source_proof=source_proof,
        complete_canonical_source_and_build_inverse=inverse, complete_two_cold_comparison=cold,
        complete_original_physical_admissions=admissions,
        complete_original_physical_reader_inverse=dict(original=identity(original), derived=identity(derived),
            before=before.decode(), after=after.decode(), count=1, whole_original_source_inverse=True,
            all_other_original_physical_predicates_unchanged=True),
        complete_inputs=inputs.recheck(), all_complete_inputs_unchanged=True,
        old_native_qualification_transferred=False, native_executed=False, actual_Torch_executed=False,
        general_autograd_qualified=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    return result, inputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--repository", type=Path, default=ROOT)
    args = parser.parse_args()
    result, _ = bind_application(args.application, args.repository, args.output)
    print(json.dumps({key: result[key] for key in
        ("status", "functions", "units", "current_cold_images", "native_tool_processes")}, sort_keys=True))


if __name__ == "__main__":
    main()
