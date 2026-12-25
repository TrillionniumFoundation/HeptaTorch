#!/usr/bin/env python3
"""Materialize a separately admitted observing builder; execute no compiler or linker."""

import json
import os
from pathlib import Path
import stat
import hashlib
import types

PREFIX = "continuation/main64_object_layout_observation_v1/source-binding-v1"
SCHEMA = "heptatorch.main64-object-layout.source-binding.input.v1"
PROFILE = "main-f32-current86-adamw-fourteen-conv-pair-public-source-v1"
VARIANT = "main64-object-layout-observation-v1"
REPORT = "SOURCE-ADMISSION.json"
BUILDER = "tools/current_runtime/build.py"
MANIFEST = "tools/current_runtime/source/manifest.json"
SOURCE = "tools/current_runtime/source/"
RUNTIME = "tools/current_runtime/source/runtime.hepta"
INSPECTOR = "tools/stack_budget/inspect_stack.py"
FIXED = {
    "original_cold": {
        "blob_sha": "e21d3993a09a9bbd9452b3072a9cc262a25960fc",
        "bytes": 36988,
        "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/qualify_two_cold.py",
        "sha256": "aebaa277db4761ccf980f8d586eed2fed1a80e17eba7d8ecc512876509f0ca8c"
    },
    "original_cold_input": {
        "blob_sha": "5a43bc179f649a7ba388cf069fe55134113ec546",
        "bytes": 159339,
        "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/input.json",
        "sha256": "5301cf35e6004b813782dda53e3b8d9140bd35966024aa9833ab741bdbbfba2a"
    },
    "original_conv": {
        "path": "continuation/main_f32_current86_conv_pair_v1/apply_source.py",
        "blob_sha": "9dea68c5feca74221d97c73ff7fb2b1a7965de8f",
        "bytes": 33106,
        "sha256": "5dce70cbdb64ce0af56028d17129611a8c2abda543e902a6201a3ef387a5dd39"
    },
    "original_conv_input": {
        "path": "continuation/main_f32_current86_conv_pair_v1/input.json",
        "blob_sha": "94dcf6ee8bb0e09692a4560fb4c069ad2f94d410",
        "bytes": 140447,
        "sha256": "0739604b411e0e2d2c0e9b93403347794df7c35775feab19843046e785ef527b"
    },
    "utilities": {
        "blob_sha": "65b261e0e5d5ca121a974bd6c77d16839705ff46",
        "bytes": 82855,
        "path": "continuation/integrated_root_seed_profile_v1/build.py",
        "sha256": "487ffdbb74325a8b9d0e1085f55f3f23201a7e0102b2c73c5eb27ae9a110ff42"
    },
    "adamw_helpers": {
        "blob_sha": "3cc772816e5d6bdc13f97868ebba5372498ad0d0",
        "bytes": 27015,
        "path": "continuation/main_f32_current86_adamw_v1/apply_source.py",
        "sha256": "83ab301ae8ab7ddcc78ad9392a81b915dd99f09f7f8fca9d9d6431a113e3d8c9"
    },
    "projection": {
        "path": "continuation/main64_object_layout_observation_v1/cold-binding-analysis-v1/source82-projection.json",
        "blob_sha": "0c858fff0f9b12751005df46a9dc2297995006ef",
        "bytes": 45083,
        "sha256": "1bce3f5ccc4916ee728ad68634c67de571dc94655479988f85655fdc44498743"
    },
    "analysis": {
        "path": "continuation/main64_object_layout_observation_v1/cold-binding-analysis-v1/analysis.json",
        "blob_sha": "2262bef0e7c2058bf4947875e61ad3305225fc8a",
        "bytes": 59214,
        "sha256": "d5f5e4d536be4828ed8bfaf89bf30e02be9f157059e636605967d382bd786798"
    },
    "builder_before": {
        "path": "continuation/main64_object_layout_observation_v1/before/build.py",
        "blob_sha": "75f3101e540c4ea23386a9810b0a5f86e5a6b61a",
        "bytes": 18797,
        "sha256": "9252b61442fae195ead663dd0ceec2327efbb0eaf919dd48c2adc0a4a83de2be"
    },
    "builder_after": {
        "path": "continuation/main64_object_layout_observation_v1/after/build.py",
        "blob_sha": "05c905dc494c80cd29ef143ac721addff902dcb0",
        "bytes": 26732,
        "sha256": "29fd3a6354f10dcc182a31fa34181e58a5fb09eeb6f864eadfd2cccb9c694406"
    },
    "builder_derivation": {
        "path": "continuation/main64_object_layout_observation_v1/complete-source-derivation.json",
        "blob_sha": "64056eadc63574b17df87650066354bedfd5c7e5",
        "bytes": 17765,
        "sha256": "1e77c977c658a2674e11e2f3909c564a2b197a5545e89c57cea85555e7ac9b93"
    },
    "stack_inspector": {
        "path": "continuation/main_f32_actual_source_recovery_v1/parts/1212da145674c3dd3f2afcd319d02a38b5cf9bc6.txt",
        "blob_sha": "1212da145674c3dd3f2afcd319d02a38b5cf9bc6",
        "bytes": 4962,
        "sha256": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
    }
}

