#!/usr/bin/env python3
"""Admit common2322 records, then execute the whole original native44 replay body."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL_SHA = "d230aee90d09f3e7058b5aaae45a54384a1c5f45d3870e1af9831b6b72234daa"
IMAGE16_LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"


def need(value, message):
    if not value:
        raise ValueError(message)


def raw_identity(body):
    return dict(bytes=len(body), sha256=hashlib.sha256(body).hexdigest())


def identity(path):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), "ordinary complete replay input")
    return raw_identity(path.read_bytes())


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def derive(path):
    original = path.read_bytes()
    need(raw_identity(original)["sha256"] == ORIGINAL_SHA, "the complete original native44 replay source")
    start = b"    binding,manifest,binary=admit.bind(binding_path,build,HERE.parent/'source-manifest.json',repository,inputs)\n"
    boundary = b"    wanted={root/'report.json'};counts=dict(children=0,frames=0,owners=0,owner_unique=0,\n"
    need(original.count(start) == original.count(boundary) == 1, "unique complete old artifact-admission boundary")
    old_admission = original[original.index(start):original.index(boundary)]
    new_admission = (b"    binding,binary,refs,selected,parts,complete=PREPARED(inputs)\n"
                     b"    native,arena,audit,wire,observer=parts\n")
    edits = [
        (old_admission, new_admission, "admit the complete common build, original actual30 and unchanged44 population"),
        (b"wanted={root/'report.json'}", b"wanted={root/'report.json',root/'image16-admission.json'}",
         "include the exact original image16 coordinator's retained admission record"),
        (b"source=admit.SOURCE,elf=binding['elf']", b"source=PREPARED_SOURCE,elf=binding['elf']",
         "identify the actual new source independently of the old2077 artifact"),
    ]
    derived, audit = original, []
    for old, new, reason in edits:
        need(derived.count(old) == 1 and new not in derived, "one explicit replay admission edit")
        derived = derived.replace(old, new)
        audit.append(dict(reason=reason, removed=raw_identity(old), added=raw_identity(new), occurrences=1))
    inverse = derived
    for old, new, reason in reversed(edits):
        need(inverse.count(new) == 1, "unique exact replay admission inverse")
        inverse = inverse.replace(new, old)
    need(inverse == original, "every byte of the original replay source recovered")
    return derived, dict(schema="heptatorch.triangle-integrated.native44-replay-admission.v1",
        original=raw_identity(original), derived=raw_identity(derived), complete_original_inverse=True,
        original_comparison_and_replay_body_edits=0, original_math_owner_wire_lifetime_predicates_unchanged=True,
        original_replay_session_unchanged=True, edits=audit)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("records", "application", "parent-application", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--repository", type=Path, default=ROOT)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use isolated pure Python -I -S -B")
    repository = args.repository.resolve(strict=True)
    records = args.records.resolve(strict=True)
    application = args.application.resolve(strict=True)
    parent = args.parent_application.resolve(strict=True)
    original = records / "original-repository"
    references = records / "actual-reference30"
    package = original / "tools/ci/typed_view_chain218_2077_add_v1"
    lock_path = HERE / "native44-inputs.json"
    lock = json.loads(lock_path.read_text())
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    result = dict(schema="heptatorch.triangle-integrated.native44-pure-replay.v1", status="RUNNING",
                  native_executed=False, Torch_executed=False, full_pytorch_rewrite_complete=False)
    pins = {str(p): identity(p) for p in (Path(__file__).resolve(), lock_path)}
    try:
        for relative, expected in lock["qualification_sources"].items():
            path = repository / relative
            need(identity(path) == expected, "whole frozen complete common-image admission")
            pins[str(path)] = expected
        helper = load(repository / "tests/triangle_captured_training_v1/functional_sgd120.py", "pure44_helper")
        admission = load(repository / "tests/triangle_integrated_training_v1/binding.py", "pure44_binding")
        inherited = json.loads((repository / "tests/triangle_captured_training_v1/functional-sgd120-inputs.json").read_text())
        before, _ = admission.bind_application(application, parent, repository, inherited, helper, output / "build-before.json")
        need(before["source"]["sha256"] == lock["source_sha256"]
             and before["native_sha256"] == lock["native_sha256"], "exact common source and ELF before pure replay")
        sys.path.insert(0, str(package / "native"))
        reader = load(package / "native/reader_support.py", "reader_support")
        inputs = reader.Inputs()
        for source_root, inventory in ((original, lock["original_sources"]),
                                       (references, lock["actual_reference_files"])):
            for relative, expected in inventory.items():
                inputs.read(source_root / relative, expected)
        fresh_path = original / "tests/unified_autograd_fresh_v1/run.py"
        fresh = load(fresh_path, "common2322_frozen_actual30_contract")
        manifest = load(package / "native/admit.py", "admit").source_tree(inputs, package / "source-manifest.json")
        fixture_root = original / "tests/unified_autograd_recorded_v1/recorded_reference"
        fixture = fresh.base.bind_fixture(inputs, fixture_root)
        binary = application / "native-first/heptatorch"
        image16_path = records / "native/image16-admission.json"
        image16 = inputs.json(image16_path)
        need(image16["status"] == "PASS_PINNED_IMAGE16_BUILD_ADMISSION"
             and image16["native_sha256"] == lock["native_sha256"]
             and image16["source_sha256"] == lock["source_sha256"]
             and image16["selected_linker_sha256"] == IMAGE16_LINKER
             and image16["original_numerical_owner_lifetime_and_rollback_predicates_unchanged"]
             and image16["wrapper"] == identity(original / "tests/typed_training_v1/fresh44.py")
             and image16["original_fresh_source"] == identity(fresh_path),
             "complete actual original image16 wrapper admission record")
        # The original image16 wrapper selects exactly this linker constant.
        # Every predicate in the unchanged complete bind_build body still runs.
        need(fresh.base.LINKER_SHA == "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417",
             "whole original build reader's prior tool identity")
        fresh.base.LINKER_SHA = IMAGE16_LINKER
        bound = fresh.base.bind_build(inputs, binary, lock["source_sha256"], lock["native_sha256"])
        core = load(package / "native/native_core.py", "native_core")
        controls = load(package / "native/native_controls.py", "native_controls")
        qualify = load(package / "native/qualify.py", "qualify")
        ref_reader = load(package / "native/reference_records.py", "reference_records")
        historical, plan, recorded = fresh.base.reference_rows(inputs, fixture_root, package, ref_reader)
        actual, actual_proof = fresh.fresh_rows(inputs, references, historical, ref_reader)
        selected = qualify.expected_cases(plan, controls)
        complete = inputs.json(records / "native/report.json")
        need(complete["status"] == "PASS_NEW_NATIVE44_AGAINST_FRESH_TORCH30"
             and complete["schema"] == "heptatorch.unified-autograd.fresh30-native44.v1"
             and complete["binding"] == bound and complete["reference"] == actual_proof
             and complete["historical_fixture"] == fixture and complete["recorded_comparison"] == recorded
             and complete["qualification_sources"] == manifest["files"]
             and complete["children"] == len(selected) == len(complete["cases"]) == 44
             and complete["supported_lifetimes"] == 26 and complete["native_domain_refusal_children"] == 4
             and complete["native_control_children"] == 14 and complete["actual_torch_comparison"]
             and not complete["torch_launched_by_this_coordinator"]
             and not complete["original_private_reference_qualification_replayed"]
             and not complete["general_autograd_qualified"] and not complete["full_pytorch_rewrite_complete"]
             and [(r["case_id"], r["kind"]) for r in complete["cases"]] ==
                 [(r["case_id"], kind) for r, kind in selected],
             "all original native44/new-image/actual30 admission predicates and complete ordered population")
        parts = core.framework()
        prepared = (dict(elf=bound["native"]), binary, {r["case_id"]: r for r in actual}, selected, parts, complete)
        original_replay = package / "native/replay.py"
        derived, proof = derive(original_replay)
        (output / "derived-original-replay.py").write_bytes(derived)
        dump(output / "complete-original-inverse.json", proof)
        namespace = dict(__file__=str(original_replay), __name__="admitted_original_native44_pure_reader",
                         PREPARED=lambda current: prepared, PREPARED_SOURCE=lock["source_sha256"])
        exec(compile(derived, str(output / "derived-original-replay.py"), "exec"), namespace)
        result = namespace["read_all"](records / "native", None, None, references, original, inputs)
        need(result["counts"]["children"] == result["counts"]["complete_gate_replays"] == 44,
             "every original case, byte, Owner predicate and terminal state replayed")
        after, _ = admission.bind_application(application, parent, repository, inherited, helper, output / "build-after.json")
        need(before == after and all(identity(path) == expected for path, expected in pins.items()),
             "complete original build, input and replay producers unchanged")
        result.update(complete_inputs=inputs.recheck(), complete_original_inverse=proof,
            actual_torch_executed_this_run=False, original_native_coordinator_edits=0,
            original_comparison_and_replay_body_edits=0, native_report=identity(records / "native/report.json"),
            image16_admission=identity(image16_path), original_new_source_admission=identity(output / "complete-original-inverse.json"),
            build_before=identity(output / "build-before.json"), build_after=identity(output / "build-after.json"),
            complete_build_rechecks_equal=True, replay_producers=pins, full_pytorch_rewrite_complete=False)
    except BaseException as error:
        result.update(status="FAIL_COMMON2322_ORIGINAL_NATIVE44_REPLAY", error_type=type(error).__name__,
                      error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        dump(output / "report.json", result)
    print(json.dumps({key: result[key] for key in ("status", "counts", "native_executed", "Torch_executed")}, sort_keys=True))


if __name__ == "__main__":
    main()
