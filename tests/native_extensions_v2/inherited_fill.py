#!/usr/bin/env python3
"""Run the whole unchanged original fill44/48 gate on the fixed current1923 image.

Only the original matrix's explicit build-admission dependency is replaced.
Its corpus, main loop, DecimalFillRun, original42 admission, numerical predicates,
alias/Version/lifetime checks and complete wire/Owner replay execute unchanged.
The four original autograd-view cases 36--39 remain HOLD.
"""
import argparse
import contextlib
import hashlib
import inspect
import json
from pathlib import Path
import stat
import sys
import traceback
import types

ROOT = Path(__file__).resolve().parents[2]
BASE_SHA = "46e8c8a0ae3169ee181ce7ee6c26c910e11e1f8f91af94076efa47c80b76c360"
PARENT_SHA = "d6da1dcf40c35c5999602da0bfdc67e467f000932d00b2de11cecf32d21737dc"
RAWBOOL_SHA = "e378bced28c61fcb1ff0c9eefd277864b0368abcc75cf03b70f3930a5eaff62a"
SOURCE_SHA = "3a508ab004dce02a864f64d5ec6c07dcd215d7a9c9a3c013310de8065bf998b4"
NATIVE_SHA = "310ffd19ac7d1c64f1737ff7f77a2d590cf0315be4b80fdd693008d34e10ec5e"
MATRIX = "tests/scalar_i64_decimal_v1/matrix.py"
MATRIX_SHA = "fccc0e1ce46e278e9c6cfa020dbc1edfb6f8861bf334fce6975b6ac6ba07ba0b"
ORIGINAL_INVENTORY_SHA = "6c6a62002199a8fc7c154d4ef7e02716b35a7c73f9b706adb15f5ce877df4432"
ORIGINAL_FILES = """
compatibility/pytorch-official-wheel-members.json
tests/current_runtime_process.py
tests/differentiable_view_native_review/owner_client.py
tests/differentiable_view_native_review/protocol.py
tests/rankn_clone_fill_v1/abi_inputs/original-fill-README.md
tests/rankn_clone_fill_v1/abi_inputs/original-fill-scope.json
tests/rankn_clone_fill_v1/adapter.py
tests/rankn_clone_fill_v1/custody.js
tests/rankn_clone_fill_v1/matrix.py
tests/rankn_clone_fill_v1/native.py
tests/rankn_clone_fill_v1/physical.py
tests/rankn_clone_fill_v1/reference.py
tests/rankn_clone_fill_v1/reference_inputs/bounded-codec.js
tests/rankn_clone_fill_v1/reference_inputs/complete-custody-root.json
tests/rankn_clone_fill_v1/reference_inputs/prior-semantic-closure.json
tests/rankn_clone_fill_v1/reference_inputs/reference151e2.json
tests/rankn_clone_fill_v1/reference_inputs/transport153cb.json
tests/rankn_combined_float_v1/suite.py
tests/rankn_index_views/cases.py
tests/rankn_index_views/support.py
tests/rankn_shape_views/native_replay.py
tests/rankn_tensor/cases.py
tests/rankn_tensor/observer.py
tests/rankn_views/cases.py
tests/rankn_views/observer.py
tests/rankn_views/owner_cas.py
tests/scalar_i64_decimal_v1/matrix.py
tools/current_runtime/rankn_clone_common_v1/check_build.py
tools/current_runtime/rankn_clone_common_v1/profile.json
tools/current_runtime/scalar_i64_decimal_v1/added/scalar_i64_decimal_byte.hepta
tools/current_runtime/scalar_i64_decimal_v1/added/scalar_i64_decimal_command.hepta
tools/current_runtime/scalar_i64_decimal_v1/added/scalar_i64_decimal_emit_response.hepta
tools/current_runtime/scalar_i64_decimal_v1/added/scalar_i64_decimal_parse.hepta
tools/current_runtime/scalar_i64_decimal_v1/added/scalar_i64_decimal_previous_command.hepta
tools/current_runtime/scalar_i64_decimal_v1/after/command.hepta
tools/current_runtime/scalar_i64_decimal_v1/before/command.hepta
tools/current_runtime/scalar_i64_decimal_v1/build.py
tools/current_runtime/scalar_i64_decimal_v1/compose.py
""".split()
CURRENT_PINS = {
    "tests/native_extensions_v2/cold_pair.py": "685518b92f9af1ba9f753ddd43b9bcbc7e652022e273f9b306fc1dae804fe3af",
    "tools/current_runtime/rankn_flip_v1/compose.py": "921a793d13b062584e7aee3a06268e2315a093cdc06eeaeeeb102c81d65f925f",
    "tools/current_runtime/scalar_float_fill_v1/compose.py": "fa2698e1a97867ff50d71b2df5dc72b60a3110e0c8b5c59901b2624bbb023b45",
    "tools/current_runtime/rankn_flip_rawbool_v2/compose.py": "464cd603bc1f30fdd270d9d1f92d6d5bc593fc37bdd493848c56e7880118cc95",
    "tools/current_runtime/rankn_as_strided_vjp_v1/compose.py": "dc2a59c33fccec5e91d9f527eed70337f8333eaf678b289b26b5c3e76f8880b0",
}


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    path = Path(path).absolute()
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode),
         "ordinary canonical complete input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    signature = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(signature(before) == signature(after) and len(raw) == before.st_size,
         "stable complete input: " + str(path))
    return raw


