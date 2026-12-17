"""Full eight-build and original three-build admissions for the frozen465 gate."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / "tests/rankn_bool_bitwise_v1"
SHARED = ROOT / "tests/common2778_native_v1/binding.py"
SOURCE_SHA256 = "c29ae1b2d817800d2ee8c29bdff5ddc31b60af9ae04fdc9e7e81fcb51f9818fd"
ORIGINAL_SOURCE_SHA256 = "615260cf726ae4f5eeec77e890006b0e25efc4f1292a83867c83a374926746ee"
ORIGINAL_PARENT_SHA256 = "0521a8013d721af4965831331d06ad29433d5fd67c9c75b06fadd6a827745503"
ORIGINAL_PARENT_READER = "tests/unified_retained_leaf_layout_v1/binding.py"
ORIGINAL_PARENT_READER_SHA = "5a8e08d596b6ced75d3d4f8c0416f6ea2980bd4586c7e0aa99514811467e1faf"
FIELDS = ("binary", "build_report", "parent_source", "parent_build_report",
          "seed_parent_source", "seed_parent_build_report", "ancestor_source",
          "ancestor_build_report", "base_build_report", "common_build_report",
          "donor_parent_source", "layout_build_report", "previous_build_report")
OWN = ("binding.py", "derive.py", "run.py", "replay.py", "check.py", "source-lock.json")
CONFIG = None


def need(value, label):
    if not value:
        raise ValueError(label)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "whole ordinary physical input")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, n) == getattr(after, n) for n in fields),
         "whole physical input unchanged while reading")
    return raw


def identity(path):
    raw = read(path)
    return dict(bytes=len(raw), sha256=sha(raw))


def load(path, name):
    before = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    need(read(path) == before, "complete imported producer unchanged")
    return result


def _lock():
    value = json.loads(read(HERE / "source-lock.json"))
    need(value["schema"] == "heptatorch.common2778.original465.source-lock.v1"
         and value["source_sha256"] == SOURCE_SHA256
         and value["original_source_sha256"] == ORIGINAL_SOURCE_SHA256
         and value["original_parent_source_sha256"] == ORIGINAL_PARENT_SHA256,
         "explicit whole original465 and common2778 source profile")
    need(len(value["original_gate_files"]) == 14, "all fourteen frozen original producers")
    for relative, pin in value["original_gate_files"].items():
        raw = read(ROOT / relative)
        need(dict(bytes=len(raw), sha256=sha(raw)) == {n: pin[n] for n in ("bytes", "sha256")}
             and hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == pin["git_blob"],
             "every complete frozen original465 producer: " + relative)
    need(set(value["shared_files"]) == {"binding.py", "observe.py", "source-lock.json", "execution-lock.json"},
         "complete observed shared eight-build package")
    for name, pin in value["shared_files"].items():
        need(identity(SHARED.parent / name) == pin, "whole fixed shared eight-build producer: " + name)
    return value


def configure(args):
    global CONFIG
    fixed = _lock()
    values = types.SimpleNamespace(**{name: Path(getattr(args, name)).resolve(strict=True) for name in FIELDS})
    shared = load(SHARED, "bool465_actual_complete_common2778_shared_binding")
    shared_context = shared.configure(values)
    need(shared.SOURCE == SOURCE_SHA256, "same explicitly configured final common2778 source")
    outer_path = values.ancestor_build_report.parent.parent / "build.json"
    outer = json.loads(read(outer_path))
    builder = Path(outer["builder"]["path"])
    suffix = Path("tools/current_runtime/rankn_retained_leaf_layout_v1/build.py")
    need(builder.parts[-len(suffix.parts):] == suffix.parts, "actual original2699 physical builder")
    baseline = builder.parents[len(suffix.parts) - 1]
    need(baseline / suffix == builder and baseline == shared_context.baseline_root,
         "original three-build source root is the actual shared baseline root")
    path = baseline / ORIGINAL_PARENT_READER
    need(sha(read(path)) == ORIGINAL_PARENT_READER_SHA, "complete unchanged original three-build reader")
    parent = load(path, "bool465_actual_original2699_2678_2671_binding")
    original_gate = load(OLD / "binding.py", "bool465_complete_original_source_census")
    CONFIG = types.SimpleNamespace(args=values, shared=shared, original_gate=original_gate,
        parent=parent, baseline_root=baseline, ancestor_outer=outer,
        ancestor_outer_path=outer_path, lock=fixed)
    return CONFIG


def execution():
    need(CONFIG is not None, "configure all thirteen complete physical inputs")
    return CONFIG.shared.execution()


def source_paths():
    need(CONFIG is not None, "configure actual D and N source roots before source capture")
    _lock()
    result = set(CONFIG.shared.source_paths()) | set(CONFIG.original_gate.source_paths())
    result |= set(CONFIG.parent.source_paths()) | {HERE / name for name in OWN}
    need(all(p.is_absolute() and p.is_file() for p in result), "all actual complete physical producers exist")
    return tuple(sorted(result))


def original_local_names():
    original = load(OLD / "native.py", "bool465_original_complete_local_census")
    names = set(original.s.PINS) | {"tests/rankn_index_views/support.py"}
    names |= {"tests/rankn_bool_bitwise_v1/" + name for name in
              ("cases.py", "reference.py", "collect_reference.py", "binding.py", "native.py",
               "controls.py", "run.py", "inputs-lock.json")}
    names |= set(json.loads(read(OLD / "inputs-lock.json"))["inherited_sources"])
    return names


def _capture(paths):
    result = {}
    for path in sorted(paths):
        need(path.is_absolute(), "actual absolute producer path")
        if path.is_relative_to(ROOT):
            name = path.relative_to(ROOT).as_posix()
        elif path.is_relative_to(CONFIG.baseline_root):
            name = "external-baseline/" + path.relative_to(CONFIG.baseline_root).as_posix()
        else:
            raise ValueError("unaccounted physical source root: " + str(path))
        need(name not in result and ".." not in Path(name).parts and not Path(name).is_absolute(),
             "one ordinary captured path for every physical source")
        result[name] = path
    need(len(result) == len(paths) == len(set(result.values())),
         "the explicit capture map never collapses distinct physical files")
    return result


def capture_paths(local_names):
    need(CONFIG is not None, "complete physical roots configured")
    need(set(local_names) == original_local_names(), "complete unchanged original local producer census")
    local = set()
    for name in local_names:
        part = Path(name)
        need(not part.is_absolute() and ".." not in part.parts and part.as_posix() == name,
             "ordinary original local producer name")
        local.add(ROOT / part)
    return _capture(set(source_paths()) | local)


def validate_capture(recorded):
    expected = capture_paths(original_local_names())
    need(recorded == {name: str(path) for name, path in expected.items()},
         "all captured source names map to the same complete actual D and N files")
    return expected


def bind(report_path, binary, source_sha256, parent_source):
    need(CONFIG is not None and source_sha256 == SOURCE_SHA256, "explicit observed common2778 configured")
    a = CONFIG.args
    need(Path(report_path).resolve(strict=True) == a.build_report
         and Path(binary).resolve(strict=True) == a.binary
         and Path(parent_source).resolve(strict=True) == a.parent_source,
         "the actual gate arguments are the shared physical build arguments")
    before = {str(p): identity(p) for p in source_paths()}
    outer_raw = read(CONFIG.ancestor_outer_path)
    outer = json.loads(outer_raw)
    need(outer == CONFIG.ancestor_outer
         and Path(outer["native_build"]["path"]).resolve(strict=True) == a.ancestor_build_report
         and read(outer["source"]["path"]) == read(a.ancestor_source)
         and sha(read(a.ancestor_source)) == ORIGINAL_PARENT_SHA256,
         "whole original2699 source and actual cold ancestry retained")
    original_three = CONFIG.parent.bind(a.ancestor_build_report, Path(outer["native"]["path"]),
        ORIGINAL_PARENT_SHA256, Path(outer["parent"]["path"]), a.donor_parent_source,
        a.base_build_report, a.common_build_report)
    composer = CONFIG.original_gate.composer
    old_source, old_proof = composer.compose(a.ancestor_source, ORIGINAL_PARENT_SHA256)
    need(sha(old_source) == ORIGINAL_SOURCE_SHA256
         and composer.inverse(old_source, ORIGINAL_PARENT_SHA256) == read(a.ancestor_source),
         "entire original2704 source derives and restores its full original2699 parent")
    full = CONFIG.shared.bind(a)
    current_source = read(a.build_report.parent.parent / "aggregate.hepta")
    need(sha(current_source) == SOURCE_SHA256 and full["source_sha256"] == SOURCE_SHA256
         and full["total_actual_cold_builds"] == 8 and full["all_physical_inputs_unchanged"] is True,
         "complete final candidate source and eight actual cold build admissions")
    previous, current = composer.functions(old_source), composer.functions(current_source)
    preserved = old_proof["changed_parent_functions"] + old_proof["added_functions"]
    need(len(preserved) == len(set(preserved)) == 6, "all six complete original Bool entry and kernel bodies")
    for name in preserved:
        need(previous[name] == current[name], "whole original Bool native body retained: " + name)
    need(before == {str(p): identity(p) for p in source_paths()}
         and read(CONFIG.ancestor_outer_path) == outer_raw,
         "all complete actual source and original ancestry inputs unchanged")
    result = dict(full)
    result.update(objects=full["units"], complete_original2699_admission=original_three,
        complete_original2704_source_admission=old_proof,
        complete_original2704_parent_inverse=True,
        complete_original_bool_native_bodies={name: sha(previous[name]) for name in preserved},
        actual_original_three_build_source_root=str(CONFIG.baseline_root),
        all_original_2699_2678_2671_admission_predicates_preserved=True,
        original2704_native_qualification_transferred=False,
        source_only2704_is_not_an_additional_cold_build=True,
        original465_source_files=before, native_qualification_granted=False)
    return result
