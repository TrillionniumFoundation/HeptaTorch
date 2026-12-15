#!/usr/bin/env python3
"""Bind the exact composed source, every native artifact, and two fresh cold builds."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PROFILES = {"dualactual2182": {"functions": 2182, "prefix": "hiadualactual228"}}
ORIGINAL = "tests/native_extensions_v3/cold_pair.py"
ORIGINAL_SHA = "4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58"
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
OLD_LINKER = "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"
LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
FIXED = {
    "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py":
        "ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de",
    "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py":
        "6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead",
    "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta":
        "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865",
    "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta":
        "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e",
    "tools/current_runtime/linker_image16_v1/portable.py":
        "2e7ab60d526a2f201af23ab7f7ea1486c2f971b23cb75f7aeb2692219988171d",
}
WRAPPER_PROOFS = {}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary complete single-link file")
    raw = path.read_bytes()
    state = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_nlink)
    need(state(before) == state(path.lstat()) and len(raw) == before.st_size, "stable complete file")
    return raw


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


class Inputs:
    def __init__(self):
        self.records = {}

    def read(self, path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key] == expected[key] for key in expected if key in fact),
             "whole expected input")
        need(str(path) not in self.records or self.records[str(path)] == fact, "input identity changed")
        self.records[str(path)] = fact
        return raw

    def json(self, path, expected=None):
        return json.loads(self.read(path, expected))

    def recheck(self):
        old = dict(self.records)
        for path, fact in old.items():
            self.read(path, fact)
        need(self.records == old, "whole input population unchanged")
        return old


def reader(units, inputs):
    need(3 <= units <= 64, "source-derived native unit count within original linker bound")
    path = ROOT / ORIGINAL
    original = inputs.read(path, dict(sha256=ORIGINAL_SHA))
    edits = (
        (b'report["units_planned"] == 36', ('report["units_planned"] == ' + str(units)).encode(), 1),
        (b'"complete fresh declared-profile, 36-unit native build receipt"',
         ('"complete fresh declared-profile, ' + str(units) + '-unit native build receipt"').encode(), 1),
        (b'range(34)', ('range(' + str(units - 2) + ')').encode(), 1),
        (b'len(report["processes"]) == 37', ('len(report["processes"]) == ' + str(units + 1)).encode(), 1),
        (b'struct.pack("<3Q", 36, 4, 0)', ('struct.pack("<3Q", ' + str(units) + ', 4, 0)').encode(), 1),
        (b'units=36', ('units=' + str(units)).encode(), 2),
        (('LINKER_SHA = "' + OLD_LINKER + '"').encode(),
         ('LINKER_SHA = "' + LINKER + '"').encode(), 1),
    )
    derived = original
    for before, after, count in edits:
        need(derived.count(before) == count, "one exact declared artifact-scope adaptation")
        derived = derived.replace(before, after)
    inverse = derived
    for before, after, count in reversed(edits):
        need(inverse.count(after) == count, "one exact declared artifact-scope inverse")
        inverse = inverse.replace(after, before)
    need(inverse == original, "complete original artifact-reader byte inverse")
    value = types.ModuleType("dual_actual_complete_artifact_reader")
    value.__file__ = str(path) + ":source-derived-unit-count-image16"
    exec(compile(derived, value.__file__, "exec", dont_inherit=True, optimize=0), value.__dict__)
    proof = dict(
        original=identity(original), derived=identity(derived),
        complete_original_reader_inverse=True, original_file_unchanged=True,
        units=units, native_processes=units + 1, artifacts=3 * units + 6,
        source_derived_unit_count=True, selected_linker_sha256=LINKER,
        edits=[dict(before=a.decode(), after=b.decode(), count=n) for a, b, n in edits],
        all_original_artifact_stream_object_inode_and_byte_predicates_preserved=True)
    return value, proof


def admit_application(application, inputs):
    application = Path(application).resolve(strict=True)
    candidate = inputs.json(application / "candidate.json")
    need(candidate["status"] == "PASS_DUAL_ROLL_ACTUAL_NATIVE_BUILD_ONLY"
         and candidate["functions"] == 2182 and candidate["prefix"] == "hiadualactual228"
         and candidate["native_application_built"] and not candidate["native_application_executed"]
         and candidate["all_inputs_unchanged"] and candidate["old_native_qualification_transferred"] is False,
         "complete independently built2182 candidate")
    for path, fact in candidate["inputs"].items():
        inputs.read(path, fact)
    for fact in candidate["sources"].values():
        inputs.read(fact["path"], {key: fact[key] for key in ("bytes", "sha256")})
    for fact in candidate["child_reports"].values():
        inputs.read(fact["path"], {key: fact[key] for key in ("bytes", "sha256")})
    need({"native1", "native2", "partition1", "partition2", "composed"} <= set(candidate["processes"]),
         "both full partition/compile/link executions and actual composition")
    for label, receipt in candidate["processes"].items():
        directory = application / "processes" / label
        need(inputs.json(directory / "runner.json") == receipt
             and receipt["started"] and receipt["exit_code"] == 0
             and receipt["stdout_EOF"] and receipt["stderr_EOF"]
             and not receipt.get("timed_out") and not receipt["forced_cleanup"]
             and not receipt["cleanup_errors"] and receipt["stderr_bytes"] == 0,
             "actual complete successful source/build process")
        for channel in ("stdout", "stderr"):
            inputs.read(directory / ("runner." + channel),
                        dict(bytes=receipt[channel + "_bytes"], sha256=receipt[channel + "_sha256"]))

    composer_path = ROOT / "tools/current_runtime/dual_roll_actual_v1/compose.py"
    need(str(composer_path) in candidate["inputs"], "executed source composer bound by build")
    inputs.read(composer_path, candidate["inputs"][str(composer_path)])
    composer = load(composer_path, "dual_actual_exact_composer_replay")
    admission = inputs.json(application / "composed/source-admission.json", candidate["source_admission"])
    arguments = admission["arguments"]
    reconstructed, inverse = composer.compose(*(Path(arguments[name]) for name in ("parent", "dual", "common", "roll")))
    need(inverse == admission and reconstructed == inputs.read(application / "composed/aggregate.hepta")
         and identity(reconstructed)["sha256"] == candidate["source_sha256"],
         "complete parent, corrected-parent and donor source inverses reproduced")
    for path, fact in admission["inputs"].items():
        inputs.read(path, fact)
    for relative, pin in FIXED.items():
        inputs.read(ROOT / relative, dict(sha256=pin))
    partition_path = ROOT / "tools/current_runtime/integrated_is_set_to1317_v1"
    partition = load(partition_path / "partition_portable.py", "dual_actual_original_partitioner")
    rng = inputs.read(partition_path / "rng03.hepta")
    owners = inputs.read(partition_path / "owners.hepta")
    expected_units = partition.partition(reconstructed, rng, owners, candidate["prefix"])
    units = len(expected_units)
    need(candidate["units"] == units, "native unit count independently derived from complete source")
    gate, artifact_inverse = reader(units, inputs)

    first, second = application / "native", application / "cold2/native"
    need([row["directory"] for row in candidate["cold_builds"]] == [str(first), str(second)],
         "both complete candidate build locations")
    cold = gate.check(first, second, 2182, candidate["prefix"])
    need(cold["source_sha256"] == candidate["source_sha256"]
         and cold["native_sha256"] == candidate["native_sha256"]
         and cold["compared_files"] == 3 * units + 6,
         "complete two-cold-build byte identity")
    portable = load(ROOT / "tools/current_runtime/linker_image16_v1/portable.py",
                    "dual_actual_image16_builder_inverse")
    _, portable_proof, _ = portable.derive()
    for build in (first, second):
        actual = gate.bind(build, 2182, candidate["prefix"])
        build_report = inputs.json(build / "build.json", actual["build_report"])
        need(build_report["limits"]["image_bytes"] == 16 << 20
             and build_report["compiler_sha256"] == COMPILER and build_report["linker_sha256"] == LINKER
             and build_report["linker_image16_derivation"] == portable_proof,
             "exact toolchain and original portable build derivation")
        need(len(read(build / "heptatorch")) == candidate["native_bytes"] <= 16 << 20,
             "whole executable and explicit image limit")
        for name, body in expected_units:
            need(inputs.read(build / (name + ".hepta")) == body,
                 "every entire native source unit independently repartitioned")
        for path, fact in build_report["inputs"].items():
            inputs.read(path, fact)
        inputs.read(build / "manifest.json", actual["manifest"])
        for name, fact in actual["artifacts"].items():
            inputs.read(build / name, fact)
    inputs.read(HERE / "binding.py")
    for name, proof in WRAPPER_PROOFS.items():
        inputs.read(ROOT / name, proof["original"])
        inputs.read(HERE / "ad_regressions.py")
    first_proof = gate.bind(first, 2182, candidate["prefix"])
    artifact_inverse.update(
        complete_corrected_source_inverses_reexecuted=True,
        complete_two_cold_builds_compared=True,
        complete_current_source_sha256=candidate["source_sha256"],
        complete_current_native_sha256=candidate["native_sha256"],
        source_admission=identity(read(application / "composed/source-admission.json")),
        complete_external_build_inputs_rechecked=True,
        numerical_regression_wrappers=dict(WRAPPER_PROOFS),
        parent_native_qualification_transferred=False)
    return first_proof, artifact_inverse, first / "heptatorch", cold


def bind_build(repository, build, profile, inputs):
    need(Path(repository).resolve(strict=True) == ROOT and profile in PROFILES,
         "explicit corrected dual2182 regression profile")
    build = Path(build).resolve(strict=True)
    need(build.name == "native", "primary complete native directory")
    proof, inverse, binary, _ = admit_application(build.parent, inputs)
    need(binary.parent == build, "regressions use the primary fully bound cold build")
    return proof, inverse, binary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--application", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated whole-artifact verification")
    inputs = Inputs()
    proof, inverse, binary, cold = admit_application(args.application, inputs)
    result = dict(
        schema="heptatorch.dual-roll-actual.cold-pair.v1",
        status="PASS_COMPLETE_DUAL_ROLL_ACTUAL_COLD_PAIR",
        profile="dualactual2182", functions=2182, native=str(binary),
        source_sha256=proof["source_sha256"], native_sha256=proof["native_sha256"],
        complete_current_build=proof, source_and_reader_inverse=inverse, cold_pair=cold,
        complete_inputs=inputs.recheck(), native_executed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key: result[key] for key in
                     ("status", "functions", "source_sha256", "native_sha256")}, sort_keys=True))


if __name__ == "__main__":
    main()