def require(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode()
                                    + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def initial_read(path, pin):
    require(not path.is_symlink() and path.is_file(), "regular initial file")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        raw = stream.read()
        after = os.fstat(stream.fileno())
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size",
              "st_mtime_ns", "st_ctime_ns")
    require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
            and all(getattr(before, k) == getattr(after, k)
                    == getattr(path.lstat(), k) for k in fields),
            "initial complete file remained fixed")
    require(identity(raw) == {k: pin[k] for k in ("blob_sha", "bytes", "sha256")},
            "complete fixed initial program identity")
    return raw

def module(raw, path, name):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result

def bind(repository, input_path, input_sha256, retained_root):
    repository = Path(repository).resolve(strict=True)
    Q = module(initial_read(repository / FIXED["original_cold"]["path"],
                            FIXED["original_cold"]),
               repository / FIXED["original_cold"]["path"],
               "main64_observer_frozen_conv_cold")
    old = Q.bootstrap(repository, repository / FIXED["original_cold_input"]["path"],
                      FIXED["original_cold_input"]["sha256"], retained_root)
    require(len(old) == 15 and old[0] == repository,
            "complete original fifteen-slot cold bootstrap")
    P, custody, original_bodies = old[2], old[11], old[12]
    input_path = Path(input_path).resolve(strict=True)
    require(input_path == repository / PREFIX / "input.json", "fixed binding input path")
    raw = custody.read(input_path, limit=4 << 20)
    require(identity(raw)["sha256"] == input_sha256, "whole binding input SHA")
    I = P.decode(raw)
    require(I["schema"] == SCHEMA and I["profile"] == PROFILE
            and I["build_driver_variant"] == VARIANT
            and P.same(I["fixed"], FIXED), "exact observer and frozen parent roles")
    require(P.same(old[6], P.decode(custody.read(
                repository / FIXED["original_cold_input"]["path"],
                FIXED["original_cold_input"], 4 << 20))),
            "unchanged complete original cold input")
    expected = {pin["path"]: pin for pin in old[6]["files"]}
    for pin in list(FIXED.values()) + [I["program"]]:
        prior = expected.get(pin["path"])
        require(prior is None or P.same(prior, pin), "one identity per runtime path")
        expected[pin["path"]] = pin
    files = I["files"]
    require([pin["path"] for pin in files] == sorted(expected)
            and all(P.same(pin, expected[pin["path"]]) for pin in files)
            and len(files) == I["file_count"]
            and sum(pin["bytes"] for pin in files) == I["full_file_bytes"]
            and sum(pin["path"].endswith(".py") for pin in files) == I["python_count"],
            "entire original closure plus exact independent binding inputs")
    compiled = 0
    for pin in files:
        path = P.relative(repository, pin["path"])
        body = custody.read(path, pin, 64 << 20)
        if pin["path"].endswith(".py"):
            compile(body, str(path), "exec", dont_inherit=True, optimize=0)
            compiled += 1
    require(compiled == I["python_count"], "complete binding runtime Python compile")
    require(P.relative(repository, I["program"]["path"])
            == Path(__file__).resolve(strict=True), "actual executing binding program")
    require(P.same(I["original14_limits"], old[6]["limits"])
            and len(I["original14_limits"]) == 14
            and P.same(I["retained_files"], old[6]["retained_files"])
            and I["retained_commit"] == old[6]["retained_commit"]
            and I["retained_tree"] == old[6]["retained_tree"]
            and P.same(I["compiler"], old[6]["compiler"])
            and P.same(I["linker"], old[6]["linker"]),
            "all original fourteen limits, retained68 and compiler/linker preserved")
    projection_contract(repository, P, custody, old, I)
    custody.stable()
    return repository, Q, old, I, custody.files[str(input_path)]


