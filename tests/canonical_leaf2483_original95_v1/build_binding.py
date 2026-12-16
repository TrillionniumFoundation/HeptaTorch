#!/usr/bin/env python3
"""Complete original artifact predicates on both fresh canonical2483 cold builds."""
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
SOURCE_SHA = "43783e6332706cbf05d57f882d552b915d7a479070c93e752041e019709b7284"
NATIVE_SHA = "acd5a359169744d85c2456abcf98860aca0c9edf2d7c3073089ce345b85243dd"
IMAGE16 = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
COORDINATOR = "d566c58f2546f2e2a0674331d5ad5abcce2bf825789b16bb03330f6a74aba37c"
ORIGINAL_OPTIONS_BUILD = "tests/original35_data_alias_successor_v1/options_build.py"
ORIGINAL_OPTIONS_BUILD_SHA = "239e648dbe4de75c6a8451e726557e40e00948cc6f4b651da63778e6ed2dbeee"
CANONICAL_BINDING = "tests/canonical_leaf2483_binary_v1/binding.py"
CANONICAL_BINDING_SHA = "36f4d4bae55fb1b29609e6b2f64f2941c01ed5b91064f68d3dc039797dc9af89"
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
    """Keep the whole old producer census and every actual receiving producer."""
    bootstrap = Inputs()
    original = load(ROOT / ORIGINAL_OPTIONS_BUILD, "original95_complete_old_inventory",
                    bootstrap, ORIGINAL_OPTIONS_BUILD_SHA)
    old_inventory = original.current_inventory()
    binding = load(ROOT / CANONICAL_BINDING, "original95_complete_canonical_inventory",
                   bootstrap, CANONICAL_BINDING_SHA)
    paths = {ROOT / relative for relative in old_inventory}
    paths.update(ROOT / relative for relative in binding.PINS)
    paths.update((ROOT / ORIGINAL_OPTIONS_BUILD, ROOT / CANONICAL_BINDING,
                  Path(__file__).resolve()))
    for directory in (HERE, ROOT / "tests/canonical_leaf2483_entry326_v1"):
        paths.update(path for path in directory.iterdir()
                     if path.is_file() and path.suffix in (".py", ".json", ".md"))
    result = {path.relative_to(ROOT).as_posix(): identity(path) for path in sorted(paths)}
    need(all(result[relative] == fact for relative, fact in old_inventory.items()),
         "every complete original options2317 producer remains byte-identical")
    for relative, expected in FIXED.items():
        need(result[relative]["sha256"] == expected, "fixed complete historical producer: " + relative)
    need(result[ORIGINAL_OPTIONS_BUILD]["sha256"] == ORIGINAL_OPTIONS_BUILD_SHA
         and result[CANONICAL_BINDING]["sha256"] == CANONICAL_BINDING_SHA,
         "both complete original and actual receiving admissions")
    bootstrap.recheck()
    return result