def identity(path):
    raw = read(path)
    return dict(bytes=len(raw), sha256=sha(raw))


def document(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            need(key not in result, "unique JSON keys")
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=unique)


def save(path, value):
    with path.open("x") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def load(path, name, expected):
    raw = read(path)
    need(sha(raw) == expected, "whole pinned Python producer: " + str(path))
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def original_inventory(root):
    need(len(ORIGINAL_FILES) == len(set(ORIGINAL_FILES)) == 38, "complete fixed producer path population")
    inventory = {name: identity(root / name) for name in ORIGINAL_FILES}
    canonical = json.dumps(inventory, sort_keys=True, separators=(",", ":")).encode()
    need(sha(canonical) == ORIGINAL_INVENTORY_SHA and inventory[MATRIX]["sha256"] == MATRIX_SHA,
         "all 38 complete original producer, predicate, reference and replay sources")
    return inventory


def current_inventory():
    paths = {Path(__file__).resolve(), *(ROOT / name for name in CURRENT_PINS)}
    for name in ("native_extensions_v1", "rankn_flip_v1", "scalar_float_fill_v1",
                 "native_extensions_v2", "rankn_flip_rawbool_v2", "rankn_as_strided_vjp_v1"):
        paths.update(p for p in (ROOT / "tools/current_runtime" / name).rglob("*")
                     if p.is_file() and p.suffix in (".py", ".hepta"))
    result = {str(path.relative_to(ROOT)): identity(path) for path in sorted(paths)}
    for name, digest in CURRENT_PINS.items():
        need(result[name]["sha256"] == digest, "complete current build-admission dependency")
    return result