def projection_contract(repository, P, custody, old, I):
    projection = P.decode(custody.read(repository / FIXED["projection"]["path"],
                                      FIXED["projection"], 4 << 20))
    before, after = projection["source82_before"], projection["source82_after"]
    VI = old[14][3][4]
    require(projection["schema"] ==
            "heptatorch.main4396.observing-builder.source82-binding-plan.v1"
            and projection["source_profile"] == PROFILE
            and projection["proposed_build_driver_variant"] == VARIANT
            and P.same(projection["exact_parent_input"], FIXED["original_conv_input"])
            and len(before) == len(after) == 82 and set(before) == set(after)
            and P.same(before, VI["source82"])
            and P.same(I["source82_before"], before)
            and P.same(I["source82_after"], after)
            and P.same(I["client14"], VI["client14"])
            and P.same(projection["whole_client14_unchanged"], VI["client14"])
            and len(VI["client14"]) == 14, "whole fixed82 and separate unchanged14")
    for mapping in (before, after, VI["client14"]):
        require(all(set(pin) == {"blob_sha", "bytes", "sha256"}
                    and type(pin["bytes"]) is int for pin in mapping.values()),
                "all complete three-identity logical files")
    require(sorted(n for n in before if not P.same(before[n], after[n])) == [BUILDER]
            and before[BUILDER] == {k: FIXED["builder_before"][k]
                                   for k in ("blob_sha", "bytes", "sha256")}
            and after[BUILDER] == {k: FIXED["builder_after"][k]
                                  for k in ("blob_sha", "bytes", "sha256")}
            and P.same(I["original14_limits"], projection["original14_limits"])
            and sum(p["bytes"] for p in before.values()) == 31597394
            and sum(p["bytes"] for p in after.values()) == 31605329,
            "only the complete observing builder changes, exactly7935 bytes")
    return projection


def paths(P, repository, retained_root, parent_output, output):
    parent_output = Path(parent_output).resolve(strict=True)
    P.no_links(parent_output)
    require(parent_output.is_dir() and parent_output != repository
            and repository not in parent_output.parents
            and parent_output not in repository.parents
            and parent_output != retained_root
            and retained_root not in parent_output.parents
            and parent_output not in retained_root.parents, "separate original cold scope")
    output = Path(output).absolute()
    P.no_links(output)
    require(output == parent_output / "observing-source",
            "one fresh observing-source sibling of the unchanged conv directory")
    return parent_output, output


def whole_tree(P, custody, root, expected):
    require(P.inventory(root) == sorted(expected), "exact whole tree membership")
    raw = {name: custody.read(P.relative(root, name), pin, 64 << 20)
           for name, pin in sorted(expected.items())}
    require({name: identity(body) for name, body in raw.items()} == expected,
            "every whole physical file has all three exact identities")
    return raw


def driver_contract(repository, P, custody, before, after):
    original = custody.read(repository / FIXED["builder_before"]["path"],
                            FIXED["builder_before"])
    observing = custody.read(repository / FIXED["builder_after"]["path"],
                             FIXED["builder_after"])
    D = P.decode(custody.read(repository / FIXED["builder_derivation"]["path"],
                             FIXED["builder_derivation"], 4 << 20))
    require(before == original and after == observing
            and len(D["exact_literal_edits"]) == 2, "whole fixed two-edit builder")
    forward = original
    for edit in D["exact_literal_edits"]:
        prior, following = edit["before"].encode(), edit["after"].encode()
        require(forward.count(prior) == 1, "one complete forward edit")
        forward = forward.replace(prior, following, 1)
    require(forward == observing, "complete driver forward equality")
    inverse = observing
    for edit in reversed(D["exact_literal_edits"]):
        prior, following = edit["before"].encode(), edit["after"].encode()
        require(inverse.count(following) == 1, "one complete inverse edit")
        inverse = inverse.replace(following, prior, 1)
    require(inverse == original, "complete driver inverse equality")
    return D