def bind_current(report_path, binary):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized Python -I -S -B")
    report_path, binary = Path(report_path).resolve(strict=True), Path(binary).resolve(strict=True)
    native = report_path.parent
    application = native.parent
    need(report_path.name == "build.json" and binary == native / "heptatorch"
         and native.name == "cold-a", "the actual primary canonical2483 cold build")
    inputs = Inputs()
    inventory = current_inventory()
    for relative, pin in inventory.items():
        inputs.read(ROOT / relative, pin)
    source_reader = load(HERE / "sources.py", "original95_complete_receiving_sources", inputs)
    receiving_sources = source_reader.check(inputs)
    binding = load(ROOT / CANONICAL_BINDING, "original95_complete_canonical_cold_pair",
                   inputs, CANONICAL_BINDING_SHA)
    current, inverse, selected, cold = binding.admit_application(application, inputs)
    candidate = inputs.json(application / "candidate.json")
    need(selected == binary
         and current["source_sha256"] == cold["source_sha256"] == SOURCE_SHA
         and current["native_sha256"] == cold["native_sha256"] == NATIVE_SHA
         and current["functions"] == candidate["functions"] == 2483
         and current["units"] == candidate["complete_object_count"] == 44
         and candidate["native_tool_processes"] == 90
         and candidate["source"] == dict(bytes=7734059, sha256=SOURCE_SHA)
         and candidate["native"] == dict(bytes=9396224, sha256=NATIVE_SHA)
         and candidate["side"] == "candidate"
         and candidate["selected_parent_profile"] == "2483"
         and inverse["every_original_artifact_and_cold_predicate_reexecuted"] is True
         and inverse["every_complete_native_object_and_ELF_recompared"] is True
         and inverse["all_newer_IEEE_typed_compare_bitwise_and_F32_source_bodies_preserved"] is True
         and inverse["original_numerical_qualification_transferred"] is False
         and cold["compared_files"] == 3 * 44 + 6
         and cold["actual_artifacts_compared_byte_for_byte"] is True
         and cold["shared_artifact_inodes_rejected"] is True
         and cold["receipts_independently_bound"] is True,
         "whole actual canonical2483 ancestry, both fresh cold images and every artifact predicate")
    # Execute the original options route's complete physical artifact reader
    # on each actual cold directory. Its only source edit remains image16.
    reader_path = ROOT / "tests/unified_autograd_recorded_v1/run.py"
    original = inputs.read(reader_path, FIXED[str(reader_path.relative_to(ROOT))])
    before = b'LINKER_SHA = "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"'
    after = ('LINKER_SHA = "' + IMAGE16 + '"').encode()
    need(original.count(before) == 1 and after not in original, "one exact original tool-identity substitution")
    derived = original.replace(before, after, 1)
    need(derived.count(after) == 1 and derived.replace(after, before, 1) == original,
         "complete original physical-reader source inverse")
    reader = load(reader_path, "original95_unchanged_physical_reader", inputs, body=derived)
    physical = {}
    reports = {}
    for label in ("cold-a", "cold-b"):
        directory = application / label
        physical[label] = reader.bind_build(inputs, directory / "heptatorch", SOURCE_SHA, NATIVE_SHA)
        report = inputs.json(directory / "build.json")
        reports[label] = report
        need(physical[label]["functions"] == 2483 and physical[label]["units"] == 44
             and physical[label]["compiler_linker_processes"] == 45
             and report["linker_sha256"] == IMAGE16
             and report["limits"]["image_bytes"] == 16777216
             and report["linker_image16_derivation"]["complete_original_source_inverse"],
             "every original source/object/stderr/process predicate on each actual cold build")
    need(physical["cold-a"] == physical["cold-b"]
         and sum(row["compiler_linker_processes"] for row in physical.values()) == 90,
         "both complete original artifact checks agree with the actual ninety tool processes")

    portable_relative = "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py"
    portable = load(ROOT / portable_relative, "original95_unchanged_partition_reader",
                    inputs, FIXED[portable_relative])
    manifest = inputs.json(application / "source/manifest.json")
    need(inputs.read(application / "source/manifest.json") == inputs.read(native / "manifest.json"),
         "actual original partition manifest equals native copied manifest")
    source, units, summary = portable.check_sources(manifest, application / "source", inputs.read)
    need(source == inputs.read(native / "runtime.hepta") and len(units) == 44
         and summary["complete_core_bodies_matched"] == summary["functions"] == 2483,
         "every original core body and import/export relation occurs in complete compiled partitions")
    for entry, unit_raw, _ in units:
        for label in ("cold-a", "cold-b"):
            need(unit_raw == inputs.read(application / label / (entry["name"] + ".hepta")),
                 "complete checked partition bytes equal each actual compiler input")
    need(current_inventory() == inventory, "all complete historical and receiving producers unchanged")
    inputs.recheck()
    return dict(source_sha256=SOURCE_SHA, native_sha256=NATIVE_SHA, functions=2483, units=44,
        compiler_linker_processes=90, per_cold_compiler_linker_processes=45,
        complete_native_artifact_predicates=physical,
        complete_source_stage_inverses=inverse["complete_original2483_ancestry"],
        complete_coordinator_inverse=inverse,
        image16_reader_derivation=dict(original_sha256=sha(original), derived_sha256=sha(derived),
            before=before.decode(), after=after.decode(), replacements=1, complete_original_inverse=True,
            all_other_original_build_predicates_unchanged=True),
        complete_partition_bodies_matched=2483, all_inputs_unchanged=True, objects_reused=False,
        report=dict(path=str(report_path), **identity(report_path)),
        complete_artifacts=inputs.records, complete_current_candidate=candidate,
        complete_current_source_admission=receiving_sources, complete_two_cold_comparison=cold,
        original_options2317_physical_reader_reexecuted_for_both_colds=True,
        original2317_numerical_qualification_transferred=False,
        runtime_qualified=False, original35_qualified=False, full_pytorch_rewrite_complete=False)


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
    print("PASS_EXACT_CANONICAL2483_ORIGINAL95_COMPLETE_COLD_ARTIFACT_BINDING")


if __name__ == "__main__":
    main()
