"""Whole original two-case gate with a complete seven-build common2764 binding."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/f64_clone_autograd_smoke_v1"
JOINT = ROOT / "tests/common2764_f64_seed_boundaries_v1/binding.py"
SOURCE = "d5cbd93455e4e0ce03c84efe988a8e72d769b4964f71617f70ffa282ef11065d"
PARENT = "5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026"
PREVIOUS = "cb57878da14f37444766117239eae46ac10da86df6b7b69d56c32af6f43cf6ee"


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def fixed():
    lock = json.loads((HERE / "source-lock.json").read_bytes())
    need(lock["schema"] == "heptatorch.common2764.f64-clone-smoke.binding-only.v1"
         and lock["source_sha256"] == SOURCE and lock["parent_source_sha256"] == PARENT
         and lock["original_source_sha256"] == PREVIOUS, "exact original and joint source contract")
    need(lock["complete_joint_binding_file_pins_frozen"] is True
         and lock["joint_binding_files"]
         and str(JOINT.relative_to(ROOT)) in lock["joint_binding_files"],
         "actual complete joint binding producer pins are required")
    need(len(lock["original_files"]) == 9, "all nine unchanged original diagnostic producers")
    rows = {}
    for relative, pin in {**lock["original_files"], **lock["joint_binding_files"]}.items():
        path = ROOT / relative
        need(path.is_file() and path.resolve() == path, "ordinary canonical complete producer")
        raw = path.read_bytes()
        need(identity(raw) == pin, "whole fixed original or joint producer: " + relative)
        rows[relative] = raw
    return lock, rows


def joint_binding(rows):
    relative = str(JOINT.relative_to(ROOT))
    before = rows[relative]
    spec = importlib.util.spec_from_file_location("clone_smoke_complete_common2764_binding", JOINT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(JOINT.read_bytes() == before and module.SOURCE == SOURCE,
         "entire unchanged common2764 admission")
    return module


def complete_paths(binary, build_report, parent_source):
    paths = [Path(value).absolute() for value in (binary, build_report, parent_source)]
    need(all(path == path.resolve(strict=True) for path in paths), "exact real canonical gate paths")
    binary, build_report, parent_source = paths
    candidate = build_report.parent.parent
    need(build_report.parent.name == "native" and candidate.name == "common2764-build",
         "explicit final joint build root")
    execution = candidate.parent
    rows = dict(
        binary=execution / "common2764-build/native/heptatorch",
        build_report=execution / "common2764-build/native/build.json",
        parent_source=execution / "common2712-build/aggregate.hepta",
        parent_build_report=execution / "common2712-build/native/build.json",
        seed_parent_source=execution / "common2711-build/aggregate.hepta",
        seed_parent_build_report=execution / "common2711-build/native/build.json",
        ancestor_source=execution / "common2699-build/aggregate.hepta",
        ancestor_build_report=execution / "common2699-build/native/build.json",
        base_build_report=execution / "common2678-build/native/build.json",
        common_build_report=execution / "common2671-build/native/build.json",
        donor_parent_source=execution / "donor2553/aggregate.hepta",
        layout_build_report=execution / "common2713-build/native/build.json")
    need(len(rows) == 12 and rows["binary"] == binary and rows["build_report"] == build_report
         and rows["parent_source"] == parent_source, "all exact original CLI input roles")
    need(all(path.is_file() and path.resolve(strict=True) == path and path.is_relative_to(execution)
             for path in rows.values()), "all twelve complete actual input paths in one execution")
    return types.SimpleNamespace(**rows)


def install():
    lock, rows = fixed()
    raw = rows["tests/f64_clone_autograd_smoke_v1/binding.py"]
    joint = joint_binding(rows)
    replacements = [
        ('SOURCE = "' + PREVIOUS + '"', 'SOURCE = "' + SOURCE + '"', 1),
        ("f64_clone_autograd_v1/compose.py", "common2712_clone_union_v2/compose.py", 2),
        ("2724", "2764", 2),
        ("    return sorted(paths)\n",
         "    paths.update(_ADAPTER_SOURCES)\n    paths.update(_JOINT_SOURCE_PATHS())\n    return sorted(paths)\n", 1),
    ]
    effective = raw.decode()
    for before, after, count in replacements:
        need(effective.count(before) == count and after not in effective, "exact whole binding edit")
        effective = effective.replace(before, after)
    inverse = effective
    for before, after, count in reversed(replacements):
        need(inverse.count(after) == count, "exact whole binding inverse site")
        inverse = inverse.replace(after, before)
    need(inverse.encode() == raw, "every original binding byte restored")
    proof = dict(original=identity(raw), effective=identity(effective.encode()),
        complete_original_binding_inverse=True,
        edits=[dict(before=a, after=b, occurrences=n) for a,b,n in replacements],
        all_nine_original_producers_unchanged=True,
        original_reference_numeric_Owner_rollback_and_release_predicates_unchanged=True,
        additional_actual_seven_build_admission_required=True,
        extra2724_cold_build_required=False)
    paths = [HERE / name for name in ("adapter.py", "run.py", "source-lock.json")]
    paths += [ROOT / name for name in lock["original_files"]]
    paths += [ROOT / name for name in lock["joint_binding_files"]]
    new = types.ModuleType("binding")
    new.__file__ = str(ORIGINAL / "binding.py")
    new.__dict__.update(_ADAPTER_SOURCES=tuple(paths), _JOINT_SOURCE_PATHS=joint.source_paths)
    exec(compile(effective, new.__file__ + ":whole-joint2764", "exec", dont_inherit=True, optimize=0),
         new.__dict__)
    derived_bind = new.bind

    def bind(binary, build_report, parent_source):
        args = complete_paths(binary, build_report, parent_source)
        complete = joint.bind(args)
        need(complete["source_sha256"] == SOURCE
             and complete["actual_execution_lock"]["functions"] == 2764,
             "actual complete seven-build source and observed execution identity")
        candidate = derived_bind(args.binary, args.build_report, args.parent_source)
        need(candidate["source_sha256"] == SOURCE and candidate["functions"] == 2764
             and candidate["native_sha256"] == complete["native_sha256"],
             "same complete joint ELF in both full readers")
        fixed()
        candidate["complete_joint_seven_build_admission"] = complete
        candidate["whole_original_two_case_binding_inverse"] = proof
        return candidate

    new.bind = bind
    new.DERIVATION = proof
    sys.modules["binding"] = new
    return new, proof


def main():
    lock, rows = fixed()
    new, proof = install()
    sys.path.insert(0, str(ORIGINAL))
    for name in ("cases", "engine", "model", "reader"):
        sys.modules.pop(name, None)
    raw = rows["tests/f64_clone_autograd_smoke_v1/run.py"]
    scope = dict(__name__="common2764_entire_original_two_case_gate", __file__=str(ORIGINAL / "run.py"))
    exec(compile(raw, scope["__file__"], "exec", dont_inherit=True, optimize=0), scope)
    need(sys.modules["binding"] is new, "only complete binding specialization entered original gate")
    return scope["main"]()


if __name__ == "__main__":
    raise SystemExit(main())