def before_cold(Q, parent_output):
    require(tuple(Q.STAGES) == ("cold-a", "cold-b"), "original two cold labels")
    for label in Q.STAGES:
        require(not (parent_output / label).exists()
                and not (parent_output / label).is_symlink(),
                "admission must precede either fresh cold directory")
        require(not (parent_output / "processes" / label).exists()
                and not (parent_output / "processes" / label).is_symlink()
                and not any((parent_output / "processes").glob(label + ".*")),
                "admission must precede original cold receipts and streams")


def original_source(repository, Q, old, I, parent_output):
    P, custody = old[2], old[11]
    state = Q.source_state(*old[:13], parent_output, *old[13:])
    require(P.same(state["source82"], I["source82_before"])
            and P.same(state["complete_merged_client14"], I["client14"])
            and state["candidate"]["external_call_sites"] == 24247
            and len(state["original_object_names"]) == 25,
            "full original SOURCE state precedes observing materialization")
    source = parent_output / "conv/source82"
    client = parent_output / "conv/client14"
    originals = whole_tree(P, custody, source, I["source82_before"])
    clients = whole_tree(P, custody, client, I["client14"])
    return state, source, client, originals, clients


def calculate(repository, Q, old, I, input_fact, parent_output, output):
    P, R, custody = old[2], old[5], old[11]
    parent_output, output = paths(P, repository, old[1], parent_output, output)
    projection = projection_contract(repository, P, custody, old, I)
    state, original_root, client_root, originals, clients = original_source(
        repository, Q, old, I, parent_output)
    require(P.inventory(output) in
            [sorted("source82/" + n for n in I["source82_after"]),
             sorted(["source82/" + n for n in I["source82_after"]] + [REPORT])],
            "only complete source82 and optional saved admission")
    source = output / "source82"
    observing = whole_tree(P, custody, source, I["source82_after"])
    D = driver_contract(repository, P, custody, originals[BUILDER], observing[BUILDER])
    require(all(observing[n] == originals[n] for n in originals if n != BUILDER),
            "all81 other complete source files unchanged")
    A = old[14][3][3][1]
    custody.read(Path(A.__file__).resolve(strict=True), FIXED["adamw_helpers"])
    B0 = module(originals[BUILDER], original_root / BUILDER, "original_physical_builder")
    B1 = module(observing[BUILDER], source / BUILDER, "observing_physical_builder")
    require(B0.ROOT == original_root and B1.ROOT == source
            and P.same(B0.LIMITS, I["original14_limits"])
            and P.same(B1.LIMITS, I["original14_limits"])
            and B0.COMPILER == B1.COMPILER == I["compiler"]["sha256"]
            and B0.LINKER == B1.LINKER == I["linker"]["sha256"]
            and B0.INSPECTOR == B1.INSPECTOR == FIXED["stack_inspector"]["sha256"],
            "physical builder ROOT, tools, inspector and all14 limits unchanged")
    inspector = custody.read(repository / FIXED["stack_inspector"]["path"],
                             FIXED["stack_inspector"])
    require(originals[INSPECTOR] == observing[INSPECTOR] == inspector
            and B1.ROOT / INSPECTOR == source / INSPECTOR,
            "complete inspector exists at the actual observing builder ROOT")
    raw0, units0, summary0, external0 = A.check_sources(B0, R, original_root, originals)
    raw1, units1, summary1, external1 = A.check_sources(B1, R, source, observing)
    require(raw0 == raw1 == observing[RUNTIME] and P.same(summary0, summary1)
            and len(units0) == len(units1) == 64 and P.same(units0, units1)
            and summary1["functions"] == summary1["complete_core_bodies_matched"] == 4396
            and summary1["blocks"] == 44831 and summary1["instructions"] == 208993
            and summary1["units_planned"] == 64 and external0 == external1 == 24247,
            "both complete physical SOURCE gates and all unit bodies agree")
    manifest = P.decode(observing[MANIFEST])
    require(len(manifest["units"]) == 64, "all64 physical manifest records")
    unit_facts = [dict(unit=unit, source=I["source82_after"][SOURCE + unit["path"]])
                  for unit, _, _ in units1]
    selected = {str(repository / p["path"]) for p in I["files"]}
    selected.add(input_fact["path"])
    selected.update(str(original_root / n) for n in originals)
    selected.update(str(source / n) for n in observing)
    selected.update(str(client_root / n) for n in clients)
    custody.stable()
    facts = {path: custody.files[path] for path in sorted(selected)}
    return dict(
        schema="heptatorch.main64-object-layout.source-admission.v1",
        status="PASS_COMPLETE_OBSERVING_BUILDER_SOURCE_ONLY",
        profile=PROFILE, build_driver_variant=VARIANT,
        program=I["program"], input_fact=input_fact,
        original_source_state=state,
        original_source_root=str(original_root), observing_source_root=str(source),
        original_client_root=str(client_root), source82_before=I["source82_before"],
        source82_after=I["source82_after"], whole_client14=I["client14"],
        source82_changed=[BUILDER], source82_unchanged=81,
        original14_limits=I["original14_limits"],
        compiler=I["compiler"], linker=I["linker"],
        retained_commit=I["retained_commit"], retained_tree=I["retained_tree"],
        retained_files=I["retained_files"],
        projection=FIXED["projection"], complete_driver_derivation=D,
        inspector=dict(path=str(source / INSPECTOR), identity=identity(inspector)),
        source_checks=dict(summary=summary1, external_calls=external1,
                           units=unit_facts, both_physical_SOURCE_gates=True,
                           whole_runtime_equal=True, all64_unit_bodies_equal=True),
        original_object_names=state["original_object_names"],
        original_before_cold_contract=dict(
            stages=list(Q.STAGES), parent_scope=str(parent_output),
            guarded_in_run_before_and_after_materialization=True,
            guarded_immediately_before_exclusive_admission_write=True,
            later_read_reasserts_cold_absence=False,
            future_caller_must_complete_run_then_read_before_first_cold=True),
        complete_selected_physical_facts=facts,
        source82_count=82, client14_count=14,
        source_only=True, compiler_executed=False, linker_executed=False,
        native_executed=False, Torch_executed=False,
        numerical_qualification=False, compatibility_qualification=False,
        qualification_transferred=False, original_Q_modified=False)


