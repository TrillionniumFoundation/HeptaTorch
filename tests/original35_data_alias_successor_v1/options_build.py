#!/usr/bin/env python3
"""Complete cold-artifact admission interface for the exact options2317 image."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE_SHA = "1d5ea872f0d76a484ebfbffaec91534f512e6d07fa2b64469ce9439237e83820"
NATIVE_SHA = "b0368b0a2f0753edacfb72efe5e6a6776f8bfcce9c8a68f2bc72b2c71d0e4dd8"
IMAGE16 = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
COORDINATOR = "d566c58f2546f2e2a0674331d5ad5abcce2bf825789b16bb03330f6a74aba37c"
FIXED = {
    "tools/current_runtime/typed_sgd229_v1/compose.py": "da8ac3ba6c4da770e5de533de2cc314298829de14e307aa57a54b478fcd507cf",
    "tools/current_runtime/typed_sgd_ieee_v1/compose.py": "51e07b4930def819fb529e52f340fa649ed87938999d679f3ad24ca39555a00f",
    "tools/current_runtime/typed_view_readonly_v1/compose.py": "d2c998332db117d6db86b84b9bdd317068fb0aed838161ddb000b3361bb5a3a3",
    "tools/current_runtime/typed_empty_backward_v1/compose.py": "37fd02e4d7389f1a60f153a4df9832addf996fb3d3b108ec7a68cbc3cc466d26",
    "tools/current_runtime/typed_owned_sgd_v1/compose.py": "2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4",
    "tools/current_runtime/typed_owned_sgd_combined_v1/compose.py": "d27b5d2e00a4ec257ee9841e21433a396055ef43bae1407e99c13c160495491f",
    "tools/current_runtime/typed_owned_sgd_weight_decay_v1/compose.py": "93d54e3e263352585dc511379e7bad519781bc727f819d4b434c26342a0f32e6",
    "tools/current_runtime/typed_sgd_alpha_checked_v1/compose.py": "7c4ff9b9f3e3e08e6eaeb978da935afc1e6b0eca3ee073244ba98c9c73e7056c",
    "tools/current_runtime/typed_owned_sgd_captured_v1/compose.py": "51ffe10644aaff331cf9d7eaefc9345650495d979e06fc1085c209e1b58e9105",
    "tools/current_runtime/typed_owned_sgd_options_v1/compose.py": "ccf990a6f44a8e8d3c888a0624c3f942376e3888459e12674cff08c0056e486d",
    "tests/unified_autograd_recorded_v1/run.py": "e9f701389222e79d4eca3a2b142ec18339a02e94933496f2aff806867308dc18",
    "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py": "6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead",
    "tools/current_runtime/typed_owned_options_training_v1/derive.py": "5c58e44659cf5c6d004e18d7fae3342c2afdf739aa5c4216562a65a87981c6e0",
    "tools/current_runtime/typed_owned_options_training_v1/build.py": "f26bffe296e50127cb3e707b97b4910360227cbed8598b7a4e0bf327ba256412",
    "tools/current_runtime/linker_image16_v1/native-lock.json": "90d5519167fe7b80102fd1cb36024d53a926f415b8b0154754f0a9014d98ec38"
}


def need(ok, message):
    if not ok:
        raise ValueError("exact options2317 cold admission: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary complete file: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, field) == getattr(after, field) for field in fields)
         and len(raw) == after.st_size, "stable complete file")
    return dict(bytes=len(raw), sha256=sha(raw))


class Inputs:
    def __init__(self):
        self.records = {}

    def read(self, path, expected=None):
        path = Path(path).absolute()
        pin = identity(path)
        raw = path.read_bytes()
        need(dict(bytes=len(raw), sha256=sha(raw)) == pin == identity(path), "complete stable read")
        if isinstance(expected, str):
            expected = dict(sha256=expected)
        if expected is not None:
            need(all(pin[key] == value for key, value in expected.items() if key in pin),
                 "complete pinned input: " + str(path))
        need(self.records.setdefault(str(path), pin) == pin, "unchanged repeated input: " + str(path))
        return raw

    bind = read

    def json(self, path, expected=None):
        return json.loads(self.read(path, expected))

    def recheck(self):
        for path, pin in self.records.items():
            need(identity(path) == pin, "retained input changed: " + path)


def load(path, name, inputs, expected=None, body=None):
    path = Path(path)
    raw = inputs.read(path, expected) if body is None else body
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def current_inventory():
    paths = {Path(__file__).resolve(), *(ROOT / relative for relative in FIXED)}
    packages = {Path(relative).parent for relative in FIXED if relative.startswith("tools/current_runtime/")}
    packages.update(Path("tools/current_runtime") / package for package in (
        "typed_owned_momentum_view_v1",
        "typed_owned_sgd_maximize_v1", "typed_owned_training_v1",
        "typed_owned_captured_training_v1", "typed_training_v1", "linker_image16_v1"))
    for package in packages:
        directory = ROOT / package
        if directory.is_dir():
            paths.update(path for path in directory.iterdir()
                         if path.is_file() and path.suffix in (".py", ".hepta", ".json"))
    result = {str(path.relative_to(ROOT)): identity(path) for path in sorted(paths)}
    for relative, expected in FIXED.items():
        need(result[relative]["sha256"] == expected, "fixed complete admission producer: " + relative)
    return result


def bind_current(report_path, binary):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized Python -I -S -B")
    report_path, binary = Path(report_path).resolve(strict=True), Path(binary).resolve(strict=True)
    native = report_path.parent
    application = native.parent
    need(report_path.name == "build.json" and binary == native / "heptatorch"
         and native.name == "native", "one actual complete options application build")
    inputs = Inputs()
    inventory = current_inventory()
    for relative, pin in inventory.items():
        inputs.read(ROOT / relative, pin)
    report = inputs.json(report_path)
    outer = inputs.json(application / "report.json")
    need(outer["schema"] == "heptatorch.typed-owned-options-training-build.v1"
         and outer["status"] == "PASS_TYPED_OWNED_OPTIONS_TRAINING_NATIVE_BUILD_ONLY"
         and outer["native_application_built"] and outer["parent_mode"] == "reconstructed"
         and outer["functions"] == 2317 and outer["units"] == 42
         and outer["final_compile_link_processes"] == 43
         and outer["all_declared_source_inverses_passed"]
         and outer["all_reported_inputs_rechecked_after_final_build"]
         and outer["native_path"] == str(binary)
         and outer["native"] == identity(binary),
         "complete real coordinator reconstruction and native cold build")
    for record in (outer, report):
        for path, pin in record["inputs"].items():
            inputs.read(path, pin)
    for pin in outer["child_reports"].values():
        inputs.read(pin["path"], pin)
    for pin in outer["sources"].values():
        raw = inputs.read(pin["path"], pin)
        need(len(re.findall(rb"^fn ", raw, re.M)) == pin["functions"],
             "whole declared source-stage population")

    path = ROOT / "tools/current_runtime/typed_owned_options_training_v1/derive.py"
    coordinator = load(path, "alias_options2317_coordinator", inputs, FIXED[str(path.relative_to(ROOT))])
    body, derivation = coordinator.derive()
    need(sha(body) == COORDINATOR and derivation == outer["coordinator_derivation"]
         and derivation["complete_original_inverse"], "every complete coordinator derivation and inverse")
    namespace = dict(__file__=str(path.with_name("build.py")),
                     __name__="alias_options2317_coordinator_body", COORDINATOR_DERIVATION=derivation)
    exec(compile(body, str(path.with_name("build.py")), "exec", dont_inherit=True, optimize=0), namespace)
    stages, baseline = namespace["STAGES"], namespace["BASE"]
    parent = Path(outer["sources"]["guarded2191"]["path"])
    need((outer["sources"]["guarded2191"]["functions"], identity(parent)["sha256"]) == baseline,
         "whole fixed actual guarded2191 ancestor")
    ancestry = []
    for label, package, count, digest in stages:
        relative = "tools/current_runtime/" + package + "/compose.py"
        composer = load(ROOT / relative, "alias_options2317_" + label, inputs, FIXED[relative])
        source, proof = composer.compose(parent)
        selected = Path(outer["sources"][label]["path"])
        recorded = inputs.json(outer["child_reports"][label]["path"])
        need(source == inputs.read(selected) and sha(source) == digest
             and proof == recorded and proof["complete_parent_inverse"]
             and proof["functions"] == count, "entire current source, original proof and inverse: " + label)
        for spelling, pin in proof.get("input_files", {}).items():
            inputs.read(spelling, pin)
        ancestry.append(dict(stage=label, source=identity(selected),
                             source_report=identity(outer["child_reports"][label]["path"]),
                             complete_source_and_proof_reproduced=True))
        parent = selected
    need(inputs.read(parent) == inputs.read(native / "runtime.hepta")
         and sha(inputs.read(parent)) == SOURCE_SHA, "same entire source compiled into final application")

    # Reuse every original physical build predicate. The one explicit change
    # admits the separately pinned image16 linker, and its full inverse is checked.
    reader_path = ROOT / "tests/unified_autograd_recorded_v1/run.py"
    original = inputs.read(reader_path, FIXED[str(reader_path.relative_to(ROOT))])
    before = b'LINKER_SHA = "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"'
    after = ('LINKER_SHA = "' + IMAGE16 + '"').encode()
    need(original.count(before) == 1 and after not in original, "one exact original tool-identity substitution")
    derived = original.replace(before, after, 1)
    need(derived.count(after) == 1 and derived.replace(after, before, 1) == original,
         "complete original physical-reader source inverse")
    reader = load(reader_path, "alias_options2317_physical_reader", inputs, body=derived)
    physical = reader.bind_build(inputs, binary, SOURCE_SHA, NATIVE_SHA)
    need(physical["functions"] == 2317 and physical["units"] == 42
         and physical["compiler_linker_processes"] == 43
         and report["linker_sha256"] == IMAGE16
         and report["limits"]["image_bytes"] == 16777216
         and report["linker_image16_derivation"]["complete_original_source_inverse"],
         "all42 fresh object/source streams and43 complete compiler/linker processes")

    portable_relative = "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py"
    portable = load(ROOT / portable_relative, "alias_options_original_partition_reader",
                    inputs, FIXED[portable_relative])
    manifest = inputs.json(application / "source/manifest.json")
    need(inputs.read(application / "source/manifest.json") == inputs.read(native / "manifest.json"),
         "actual original partition manifest equals native copied manifest")
    source, units, summary = portable.check_sources(manifest, application / "source", inputs.read)
    need(source == inputs.read(native / "runtime.hepta") and len(units) == 42
         and summary["complete_core_bodies_matched"] == summary["functions"] == 2317,
         "every original core body and import/export relation occurs in complete compiled partitions")
    for entry, unit_raw, _ in units:
        need(unit_raw == inputs.read(native / (entry["name"] + ".hepta")),
             "complete checked partition bytes equal actual compiler input")

    for row in outer["processes"]:
        directory = application / "processes" / row["stage"]
        receipt = inputs.json(directory / "process.json")
        need(receipt == row and row["exit_code"] == 0 and not row["timed_out"]
             and row["stderr"]["bytes"] == 0, "complete successful actual coordinator child")
        inputs.read(directory / "stdout.bin", row["stdout"])
        inputs.read(directory / "stderr.bin", row["stderr"])
    need(current_inventory() == inventory, "all current admission producers unchanged")
    inputs.recheck()
    return dict(source_sha256=SOURCE_SHA, native_sha256=NATIVE_SHA, functions=2317, units=42,
        compiler_linker_processes=43, complete_native_artifact_predicates=physical,
        complete_source_stage_inverses=ancestry, complete_coordinator_inverse=derivation,
        image16_reader_derivation=dict(original_sha256=sha(original), derived_sha256=sha(derived),
            before=before.decode(), after=after.decode(), replacements=1, complete_original_inverse=True,
            all_other_original_build_predicates_unchanged=True),
        complete_partition_bodies_matched=2317, all_inputs_unchanged=True, objects_reused=False,
        report=dict(path=str(report_path), **identity(report_path)),
        complete_artifacts=inputs.records, runtime_qualified=False,
        original35_qualified=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh complete build binding output")
    result = bind_current(args.build_report, args.binary)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print("PASS_EXACT_OPTIONS2317_COMPLETE_COLD_ARTIFACT_BINDING")


if __name__ == "__main__":
    main()