def bind_current(report_path, binary):
    report_path, binary = Path(report_path).resolve(strict=True), Path(binary).resolve(strict=True)
    directory = report_path.parent
    need(report_path.name == "build.json" and binary == directory / "heptatorch",
         "one selected current build directory and executable")
    checker = load(ROOT / "tests/native_extensions_v2/cold_pair.py", "fill1923_full_artifact_reader",
                   CURRENT_PINS["tests/native_extensions_v2/cold_pair.py"])
    bound = checker.bind(directory, 1923, "hiavjp207")
    need(bound["source_sha256"] == SOURCE_SHA and bound["native_sha256"] == NATIVE_SHA
         and bound["functions"] == 1923 and bound["units"] == 35,
         "exact separately pinned current1923 source and complete native ELF")
    native_report = document(read(report_path))
    for spelling, entry in native_report["inputs"].items():
        need(identity(Path(spelling)) == entry, "every whole current native build input: " + spelling)

    combined = directory.parent
    vjp_admission = document(read(combined / "composed/source-admission.json"))
    rawbool_path = Path(vjp_admission["inputs"]["parent"]["path"]).resolve(strict=True)
    need(identity(rawbool_path)["sha256"] == RAWBOOL_SHA,
         "complete fixed1914 raw-Bool source")
    rawbool_admission = document(read(rawbool_path.parent / "source-admission.json"))
    parents = [Path(path) for path, entry in rawbool_admission["inputs"].items()
               if entry["sha256"] == PARENT_SHA]
    need(len(parents) == 1, "one complete frozen1907 source")
    parent = parents[0].resolve(strict=True)
    need(identity(parent)["sha256"] == PARENT_SHA, "entire fixed1907 source")
    # Both declared source forms are supported: the composer's aggregate, or
    # its exact copy inside a complete native build. No earlier native result
    # supplies acceptance for this image.
    if parent.name == "aggregate.hepta":
        parent_composed = parent.parent
    else:
        need(parent.name == "runtime.hepta" and parent.parent.name == "native",
             "declared frozen1907 aggregate or native-source copy")
        parent_composed = parent.parent.parent / "composed"
    need(read(parent_composed / "aggregate.hepta") == read(parent),
         "entire selected1907 source equals its composition artifact")
    scalar_admission = document(read(parent_composed / "source-admission.json"))
    flip_path = Path(scalar_admission["inputs"]["parent"]["path"]).resolve(strict=True)
    flip_admission = document(read(flip_path.parent / "source-admission.json"))
    bases = [Path(path) for path, entry in flip_admission["inputs"].items() if entry["sha256"] == BASE_SHA]
    need(len(bases) == 1, "one complete frozen scalar1893 source, without inherited native acceptance")
    baseline = bases[0].resolve(strict=True)
    need(identity(baseline)["sha256"] == BASE_SHA, "entire unchanged1893 baseline")
    flip = load(ROOT / "tools/current_runtime/rankn_flip_v1/compose.py", "fill1923_exact_flip_composer",
                CURRENT_PINS["tools/current_runtime/rankn_flip_v1/compose.py"])
    scalar = load(ROOT / "tools/current_runtime/scalar_float_fill_v1/compose.py", "fill1923_exact_scalar_composer",
                  CURRENT_PINS["tools/current_runtime/scalar_float_fill_v1/compose.py"])
    rawbool = load(ROOT / "tools/current_runtime/rankn_flip_rawbool_v2/compose.py", "fill1923_exact_rawbool_composer",
                   CURRENT_PINS["tools/current_runtime/rankn_flip_rawbool_v2/compose.py"])
    vjp = load(ROOT / "tools/current_runtime/rankn_as_strided_vjp_v1/compose.py", "fill1923_exact_vjp_composer",
               CURRENT_PINS["tools/current_runtime/rankn_as_strided_vjp_v1/compose.py"])
    flip_source, flip_proof = flip.compose(baseline)
    need(flip_source == read(flip_path) and flip_proof == flip_admission,
         "entire1893-to1901 addition and complete source inverse")
    parent_source, scalar_proof = scalar.compose(flip_path, baseline)
    need(parent_source == read(parent) and scalar_proof == scalar_admission,
         "entire1901-to1907 addition and complete source inverse")
    rawbool_source, rawbool_proof = rawbool.compose(parent)
    need(rawbool_source == read(rawbool_path) and sha(rawbool_source) == RAWBOOL_SHA
         and rawbool_proof == rawbool_admission,
         "entire1907-to1914 addition and complete source inverse")
    source, vjp_proof = vjp.compose(rawbool_path, parent)
    need(source == read(combined / "composed/aggregate.hepta") == read(directory / "runtime.hepta")
         and sha(source) == SOURCE_SHA and vjp_proof == vjp_admission,
         "entire1914-to1923 addition and complete source inverse")
    old, frozen, current = scalar.functions(read(baseline)), scalar.functions(parent_source), scalar.functions(source)
    need(len(old) == 1893 and len(frozen) == 1907 and len(current) == 1923
         and all(current[name] == body for name, body in old.items() if name != "command")
         and all(current[name] == body for name, body in frozen.items() if name != "command"),
         "all1892 original and all1906 frozen non-dispatch functions remain byte-identical")
    original_fallback = current["rankn_flip_previous_command"].replace(
        b"fn rankn_flip_previous_command(", b"fn command(", 1)
    frozen_fallback = current["rankn_flip_rawbool_previous_command"].replace(
        b"fn rankn_flip_rawbool_previous_command(", b"fn command(", 1)
    rawbool_fallback = current["rankn_as_strided_vjp_previous_command"].replace(
        b"fn rankn_as_strided_vjp_previous_command(", b"fn command(", 1)
    need(original_fallback == old["command"] and frozen_fallback == frozen["command"]
         and rawbool_fallback == rawbool.functions(rawbool_source)["command"]
         and all(proof["complete_parent_inverse"] is True
                 for proof in (flip_proof, scalar_proof, rawbool_proof, vjp_proof)),
         "all complete parent dispatchers retained and all four full byte inverses reexecuted")
    return dict(native_sha256=NATIVE_SHA, source_sha256=SOURCE_SHA, native_bytes=bound["artifacts"]["heptatorch"]["bytes"],
        functions=1923, units=35, report=bound["build_report"], complete_native_artifacts=bound["artifacts"],
        complete_build_inputs=native_report["inputs"], all_external_build_inputs_rechecked=True,
        baseline_source=dict(path=str(baseline), **identity(baseline)),
        frozen1907_source=dict(path=str(parent), **identity(parent)),
        original1893_functions=1893, unchanged_non_dispatch_functions=1892, added_functions=30,
        frozen1907_functions=1907, unchanged_frozen_non_dispatch_functions=1906,
        rawbool1914_source_sha256=RAWBOOL_SHA,
        full_flip_source_inverse=flip_proof, full_scalar_source_inverse=scalar_proof,
        full_rawbool_source_inverse=rawbool_proof, full_vjp_source_inverse=vjp_proof,
        parent_native_acceptance_inherited=False)


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated full original gate and replay with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--original-root", type=Path, default=ROOT,
                        help="checkout containing all byte-pinned original producer files")
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    original_root = args.original_root.resolve(strict=True)
    binary, build_report = args.binary.resolve(strict=True), args.build_report.resolve(strict=True)
    reference = args.reference.resolve(strict=True)
    try:
        original_sources = original_inventory(original_root)
        selected_sources = current_inventory()
        for name, entry in selected_sources.items():
            destination = output / "current-producer" / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            raw = read(ROOT / name)
            need(identity(ROOT / name) == entry, "stable current admission source snapshot")
            destination.open("xb").write(raw)
        original = load(original_root / MATRIX, "whole_original_scalar1893_matrix", MATRIX_SHA)
        reference_report, rows = original.a.reference.verify(reference)
        need(len(rows) == 48, "entire original48 reference before the new native execution")
        current_build = bind_current(build_report, binary)
        before_functions = {name: value for name, value in original.__dict__.items()
                            if isinstance(value, types.FunctionType)}
        original_bind_source = inspect.getsource(original.bind)
        admission_calls = []

        def selected_build_admission(path, executable):
            need(Path(path).resolve(strict=True) == build_report
                 and Path(executable).resolve(strict=True) == binary,
                 "original gate requests the declared selected image")
            result = bind_current(path, executable)
            need(result == current_build, "entire current build unchanged at original admission boundary")
            admission_calls.append(dict(report=str(build_report), binary=str(binary)))
            return result

        # One declared dependency substitution. No original function body, case,
        # arithmetic predicate, physical reader or replay implementation changes.
        original.bind = selected_build_admission
        save(output / "admission.json", dict(original_matrix=dict(path=str(original_root / MATRIX), sha256=MATRIX_SHA),
            original_source_inventory_sha256=ORIGINAL_INVENTORY_SHA, original_source_files=original_sources,
            replaced_dependency="matrix.bind", original_bind_source=original_bind_source,
            original_bind_sha256=sha(original_bind_source.encode()), original_python_source_edits=0,
            numerical_owner_case_predicates_rewritten=False, original42_admission_reused_unchanged=True,
            original_main_and_complete_replay_unchanged=True, current_build=current_build,
            current_sources=selected_sources, complete_original_population=48,
            native_cases=44, held_original_cases=[36, 37, 38, 39], prior_native_acceptance_transferred=False))
        previous_argv = sys.argv
        sys.argv = [str(original_root / MATRIX), "--binary", str(binary), "--build-report", str(build_report),
                    "--reference", str(reference), "--output", str(output / "original")]
        try:
            with (output / "original.stdout").open("w") as stdout, (output / "original.stderr").open("w") as stderr:
                with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                    original.main()
        finally:
            sys.argv = previous_argv
        need(len(admission_calls) == 2 and all(original.__dict__[name] is value
             for name, value in before_functions.items() if name != "bind"),
             "exactly two original build admissions; every other original function unchanged")
        need(read(output / "original.stderr") == b"", "complete original gate emitted no stderr")
        result = document(read(output / "original/report.json"))
        native = document(read(output / "original/native-report.json"))
        inputs = document(read(output / "original/inputs.json"))
        need(result["status"] == "PASS_DECIMAL_PARSER_FILL44_AND_COMPLETE_PHYSICAL_REPLAY"
             and result["original_cases"] == 48 and result["implemented_cases"] == 44
             and result["held_cases"] == [36, 37, 38, 39]
             and result["fill_calls"] == 108 and result["full17_snapshots"] == 1480,
             "entire unmodified original fill44 execution and complete physical replay")
        need(inputs["sources"] == original_sources and result["build"] == native["build"] == current_build,
             "whole original retained producer and actual current image identity")
        need(len(native["cases"]) == 44 and [case["index"] for case in native["cases"]]
             == [index for index in range(48) if index not in (36, 37, 38, 39)]
             and all(case["all_original_alias_version_control_lifetime_predicates_checked"]
                     and case["whole_owner_fill_mutation_and_refusal_checked"]
                     and case["all_owners_reclaimed"] for case in native["cases"]),
             "every complete original supported case and all alias/Version/lifetime/Owner predicates")
        need(original_inventory(original_root) == original_sources
             and current_inventory() == selected_sources and bind_current(build_report, binary) == current_build,
             "all original/current code and entire selected build unchanged after execution and replay")
        need(original.a.reference.verify(reference)[0] == reference_report,
             "complete fixed48 semantic and historical installation-custody evidence unchanged")
        need("torch" not in sys.modules, "native gate and physical replay do not import Torch")
        report = dict(schema="heptatorch.native-extensions.inherited-fill44.v2",
            status="PASS_CURRENT1923_ORIGINAL_FILL44_AND_COMPLETE_PHYSICAL_REPLAY",
            native_sha256=NATIVE_SHA, source_sha256=SOURCE_SHA, functions=1923,
            original_matrix_sha256=MATRIX_SHA, original_source_inventory_sha256=ORIGINAL_INVENTORY_SHA,
            original_cases=48, implemented_cases=44, held_cases=[36, 37, 38, 39],
            fill_calls=108, full17_snapshots=1480, parsed=result["parsed"],
            decimal_scalar_fill_calls=result["decimal_scalar_fill_calls"],
            frames=result["frames"], owner_observations=result["owner_observations"], sessions=result["sessions"],
            owner_manifests=result["owner_manifests"], owner_blocks=result["owner_blocks"],
            original_report=identity(output / "original/report.json"),
            original_native_report=identity(output / "original/native-report.json"),
            original_reference_report=identity(reference / "report.json"),
            admission=identity(output / "admission.json"), original_build_admission_calls=admission_calls,
            original_python_source_edits=0, numerical_owner_case_predicates_rewritten=False,
            complete_original_alias_version_control_lifetime_predicates_preserved=True,
            complete_current_image_wire_and_owner_records_replayed=True,
            all_original_reference_custody_predicates_rechecked=True,
            original_reference_collected_again=False, current_private_prefix_scanned=False,
            prior_native_acceptance_transferred=False, native_executed=True, torch_executed=False,
            complete_original48_native_qualification=False, full_autograd=False,
            full_pytorch_rewrite_complete=False)
        save(output / "report.json", report)
        print(json.dumps(report, sort_keys=True))
    except BaseException:
        save(output / "failure.json", dict(status="FAIL_CURRENT1923_ORIGINAL_FILL44",
            traceback=traceback.format_exc(), complete=False, full_pytorch_rewrite_complete=False))
        raise


if __name__ == "__main__":
    main()