def run_source(repository, Q, old, I, input_fact, parent_output, output):
    P, custody = old[2], old[11]
    parent_output, output = paths(P, repository, old[1], parent_output, output)
    before_cold(Q, parent_output)
    require(not output.exists() and not output.is_symlink(), "fresh observing output")
    original_source(repository, Q, old, I, parent_output)
    output.mkdir(mode=0o700)
    try:
        source = output / "source82"
        for name, pin in sorted(I["source82_before"].items()):
            raw = custody.read(parent_output / "conv/source82" / name, pin, 64 << 20)
            if name == BUILDER:
                raw = custody.read(repository / FIXED["builder_after"]["path"],
                                   FIXED["builder_after"])
            P.put(P.relative(source, name), raw)
        value = calculate(repository, Q, old, I, input_fact, parent_output, output)
        before_cold(Q, parent_output)
        P.put(output / REPORT, P.encode(value))
        return read_source(repository, Q, old, I, input_fact, parent_output, output)
    except BaseException as exc:
        try:
            failure = dict(
                schema="heptatorch.main64-object-layout.source-binding.failure.v1",
                status="FAIL_COMPLETE_SOURCE_ADMISSION",
                exception_type=type(exc).__name__, message=str(exc),
                compiler_or_linker_started_by_this_component=False,
                original_link_exit_or_streams_substituted=False)
            if not (output / "FAILURE.json").exists():
                P.put(output / "FAILURE.json", P.encode(failure))
        except BaseException:
            pass
        raise


def read_source(repository, Q, old, I, input_fact, parent_output, output):
    P, custody = old[2], old[11]
    parent_output, output = paths(P, repository, old[1], parent_output, output)
    saved = custody.read(output / REPORT, limit=64 << 20)
    value = P.decode(saved)
    complete = calculate(repository, Q, old, I, input_fact, parent_output, output)
    require(P.same(value, complete) and saved == P.encode(complete),
            "independent complete observing SOURCE admission byte/value readback")
    return dict(
        status="PASS_COMPLETE_STOPPED_OBSERVING_BUILDER_SOURCE_READBACK",
        profile=PROFILE, build_driver_variant=VARIANT,
        report=dict(fact=custody.files[str(output / REPORT)], value=value),
        source_root=str(output / "source82"),
        source82=I["source82_after"], client_root=str(parent_output / "conv/client14"),
        whole_client14=I["client14"], original_source_state=value["original_source_state"],
        original_object_names=value["original_object_names"],
        source_only=True, compiler_executed=False, linker_executed=False,
        native_executed=False, Torch_executed=False,
        numerical_qualification=False, compatibility_qualification=False,
        qualification_transferred=False, original_Q_modified=False)
