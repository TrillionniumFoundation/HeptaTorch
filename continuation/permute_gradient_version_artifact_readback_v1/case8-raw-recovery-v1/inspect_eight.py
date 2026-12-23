#!/usr/bin/env python3
"""Exact eight original Version16 case bodies, with both prior read budgets charged.

This local SOURCE/inspection program has no HTTP client and never executes an
original suite, comparator, numerical runtime, or snapshot/relation projection.
The unchanged fixed reader alone performs the separately bounded artifact read.
"""
import argparse
import copy
import hashlib
import json
import os
import stat
import sys
import traceback
import types
import zlib
from pathlib import Path

FIXED = json.loads(r'''[{"path":"continuation/permute_gradient_version_artifact_readback_v1/read_original_reports.py","blob_sha":"a254e51aa880d3d8006ed30a72f6604119e09fa4","bytes":36491,"sha256":"831ba73e61edfd084570166969d611e9c61107b65465deb1a12678230c291562"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/input.json","blob_sha":"6f6c4bf342158d2ce1d09b46a3f9aff2886736eb","bytes":11234,"sha256":"803c0bbefb8df545645391a54b52ea4a11056ef91e99a77f3e4ba07ee79a7aac"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/complete-reader-derivation.json","blob_sha":"5679635241fdbbd64d590d88f48707bb4f7eb302","bytes":132358,"sha256":"5449f8f941d2ecd1ad9a06a75986cd61f4259c70d9410804dacf1081b439fb42"},{"path":"continuation/actual_collector_terminal_recovery_v1/permute-version-native-failure/884ef34cae066659713c9338044205290dd07a5c/complete-artifacts-metadata.json","blob_sha":"e1b516746852204880f002b247b86d14811f9538","bytes":1894,"sha256":"61c84f373049872737a1c94373bdc0832b2377dfdbb49af9ac378db8df9a32fa"},{"path":"continuation/private_allocation_artifact_readback_v1/read_original_allocation.py","blob_sha":"745b0e55c29beaf93d78789b65ca5af34c939682","bytes":35862,"sha256":"12f141c0805c5df3508399cfc286767c54e163b5371c683c98311a53614e41a5"},{"path":"continuation/actual_collector_terminal_recovery_v1/permute-version-native-failure/884ef34cae066659713c9338044205290dd07a5c/capture.json","blob_sha":"f068fcb6b6d86f097356b24606138ac3f9c02dda","bytes":9177,"sha256":"2e3c4996b23c0a99ee26bebda1d3220c085b8f5dce70527d474d39cbf8ecd99b"},{"path":"continuation/actual_collector_terminal_recovery_v1/permute-version-native-failure/884ef34cae066659713c9338044205290dd07a5c/capture-intent.json","blob_sha":"d5097d7c988d4cf872282afde98776dba2ed9957","bytes":54715,"sha256":"0169228b53cae9e45d06bdf42e0c35430fad0aa8235679a73e934eaab45b2fa5"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/workflow.yml","blob_sha":"43009f5e662f46e074eadc3779caf8f4220f5d20","bytes":167737,"sha256":"521a3b68792f192f63eab83ac38788059cab5fa5dcd8c104a8346bf19c84dad7"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/run_retained_permute.py","blob_sha":"367cafe00e0598b35975318056ac27196136c8f7","bytes":70801,"sha256":"d8283388ed54da7257ea67104f2da0d3bbe5c9e81cfdc795c60b855b0ee6481d"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/fixture-input.json","blob_sha":"e106f4637fd11cd7764ea7e79382c0ab1fd2a941","bytes":55276,"sha256":"e6dc32220bfeb09ebf80cbf039e2f80fcbe59d2f052aba58ec7dccb3484f57d8"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/run_native_pressure.py","blob_sha":"60a7731fa7f6deca4ad47ed29ff3fb04721b39a3","bytes":32442,"sha256":"49fed4798f5bb21524079a6f909208457ece1c9ee702e68a4181a09fb05303c5"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/compare_actual_pressure.py","blob_sha":"ca9eff2b7c2ad99481ec4146567639580b9e4b62","bytes":68431,"sha256":"95cf55c266d9b0aedc8fb5bb08ed82e1f6a7b7ff05299bfbee06914f9c1838db"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/run_reference_pressure.py","blob_sha":"4c2ed8a7f1e0fb8fdbdf72dbaba62ae735716d1f","bytes":31381,"sha256":"106bcc95ffc4a2ec949b69b10251af44dee7049a71c8012b970d5fdabfb107f6"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/run_bounded_collector.py","blob_sha":"bbc422afffad24e03587779ebfecdeb654d9ddd3","bytes":31821,"sha256":"34f6c8a105daf881de9e3ae69e2fd815a0f36d49243a977b0f2502e4d94233de"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/complete-inputs.json","blob_sha":"20aae7404edf09a1d40cb76ba019f8e677eb1f85","bytes":40974,"sha256":"ecad57419a6266dcb1a21cd4762f3710540863acd3330f85288bc4594b7c50d9"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/current_runtime_process.py","blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/check_source.py","blob_sha":"1239e328761c07edf0e68fe630c90a02e5dd0847","bytes":20369,"sha256":"362bc3992791f100e68ab3f9191da419916f9ee943c2b1bf1217333d34cd52ff"},{"path":"continuation/f64_permute_gradient_layout_v1/version-seed-alias-pressure-v1/case-plan.json","blob_sha":"6676096b2d30b1b4f7de56f9b6172a71b65986cd","bytes":15565,"sha256":"190016512d616a8ac660d83a76c1c33c889e7d6717c5c0b736bb6fed19fe51da"},{"path":"continuation/f64_permute_gradient_layout_v1/version-seed-alias-pressure-v1/suite.py","blob_sha":"de92fdd1fb3d5ebc6086ab52e97a1a22d8b81a67","bytes":26930,"sha256":"717e165aea011ce65d2dfafa7ce027443a51ffcad641197322a63bf227f8dccc"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/bounded-recovery-finding-v1/decoded-complete-diagnostic-report.json","blob_sha":"95bac70fa0a9ca33ff58c9a1372df7d06e6d82b3","bytes":136275,"sha256":"9b11e877a759626f301edfb3ae64f322db48206f0239989a2b98107197c4e2a3"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/case64-diagnostic-v1/input.json","blob_sha":"1cdda4716973ad53697210b63d11d2196382541d","bytes":31953,"sha256":"2f16e982f8d8facecbbf9aeb7cf5403929954bc5d5a1c9a56c3c8472beda31ff"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/case64-diagnostic-v1/inspect_cases.py","blob_sha":"213839aa1a76263f85a7008d202a081bea4a9f26","bytes":54383,"sha256":"28ed71d5903c3f5d2838d1d2d6f0fad075f5957a0e91381ed8ec365d6f3fadef"},{"path":"continuation/actual_collector_terminal_recovery_v1/original-version64-case-diagnostic/2a367ebf14eb422abd98c85a361aeac2c850be71/decoded-source-report.json","blob_sha":"5e8ea946badf160e4cb0caa0c7be85febf2aff3d","bytes":97154,"sha256":"b161e26abb09115c133dd3cec48ecbd78554ba481e4611f39f8bb2d844b9b85e"},{"path":"continuation/actual_collector_terminal_recovery_v1/original-version64-case-diagnostic/2a367ebf14eb422abd98c85a361aeac2c850be71/decoded-diagnostic-report.json","blob_sha":"4938911e59d4ed89ff11d53f34f33f190b17bfa8","bytes":121364,"sha256":"844cc718ee8bdc6d3aaebff09140b61cd0e630d7cb521f68605399ccea003be9"},{"path":"continuation/actual_collector_terminal_recovery_v1/original-version64-case-diagnostic/2a367ebf14eb422abd98c85a361aeac2c850be71/decoded-case-diagnostic-report.json","blob_sha":"78fcf3892e88069213c1f503bb4a155df3d28ae0","bytes":491914,"sha256":"b9dae2f32ade7fea04293ab23c773b70139fe232d2d79c35314d9dde2b8d16c8"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/case64-diagnostic-v1/READY-source-first.json","blob_sha":"57fa04beae86e9407a9a987040e6c4c4a1ad10ed","bytes":16404,"sha256":"8f254d6564d1ac9a2d2fd0ef88a931eeb19ade6cf5ed174fde1eb8d41921016e"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/case64-diagnostic-v1/derivation-source.json","blob_sha":"71923df286433e4299534aa588dbb4aed7407947","bytes":257169,"sha256":"b6b07755115357d9267a48ce565c36ca3734caa2b22c646fdd85cb99ba410915"},{"path":".github/workflows/hia-permute-version-original64-case-diagnostic.yml","blob_sha":"df275724e1b1ee5b2d92443e73f3a0fd3104dabe","bytes":11452,"sha256":"dd6e853681acf4a5558800fab4fc62d39bd3b21a74ed4e7c016984e0b3c794f6"},{"path":"continuation/permute_gradient_version_artifact_readback_v1/case8-raw-recovery-v1/input.json","blob_sha":"029fae8ac8f90aac07af15e2c88dda0623890ecd","bytes":11423,"sha256":"c4816715e3f9680d8c5481d56de542d6f30c375fe5fc796ee5063fe1d045ef1c"}]''')
ROLES = json.loads(r'''{"input":{"path":"continuation/permute_gradient_version_artifact_readback_v1/case8-raw-recovery-v1/input.json","blob_sha":"029fae8ac8f90aac07af15e2c88dda0623890ecd","bytes":11423,"sha256":"c4816715e3f9680d8c5481d56de542d6f30c375fe5fc796ee5063fe1d045ef1c"},"parent_input":{"path":"continuation/permute_gradient_version_artifact_readback_v1/input.json","blob_sha":"6f6c4bf342158d2ce1d09b46a3f9aff2886736eb","bytes":11234,"sha256":"803c0bbefb8df545645391a54b52ea4a11056ef91e99a77f3e4ba07ee79a7aac"},"parent_checker":{"path":"continuation/permute_gradient_version_artifact_readback_v1/check_source.py","blob_sha":"1239e328761c07edf0e68fe630c90a02e5dd0847","bytes":20369,"sha256":"362bc3992791f100e68ab3f9191da419916f9ee943c2b1bf1217333d34cd52ff"},"reader":{"path":"continuation/permute_gradient_version_artifact_readback_v1/read_original_reports.py","blob_sha":"a254e51aa880d3d8006ed30a72f6604119e09fa4","bytes":36491,"sha256":"831ba73e61edfd084570166969d611e9c61107b65465deb1a12678230c291562"},"prior_report":{"path":"continuation/permute_gradient_version_artifact_readback_v1/bounded-recovery-finding-v1/decoded-complete-diagnostic-report.json","blob_sha":"95bac70fa0a9ca33ff58c9a1372df7d06e6d82b3","bytes":136275,"sha256":"9b11e877a759626f301edfb3ae64f322db48206f0239989a2b98107197c4e2a3"},"original_input":{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/complete-inputs.json","blob_sha":"20aae7404edf09a1d40cb76ba019f8e677eb1f85","bytes":40974,"sha256":"ecad57419a6266dcb1a21cd4762f3710540863acd3330f85288bc4594b7c50d9"},"plan":{"path":"continuation/f64_permute_gradient_layout_v1/version-seed-alias-pressure-v1/case-plan.json","blob_sha":"6676096b2d30b1b4f7de56f9b6172a71b65986cd","bytes":15565,"sha256":"190016512d616a8ac660d83a76c1c33c889e7d6717c5c0b736bb6fed19fe51da"},"suite":{"path":"continuation/f64_permute_gradient_layout_v1/version-seed-alias-pressure-v1/suite.py","blob_sha":"de92fdd1fb3d5ebc6086ab52e97a1a22d8b81a67","bytes":26930,"sha256":"717e165aea011ce65d2dfafa7ce027443a51ffcad641197322a63bf227f8dccc"},"comparator":{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/compare_actual_pressure.py","blob_sha":"ca9eff2b7c2ad99481ec4146567639580b9e4b62","bytes":68431,"sha256":"95cf55c266d9b0aedc8fb5bb08ed82e1f6a7b7ff05299bfbee06914f9c1838db"},"native":{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/run_native_pressure.py","blob_sha":"60a7731fa7f6deca4ad47ed29ff3fb04721b39a3","bytes":32442,"sha256":"49fed4798f5bb21524079a6f909208457ece1c9ee702e68a4181a09fb05303c5"},"reference":{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/run_reference_pressure.py","blob_sha":"4c2ed8a7f1e0fb8fdbdf72dbaba62ae735716d1f","bytes":31381,"sha256":"106bcc95ffc4a2ec949b69b10251af44dee7049a71c8012b970d5fdabfb107f6"},"workflow":{"path":"continuation/permute_gradient_version_artifact_readback_v1/originals/workflow.yml","blob_sha":"43009f5e662f46e074eadc3779caf8f4220f5d20","bytes":167737,"sha256":"521a3b68792f192f63eab83ac38788059cab5fa5dcd8c104a8346bf19c84dad7"},"old64_input":{"path":"continuation/permute_gradient_version_artifact_readback_v1/case64-diagnostic-v1/input.json","blob_sha":"1cdda4716973ad53697210b63d11d2196382541d","bytes":31953,"sha256":"2f16e982f8d8facecbbf9aeb7cf5403929954bc5d5a1c9a56c3c8472beda31ff"},"old64_inspector":{"path":"continuation/permute_gradient_version_artifact_readback_v1/case64-diagnostic-v1/inspect_cases.py","blob_sha":"213839aa1a76263f85a7008d202a081bea4a9f26","bytes":54383,"sha256":"28ed71d5903c3f5d2838d1d2d6f0fad075f5957a0e91381ed8ec365d6f3fadef"},"actual64_source":{"path":"continuation/actual_collector_terminal_recovery_v1/original-version64-case-diagnostic/2a367ebf14eb422abd98c85a361aeac2c850be71/decoded-source-report.json","blob_sha":"5e8ea946badf160e4cb0caa0c7be85febf2aff3d","bytes":97154,"sha256":"b161e26abb09115c133dd3cec48ecbd78554ba481e4611f39f8bb2d844b9b85e"},"actual64_reader":{"path":"continuation/actual_collector_terminal_recovery_v1/original-version64-case-diagnostic/2a367ebf14eb422abd98c85a361aeac2c850be71/decoded-diagnostic-report.json","blob_sha":"4938911e59d4ed89ff11d53f34f33f190b17bfa8","bytes":121364,"sha256":"844cc718ee8bdc6d3aaebff09140b61cd0e630d7cb521f68605399ccea003be9"},"actual64_cases":{"path":"continuation/actual_collector_terminal_recovery_v1/original-version64-case-diagnostic/2a367ebf14eb422abd98c85a361aeac2c850be71/decoded-case-diagnostic-report.json","blob_sha":"78fcf3892e88069213c1f503bb4a155df3d28ae0","bytes":491914,"sha256":"b9dae2f32ade7fea04293ab23c773b70139fe232d2d79c35314d9dde2b8d16c8"},"parent_ready":{"path":"continuation/permute_gradient_version_artifact_readback_v1/case64-diagnostic-v1/READY-source-first.json","blob_sha":"57fa04beae86e9407a9a987040e6c4c4a1ad10ed","bytes":16404,"sha256":"8f254d6564d1ac9a2d2fd0ef88a931eeb19ade6cf5ed174fde1eb8d41921016e"},"old64_derivation":{"path":"continuation/permute_gradient_version_artifact_readback_v1/case64-diagnostic-v1/derivation-source.json","blob_sha":"71923df286433e4299534aa588dbb4aed7407947","bytes":257169,"sha256":"b6b07755115357d9267a48ce565c36ca3734caa2b22c646fdd85cb99ba410915"},"old64_workflow":{"path":".github/workflows/hia-permute-version-original64-case-diagnostic.yml","blob_sha":"df275724e1b1ee5b2d92443e73f3a0fd3104dabe","bytes":11452,"sha256":"dd6e853681acf4a5558800fab4fc62d39bd3b21a74ed4e7c016984e0b3c794f6"}}''')
SOURCE_CAP = 1048576
MEMBER_CAP = 16777216
STABLE = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
SMALL_FIELDS = ("name", "status", "native_numeric_qualification", "source_prediction_used_as_verdict")
SOURCE_STATUS = "PASS_EXACT_EIGHT_WHOLE_CASE_SOURCE_ONLY"
READBACK_STATUS = "COMPLETE_EXACT_EIGHT_ORIGINAL_CASE_BODIES_RETAINED"
OLD48_NAMES = ["exact-64-paths-and-prior-actual-debits","refuse-restored-total-max_selected_bytes","refuse-restored-total-max_transferred_bytes","refuse-restored-total-max_requests","refuse-missing-sixty-fourth-case","refuse-wrong-or-duplicate-original-case-path","refuse-complete-case-in-console-projection"]

def need(value, message):
    if not value:
        raise ValueError("original64 diagnostic: " + message)

def identity(raw):
    need(type(raw) is bytes, "complete bytes")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())

def pin_identity(pin):
    return {key: pin[key] for key in ("bytes", "sha256", "blob_sha")}

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")

def decode(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "no duplicate JSON key " + key)
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))

def whole(path, bound=SOURCE_CAP, expected=None):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path, "canonical regular input " + str(path))
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and 0 <= before.st_size <= bound, "complete regular single-link bounded input")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(tuple(getattr(before, key) for key in STABLE) ==
             tuple(getattr(opened, key) for key in STABLE), "same physical file before complete read")
        raw = stream.read(bound + 1)
        need(len(raw) == before.st_size and stream.read(1) == b"", "complete file through EOF")
        after_fd = os.fstat(stream.fileno())
    after = path.lstat()
    need(all(tuple(getattr(before, key) for key in STABLE) ==
             tuple(getattr(item, key) for key in STABLE) for item in (after_fd, after)),
         "same complete physical file after read")
    fact = identity(raw)
    if expected is not None:
        need(fact == pin_identity(expected), "whole three-identity match")
    return raw, dict(path=str(path), identity=fact,
                     physical={key: getattr(after, key) for key in STABLE},
                     complete_EOF=True)

def save(path, value, bound=MEMBER_CAP):
    raw = value if type(value) is bytes else encode(value)
    need(len(raw) <= bound, "whole derived output fits explicit bound before write")
    path = Path(path).absolute()
    path.parent.mkdir(parents=True, exist_ok=True)
    need(path.parent.resolve(strict=True) == path.parent and not path.exists(),
         "fresh canonical complete output")
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "whole output written")
        stream.flush()
        os.fsync(stream.fileno())
    checked, fact = whole(path, bound, identity(raw))
    need(checked == raw, "whole output readback")
    return fact

def integer(value, message, maximum=None):
    need(type(value) is int and value >= 0
         and (maximum is None or value <= maximum), message)
    return value

def load_module(root, pin, body, name):
    value = types.ModuleType(name)
    value.__file__ = str(root / pin["path"])
    exec(compile(body, value.__file__, "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value

def error_record(error):
    return dict(module=type(error).__module__, type=type(error).__qualname__,
                message=str(error), representation=repr(error),
                traceback="".join(traceback.format_exception(type(error), error, error.__traceback__)),
                notes=list(getattr(error, "__notes__", ())))

def load_context(root, self_sha256):
    program_raw, program_fact = whole(Path(__file__), SOURCE_CAP)
    need(program_fact["identity"]["sha256"] == self_sha256,
         "whole caller-bound exact-eight SOURCE/inspection program")
    compile(program_raw, str(Path(__file__)), "exec", dont_inherit=True, optimize=0)
    bodies, facts, compiled = {}, [], [dict(path=str(Path(__file__)), identity=identity(program_raw))]
    for pin in FIXED:
        raw, fact = whole(root/pin["path"], SOURCE_CAP, pin)
        bodies[pin["path"]] = raw
        facts.append(dict(pin=pin, fact=fact))
        if pin["path"].endswith(".py"):
            compile(raw, str(root/pin["path"]), "exec", dont_inherit=True, optimize=0)
            compiled.append(pin)
    need(len(FIXED) == 29 and len(compiled) == 12, "complete exact-eight fixed/Python census")
    parent = load_module(root, ROLES["old64_inspector"], bodies[ROLES["old64_inspector"]["path"]],
                         "unchanged_original64_source_and_ledger_verifier")
    need(parent.FIXED == FIXED[:21], "complete unchanged original64 fixed inputs")
    parent_context = parent.load_context(root, ROLES["old64_inspector"]["sha256"])
    need(all(parent_context["bodies"][pin["path"]] == bodies[pin["path"]]
             for pin in parent.FIXED), "same whole original64 source input bytes")
    need(parent_context["program"]["identity"] == pin_identity(ROLES["old64_inspector"]),
         "same original64 executing source program")
    return dict(root=root, program=program_fact, bodies=bodies, facts=facts, compiled=compiled,
                parent=parent, parent_context=parent_context, reader=parent_context["reader"],
                config=decode(bodies[ROLES["input"]["path"]]))


def check_original48(context, value):
    parent = context["parent"]
    need(value["schema"] == "heptatorch.permute-version.original64-case-diagnostic.v1"
         and value["mode"] == "source" and value["status"] == parent.SOURCE_STATUS
         and value["primary_present"] is False and value["complete_primary_error"] is None
         and value["complete_retention_errors"] == [],
         "complete successful original48 SOURCE result")
    need(value["program"]["identity"] == pin_identity(ROLES["old64_inspector"])
         and value["fixed_inputs"] == parent.FIXED
         and value["configuration"] == parent.verify_configuration(context["parent_context"]),
         "complete original48 program, fixed inputs, and original64 configuration")
    need(value["actual_CPython"] is True and value["all_complete_source_inputs_unchanged"] is True
         and all(value[key] is False for key in (
             "actual_HTTP", "actual_native", "actual_Torch",
             "complete_original_comparator_replayed", "NativeEvidence_Owner_CAS_replayed",
             "original_suite_rerun", "original_case_functions_modified",
             "original_54_comparator_modified", "numerical_tolerance_changed",
             "source_prediction_used_as_verdict", "full_original_qualification_revalidated",
             "canonical_contract_admission", "full_PyTorch_qualification"))
         and value["original_failure_status_unchanged"] is True
         and value["prior_25_selector_readback_status"] == "FAIL_RECOVERY",
         "original48 SOURCE-only scope and old failure preserved")
    need(value["original_target_controls"] == 19 and value["original_metadata_controls"] == 10
         and value["original_range_controls"] == 12 and value["new_binding_controls"] == 7
         and value["complete_control_count"] == 48
         and value["actual_original_pure_projection_calls"] == 0,
         "all original48 actual SOURCE controls with zero projections")
    controls = value["controls"]
    need([row["name"] for row in controls] == OLD48_NAMES
         and [row["status"] for row in controls] == ["PASS"] + ["PASS_REFUSAL"]*6,
         "all original seven live configuration controls")
    need(len(value["compiled_python"]) == 11
         and value["compiled_python"][0]["identity"] == pin_identity(ROLES["old64_inspector"])
         and value["compiled_python"][1:] ==
             [pin for pin in parent.FIXED if pin["path"].endswith(".py")],
         "all eleven whole original Python compilations")
    facts = value["complete_fixed_physical_inputs"]
    need([row["pin"] for row in facts] == parent.FIXED
         and all(row["fact"]["complete_EOF"] is True
                 and row["fact"]["identity"] == pin_identity(row["pin"]) for row in facts),
         "complete original48 fixed physical identity roster")
    old = value["complete_parent_SOURCE"]["value"]
    need(old["schema"] == "heptatorch.permute-gradient-version-readback.SOURCE.v1"
         and old["status"] == "PASS_EXACT_PERMUTE_VERSION_READBACK_SOURCE_ONLY"
         and old["actual_CPython"] is True and old["actual_HTTP"] is False
         and old["actual_native"] is False and old["actual_Torch"] is False
         and old["error"] is None and old["whole_forward_inverse"] is True
         and old["all_source_inputs_unchanged"] is True
         and old["whole_source_input_count"] == 16
         and old["complete_source_inputs"] == parent.FIXED[:16],
         "complete original target/metadata SOURCE and reader derivation")
    need(old["exact_target_controls"] == 19 and old["actual_metadata_source_controls"] == 10
         and old["complete_control_count"] == len(old["controls"]) == 29
         and all(row["status"] in ("PASS", "PASS_REFUSAL") for row in old["controls"]),
         "all original nineteen target and ten metadata controls")
    controls = old["complete_original_range_Zip32_Zip64_CRC_and_failed_fetch_controls"]
    need(old["original_range_controls"] == 12 and controls["status"] == "PASS"
         and controls["actual_HTTP"] is False and controls["actual_native"] is False
         and len(controls["checks"]) == 12
         and sum(row["status"] == "PASS" for row in controls["checks"]) == 5
         and sum(row["status"] == "REJECTED" for row in controls["checks"]) == 7,
         "all original twelve RangeFile/ZIP32/ZIP64/CRC/failed-read controls")
    return True


def verify_history(context, source_value=None, reader_value=None, case_value=None):
    parent, pc = context["parent"], context["parent_context"]
    original_configuration = parent.verify_configuration(pc)
    s = decode(context["bodies"][ROLES["actual64_source"]["path"]]) if source_value is None else source_value
    d = decode(context["bodies"][ROLES["actual64_reader"]["path"]]) if reader_value is None else reader_value
    c = decode(context["bodies"][ROLES["actual64_cases"]["path"]]) if case_value is None else case_value
    check_original48(context, s)
    need(c["schema"] == "heptatorch.permute-version.original64-case-diagnostic.v1"
         and c["mode"] == "project" and c["status"] == parent.PROJECT_STATUS
         and c["primary_present"] is False and c["complete_primary_error"] is None
         and c["complete_retention_errors"] == []
         and c["all_complete_source_inputs_unchanged"] is True
         and c["all_original_case_files_unchanged"] is True,
         "actual complete original64 diagnostic, without changing its limited scope")
    need(c["program"]["identity"] == pin_identity(ROLES["old64_inspector"])
         and c["fixed_inputs"] == parent.FIXED
         and c["configuration"] == original_configuration
         and c["complete_new_SOURCE"]["fact"]["identity"] == pin_identity(ROLES["actual64_source"])
         and c["complete_new_SOURCE"]["value"] == s,
         "entire actual original64 SOURCE object and complete identity join")
    need(c["complete_recovery_report"]["fact"]["identity"] == pin_identity(ROLES["actual64_reader"])
         and c["complete_recovery_report"]["value"] == d,
         "entire actual original64 reader object and complete identity join")
    need(c["actual_CPython"] is True
         and all(c[key] is False for key in (
             "actual_HTTP", "actual_native", "actual_Torch",
             "complete_original_comparator_replayed", "NativeEvidence_Owner_CAS_replayed",
             "original_suite_rerun", "original_case_functions_modified",
             "original_54_comparator_modified", "numerical_tolerance_changed",
             "source_prediction_used_as_verdict", "full_original_qualification_revalidated",
             "canonical_contract_admission", "full_PyTorch_qualification"))
         and c["original_failure_status_unchanged"] is True
         and c["prior_25_selector_readback_status"] == "FAIL_RECOVERY",
         "actual original64 report is a limited diagnostic, not numerical qualification")
    need(d["schema"] == "heptatorch.permute-gradient-version-original-artifact-readback.v1"
         and d["status"] == "PASS_REQUIRED_ORIGINAL_MEMBERS_RECOVERED" and d["error"] is None
         and d["missing_requested_roles"] == [] and d["unread_requested_roles"] == []
         and d["actual_native_executed"] is False and d["actual_Torch"] is False
         and d["original_native_reexecuted"] is False and d["original_qualification_granted"] is False
         and d["original_archive_complete_digest_verified"] is False
         and d["archive_declared_digest"] == pc["config"]["original_artifact_declared_digest"],
         "complete actual original64 bounded reader result")
    need(d["input"]["path"] == "complete-input.json"
         and pin_identity(d["input"]) == pin_identity(ROLES["old64_input"]),
         "complete actual original64 reader input identity")
    first_http = original_configuration["prior_complete_HTTP_ledger"]
    first_selected = original_configuration["prior_selected_ledger"]
    second_http = parent.verify_http_ledger(d, pc["config"]["limits"])
    second_selected = parent.verify_selected_ledger(d, pc["config"])
    need(second_http["HTTP_attempt_count"] == 10
         and second_http["reserved_HTTP_response_read_bytes"] == 9792760
         and second_selected == dict(attempted_selected_bytes=1309482,
                                     complete_selected_bytes=1309482, complete_member_count=64),
         "complete actual second-stage attempts and all64 selected reads")
    consumed = dict(
        HTTP_attempt_count=first_http["HTTP_attempt_count"]+second_http["HTTP_attempt_count"],
        reserved_HTTP_response_read_bytes=first_http["reserved_HTTP_response_read_bytes"]+
            second_http["reserved_HTTP_response_read_bytes"],
        attempted_selected_bytes=first_selected["attempted_selected_bytes"]+
            second_selected["attempted_selected_bytes"])
    need(consumed == dict(HTTP_attempt_count=24, reserved_HTTP_response_read_bytes=33031969,
                          attempted_selected_bytes=11709072),
         "both complete historical stages are charged exactly once")
    prior = dict(HTTP_attempt_count=first_http["HTTP_attempt_count"],
                 reserved_HTTP_response_read_bytes=first_http["reserved_HTTP_response_read_bytes"],
                 attempted_selected_bytes=first_selected["attempted_selected_bytes"])
    total_limits = pc["parent_input"]["limits"]
    expected_budget = dict(prior=prior, new_HTTP=second_http, new_selected=second_selected,
                           combined=consumed, original_limits=total_limits)
    need(c["combined_actual_budgets"] == expected_budget,
         "entire actual two-stage budget agrees with independently rebuilt ledgers")
    remaining = copy.deepcopy(total_limits)
    remaining["max_requests"] -= consumed["HTTP_attempt_count"]
    remaining["max_transferred_bytes"] -= consumed["reserved_HTTP_response_read_bytes"]
    remaining["max_selected_bytes"] -= consumed["attempted_selected_bytes"]
    need(remaining["max_requests"] == 232
         and remaining["max_transferred_bytes"] == 101185759
         and remaining["max_selected_bytes"] == 55399792
         and remaining["max_member_bytes"] == MEMBER_CAP,
         "remaining original attempt/HTTP/selected budgets and unchanged member cap")
    names = pc["construction"]["expected_case_names"]
    need(names[7] == "seed_equals_leaf_identity" and names[13] == "scalar_seed_equals_leaf",
         "two exact original case ordinals")
    pairs = c["snapshot_relation_pairs"]
    unequal = [row for row in pairs if row["equal_within_snapshot_relation_scope"] is False]
    expected_pairs = [
        dict(kind="cross-backend", ordinal=index, name=names[index],
             left="native/"+side, right="reference/"+side)
        for side in ("a", "b") for index in (7, 13)]
    need(len(pairs) == 64 and c["complete_original_case_count"] == 64
         and c["exact_pure_snapshot_relation_pair_count"] == 64
         and c["unequal_snapshot_relation_pairs"] == len(unequal) == 4
         and [{key:row[key] for key in ("kind", "ordinal", "name", "left", "right")}
              for row in unequal] == expected_pairs,
         "exact four already-observed unequal snapshot/relation pairs, not a new comparison")
    originals, members, selectors = c["whole_case_readbacks"], d["members"], pc["config"]["selectors"]
    need(len(originals) == len(members) == len(selectors) == 64,
         "complete historical64 source/reader/case census")
    targets = []
    for number, (record, member, selector) in enumerate(zip(originals, members, selectors)):
        backend = "native" if number < 32 else "reference"
        side = "a" if (number//16)%2 == 0 else "b"
        ordinal = number%16
        need(record["role"] == member["role"] == selector["role"]
             and record["backend"] == backend and record["side"] == side
             and record["ordinal"] == ordinal and record["name"] == names[ordinal]
             and record["original_archive_path"] == member["archive_path"] == selector["suffix"]
             and member["requested_suffix"] == selector["suffix"]
             and record["whole_zip_crc32_verified"] is True
             and record["projection_status"] == "COMPLETE_ORIGINAL_PURE_PROJECTION",
             "all historical case roles, names, and exact archive paths")
        need(record["complete_original_case"]["complete_EOF"] is True
             and record["complete_original_case"]["identity"] == pin_identity(member["retained"])
             and member["retained"]["path"] == selector["role"]+".json"
             and member["retained"]["bytes"] == member["original_bytes"]
             and member["status"] == "COMPLETE_ORIGINAL_MEMBER"
             and member["present"] is True and member["encrypted"] is False
             and member["is_directory"] is False and member["complete_member_read"] is True
             and member["attempted_member_read"] is True
             and member["compression_method"] in (0, 8),
             "all historical complete case identities and original ZIP metadata")
        integer(member["zip_crc32"], "complete original ZIP CRC", maximum=0xffffffff)
        integer(member["header_offset"], "complete original ZIP local-header offset",
                maximum=pc["config"]["original_artifact_bytes"]-1)
        if ordinal in (7, 13):
            targets.append(dict(role=selector["role"], backend=backend, side=side, ordinal=ordinal,
                name=names[ordinal], archive_path=member["archive_path"],
                identity=pin_identity(member["retained"]),
                zip_crc32=member["zip_crc32"], original_bytes=member["original_bytes"],
                compressed_bytes=member["compressed_bytes"], compression_method=member["compression_method"],
                header_offset=member["header_offset"]))
    need(len(targets) == 8 and sum(row["identity"]["bytes"] for row in targets) == 118770,
         "eight entire original bodies and their actual recorded total bytes")
    stages = [
        dict(ordinal=1, status="FAIL_RECOVERY", report=ROLES["prior_report"],
             HTTP=first_http, selected=first_selected),
        dict(ordinal=2, status="PASS_REQUIRED_ORIGINAL_MEMBERS_RECOVERED",
             report=ROLES["actual64_reader"], HTTP=second_http, selected=second_selected)]
    return dict(targets=targets, historical_stages=stages, actual_consumed=consumed,
                original_total_limits=total_limits, remaining_limits=remaining,
                exact_original64_configuration=original_configuration,
                complete_original64_source=ROLES["actual64_source"],
                complete_original64_reader=ROLES["actual64_reader"],
                complete_original64_cases=ROLES["actual64_cases"],
                historical_snapshot_relation_unequal_pair_count=4,
                historical_projection_scope_is_not_numerical_qualification=True)


def verify_configuration(context, candidate=None, history=None):
    config = context["config"] if candidate is None else candidate
    history = verify_history(context) if history is None else history
    parent_config = context["parent_context"]["config"]
    context["reader"].admit_original(config)
    need(set(config) == set(parent_config), "closed independent exact-eight input fields")
    need(config["schema"] == "heptatorch.permute-version.original8-whole-case-input.v1",
         "dedicated exact-eight input, without changing original64 admission")
    altered = {"schema", "limits", "selectors", "required_roles", "scope", "budget_debit"}
    for key in set(parent_config) - altered:
        need(type(config[key]) is type(parent_config[key]) and config[key] == parent_config[key],
             "unchanged entire original target/reader/input field " + key)
    need(config["limits"] == history["remaining_limits"],
         "both historical stage debits and every other original limit unchanged")
    roles = [row["role"] for row in history["targets"]]
    selectors = [row for row in parent_config["selectors"] if row["role"] in roles]
    need(len(selectors) == len(set(roles)) == 8 and config["selectors"] == selectors,
         "exact eight ordered selectors are the whole original64 subset")
    need(config["required_roles"] == roles,
         "all eight original bodies required, with no projected replacement")
    expected_scope = json.loads(r'''{"read_only_original_run":true,"original_job_log_not_refetched":true,"whole_original_archive_download":false,"whole_original_archive_digest_verified":false,"no_native_or_Torch_reexecution":true,"no_comparator_or_projection_reexecution":true,"no_original_status_reclassification":true,"canonical_contract_admission":false,"per_member_limit_unchanged":true,"remaining_global_limits_deduct_both_prior_actual_stages":true,"all_8_whole_case_files_required":true,"complete_backward_operations_bytes_retained":true,"no_large_report_summary_substitution":true,"NativeEvidence_Owner_CAS_replay_performed":false,"full_original_qualification_revalidated":false,"three_independent_reader_invocations":true,"same_RangeFile_across_jobs_claimed":false}''')
    need(config["scope"] == expected_scope, "exact raw-only scope and three independent reader invocations")
    debit = dict(
        complete_first_readback=ROLES["prior_report"],
        complete_second_readback=ROLES["actual64_reader"],
        complete_original64_SOURCE=ROLES["actual64_source"],
        complete_original64_case_diagnostic=ROLES["actual64_cases"],
        historical_stages=history["historical_stages"],
        original_total_limits=history["original_total_limits"],
        actual_consumed=history["actual_consumed"],
        remaining_limits=history["remaining_limits"],
        prior_25_selector_failure_unchanged=True, original_step51_failure_unchanged=True,
        stages_are_independent_RangeFile_invocations=True, failed_attempt_reservations_included=True)
    need(config["budget_debit"] == debit,
         "complete exact first and second historical ledgers and actual remaining budget")
    inverse = copy.deepcopy(config)
    for key in altered:
        inverse[key] = copy.deepcopy(parent_config[key])
    canonical = lambda value: (json.dumps(value, indent=2, allow_nan=False)+"\n").encode("utf-8")
    need(inverse == parent_config
         and canonical(inverse) == context["bodies"][ROLES["old64_input"]["path"]]
         and canonical(config) == context["bodies"][ROLES["input"]["path"]],
         "whole original64 input inverse and complete exact-eight input bytes")
    return dict(exact_case_count=8, required_case_count=8,
                expected_complete_original_bytes=sum(row["identity"]["bytes"] for row in history["targets"]),
                complete_expected_members=history["targets"],
                historical_stages=history["historical_stages"],
                actual_consumed=history["actual_consumed"],
                original_total_limits=history["original_total_limits"],
                remaining_limits=history["remaining_limits"],
                original64_reader_unchanged=ROLES["reader"],
                original64_inspector_unchanged=ROLES["old64_inspector"],
                complete_old_input_inverse=True, independent_exact_eight_entry=True,
                old_25_selector_failure_unchanged=True, original_step51_failure_unchanged=True,
                no_single_RangeFile_across_jobs_claimed=True)


def fresh_original_sources(context, args):
    parent = context["parent"]
    first = parent.verify_parent_source(args.parent_source)
    raw, fact = whole(args.parent64_source, SOURCE_CAP)
    value = decode(raw)
    check_original48(context, value)
    need(value["complete_parent_SOURCE"]["fact"] == first["fact"]
         and value["complete_parent_SOURCE"]["value"] == first["value"],
         "fresh unchanged original48 SOURCE joins the same complete original29-plus12 SOURCE")
    context["retention"].extend([
        (Path(first["fact"]["path"]), SOURCE_CAP, first["fact"]),
        (Path(fact["path"]), SOURCE_CAP, fact)])
    return dict(fact=fact, value=value, complete_original_parent_fact=first["fact"])


def whole_case_bytes(path, expected):
    raw, fact = whole(path, MEMBER_CAP, expected["identity"])
    need(len(raw) == expected["original_bytes"], "whole original case byte count")
    need((zlib.crc32(raw) & 0xffffffff) == expected["zip_crc32"],
         "independent whole original case ZIP CRC")
    return raw, fact


def source(context, args, report):
    history = verify_history(context)
    report["configuration"] = verify_configuration(context, history=history)
    report["complete_original64_SOURCE"] = fresh_original_sources(context, args)
    config = context["config"]
    controls = [dict(name="all-eight-whole-identities-and-both-actual-budget-stages", status="PASS")]

    def refuse(name, function, expected_message):
        try:
            function()
        except ValueError as error:
            need(expected_message in str(error), "specific live exact-eight control guard: "+name)
            controls.append(dict(name=name, status="PASS_REFUSAL", complete_error=error_record(error)))
        else:
            raise AssertionError("changed exact-eight source contract accepted: "+name)

    for prefix, limits in (
            ("restored-original-total-", history["original_total_limits"]),
            ("forgot-second-stage-", context["parent_context"]["config"]["limits"])):
        for key in ("max_requests", "max_transferred_bytes", "max_selected_bytes"):
            changed = copy.deepcopy(config)
            changed["limits"][key] = limits[key]
            refuse(prefix+key,
                   lambda changed=changed: verify_configuration(context, changed, history),
                   "both historical stage debits")
    changed = copy.deepcopy(config)
    changed["selectors"].pop()
    changed["required_roles"].pop()
    refuse("missing-eighth-required-original-body",
           lambda: verify_configuration(context, changed, history), "exact eight ordered selectors")
    changed = copy.deepcopy(config)
    changed["selectors"][0]["suffix"] = changed["selectors"][1]["suffix"]
    refuse("wrong-or-duplicate-original-eight-path",
           lambda: verify_configuration(context, changed, history), "exact eight ordered selectors")
    changed = copy.deepcopy(config)
    changed["required_roles"].pop()
    refuse("optional-instead-of-required-original-body",
           lambda: verify_configuration(context, changed, history), "all eight original bodies required")
    changed = copy.deepcopy(config)
    changed["selectors"][0]["complete_json"] = True
    refuse("changed-original-small-projection-selector",
           lambda: verify_configuration(context, changed, history), "exact eight ordered selectors")
    changed = copy.deepcopy(config)
    changed["original_artifact"] = 17633356354
    refuse("same-run-sibling-unified4005-artifact",
           lambda: verify_configuration(context, changed, history), "no sibling unified4005 artifact")
    changed = copy.deepcopy(config)
    changed["budget_debit"]["historical_stages"][1]["HTTP"]["HTTP_attempt_count"] -= 1
    refuse("omitted-real-second-stage-request",
           lambda: verify_configuration(context, changed, history), "complete exact first and second historical ledgers")
    refuse("unchanged-original64-inspector-still-refuses-eight-input",
           lambda: context["parent"].verify_configuration(context["parent_context"], config),
           "dedicated diagnostic input schema")
    changed_source = decode(context["bodies"][ROLES["actual64_source"]["path"]])
    changed_source["complete_control_count"] = 47
    refuse("missing-original48-actual-SOURCE-control",
           lambda: verify_history(context, source_value=changed_source),
           "all original48 actual SOURCE controls")
    changed_cases = decode(context["bodies"][ROLES["actual64_cases"]["path"]])
    changed_cases["whole_case_readbacks"][7]["complete_original_case"]["identity"]["sha256"] = "0"*64
    refuse("historical-whole-case-identity-disagrees-with-original-reader",
           lambda: verify_history(context, case_value=changed_cases),
           "all historical complete case identities")
    need(len(controls) == 16, "sixteen exact-input/history positive and negative controls")
    out = args.output/"file-io-controls"
    out.mkdir()
    fixture_raw = encode(dict(source_file_IO_fixture=True,
                              backward_operations=[dict(source_only_marker="whole bytes remain unchanged")]))
    fact = save(out/"complete-source-fixture.json", fixture_raw)
    expected = dict(identity=identity(fixture_raw), original_bytes=len(fixture_raw),
                    zip_crc32=zlib.crc32(fixture_raw) & 0xffffffff)
    actual, reopened = whole_case_bytes(out/"complete-source-fixture.json", expected)
    need(actual == fixture_raw and reopened == fact, "actual whole-file source fixture readback")
    controls.append(dict(name="whole-file-EOF-three-identities-and-CRC", status="PASS",
                         source_file_IO_fixture_only=True, complete_fixture=fact))
    bad_crc = copy.deepcopy(expected)
    bad_crc["zip_crc32"] ^= 1
    refuse("wrong-CRC-on-complete-source-file",
           lambda: whole_case_bytes(out/"complete-source-fixture.json", bad_crc),
           "independent whole original case ZIP CRC")
    truncated = save(out/"truncated-source-fixture.json", fixture_raw[:-1])
    refuse("truncated-source-file-is-not-the-complete-original",
           lambda: whole_case_bytes(out/"truncated-source-fixture.json", expected),
           "whole three-identity match")
    need(whole(out/"complete-source-fixture.json", SOURCE_CAP)[1] == fact
         and whole(out/"truncated-source-fixture.json", SOURCE_CAP)[1] == truncated,
         "source-only test files preserved after both negative reads")
    need(len(controls) == len({row["name"] for row in controls}) == 19
         and sum(row["status"] == "PASS" for row in controls) == 2
         and sum(row["status"] == "PASS_REFUSAL" for row in controls) == 17,
         "nineteen actual independent exact-eight source controls")
    report.update(status=SOURCE_STATUS, controls=controls,
                  original_target_controls=19, original_metadata_controls=10, original_range_controls=12,
                  original64_binding_controls=7, original_complete_control_count=48,
                  new_binding_control_count=16, new_file_IO_control_count=3,
                  new_source_control_count=19, complete_control_count=67,
                  new_positive_control_count=2, new_negative_control_count=17,
                  actual_file_IO=True, actual_original_pure_projection_calls=0,
                  original64_strict_count_guard_unchanged=True)


def verify_original_metadata(context, recovery, report):
    for report_key, filename in (
            ("input", "complete-input.json"), ("controls", "source-controls.json"),
            ("original_run_metadata", "original-run.json"),
            ("original_artifact_metadata", "original-artifact.json"),
            ("original_jobs_metadata", "original-jobs.json"),
            ("original_member_index", "selection-index.json")):
        pin = report[report_key]
        need(pin["path"] == filename, "exact retained original metadata basename")
        raw, fact = whole(recovery/filename, SOURCE_CAP, pin)
        value = decode(raw)
        if report_key == "input":
            need(raw == context["bodies"][ROLES["input"]["path"]], "complete actual diagnostic input")
        elif report_key == "controls":
            need(value["status"] == "PASS" and len(value["checks"]) == 12
                 and value["actual_HTTP"] is False and value["actual_native"] is False,
                 "actual reader re-executed original twelve controls")
        elif report_key == "original_run_metadata":
            c = context["config"]
            need(value["id"] == c["original_run"] and value["head_sha"] == c["original_head"]
                 and value["run_attempt"] == 1 and value["status"] == "completed"
                 and value["conclusion"] == "failure" and value["path"] == c["original_workflow"],
                 "original failed run metadata remains exact")
        elif report_key == "original_artifact_metadata":
            c = context["config"]
            need(value["id"] == c["original_artifact"] and value["name"] == c["original_artifact_name"]
                 and value["size_in_bytes"] == c["original_artifact_bytes"]
                 and value["digest"] == c["original_artifact_declared_digest"]
                 and value["expired"] is False
                 and value["workflow_run"]["id"] == c["original_run"]
                 and value["workflow_run"]["head_sha"] == c["original_head"],
                 "exact original artifact metadata, not a whole-archive digest claim")
        elif report_key == "original_jobs_metadata":
            c = context["config"]
            need(value["total_count"] == len(value["jobs"]) == 1, "exact original job population")
            job = value["jobs"][0]
            need(job["id"] == c["original_job"] and job["run_id"] == c["original_run"]
                 and job["head_sha"] == c["original_head"] and job["run_attempt"] == 1
                 and job["status"] == "completed" and job["conclusion"] == "failure"
                 and job["name"] == "native", "exact failed original job")
            failed = [step for step in job["steps"] if step["number"] == 51]
            need(len(failed) == 1 and failed[0]["status"] == "completed"
                 and failed[0]["conclusion"] == "failure"
                 and failed[0]["name"] ==
                     "Compare all32 actual pressure pairs and both complete cold observation populations",
                 "original comparison step remains failed")
        else:
            need(value["metadata_only"] is True and value["selected_member_bytes_verified"] is False
                 and value["archive_members"] == report["archive_members"],
                 "complete original central-directory index scope")
            index = value["complete_requested_metadata"]
            rows = report["members"]
            need(len(index) == len(rows) == 8, "complete eight metadata rows")
            for selected, row in zip(index, rows):
                need(all(key in row and row[key] == item for key, item in selected.items()),
                     "complete original index row joins selected member row")
    return True

def inspect(context, args, report):
    history = verify_history(context)
    report["configuration"] = verify_configuration(context, history=history)
    originals = fresh_original_sources(context, args)
    source_raw, source_fact = whole(args.source_report, SOURCE_CAP)
    source_value = decode(source_raw)
    report["complete_exact_eight_SOURCE"] = dict(fact=source_fact, value=source_value)
    need(source_value["schema"] == "heptatorch.permute-version.original8-whole-case-readback.v1"
         and source_value["mode"] == "source" and source_value["status"] == SOURCE_STATUS
         and source_value["primary_present"] is False and source_value["complete_primary_error"] is None
         and source_value["complete_retention_errors"] == [],
         "complete actual successful exact-eight SOURCE before accepting original bodies")
    need(source_value["program"]["identity"] == context["program"]["identity"]
         and source_value["fixed_inputs"] == FIXED
         and source_value["configuration"] == report["configuration"]
         and source_value["complete_original64_SOURCE"] == originals
         and source_value["all_complete_source_inputs_unchanged"] is True
         and source_value["all_retained_physical_files_unchanged"] is True,
         "same actual program, complete fixed input graph, and fresh original48 SOURCE")
    need(source_value["actual_CPython"] is True and source_value["actual_file_IO"] is True
         and source_value["actual_HTTP"] is False and source_value["actual_native"] is False
         and source_value["actual_Torch"] is False
         and source_value["actual_original_pure_projection_calls"] == 0
         and source_value["complete_original_comparator_replayed"] is False
         and source_value["NativeEvidence_Owner_CAS_replayed"] is False
         and source_value["original64_strict_count_guard_unchanged"] is True,
         "actual exact-eight SOURCE-only scope")
    need(source_value["original_complete_control_count"] == 48
         and source_value["new_binding_control_count"] == 16
         and source_value["new_file_IO_control_count"] == 3
         and source_value["new_source_control_count"] == 19
         and source_value["complete_control_count"] == 67
         and len(source_value["controls"]) == 19
         and sum(row["status"] == "PASS" for row in source_value["controls"]) == 2
         and sum(row["status"] == "PASS_REFUSAL" for row in source_value["controls"]) == 17
         and len(source_value["compiled_python"]) == 12,
         "all complete original48 and new19 controls, with all12 Python programs compiled")
    context["retention"].append((args.source_report, SOURCE_CAP, source_fact))
    recovery = args.recovery.resolve(strict=True)
    need(recovery.is_dir() and recovery == args.recovery.absolute(), "canonical original member recovery directory")
    raw, recovery_fact = whole(recovery/"diagnostic-report.json", SOURCE_CAP)
    value = decode(raw)
    report["complete_recovery_report"] = dict(fact=recovery_fact, value=value)
    context["retention"].append((recovery/"diagnostic-report.json", SOURCE_CAP, recovery_fact))
    need(value["schema"] == "heptatorch.permute-gradient-version-original-artifact-readback.v1"
         and value["input"]["path"] == "complete-input.json"
         and pin_identity(value["input"]) == pin_identity(ROLES["input"]),
         "same complete original reader result and exact-eight input")
    # Retain and charge every available actual HTTP attempt before checking success.
    # A failed, partial, or over-budget read remains a failure; no case is reconstructed.
    parent = context["parent"]
    http = parent.verify_http_ledger(value, context["config"]["limits"])
    report["complete_current_HTTP_ledger"] = http
    combined_http = dict(
        HTTP_attempt_count=history["actual_consumed"]["HTTP_attempt_count"]+http["HTTP_attempt_count"],
        reserved_HTTP_response_read_bytes=history["actual_consumed"]["reserved_HTTP_response_read_bytes"]+
            http["reserved_HTTP_response_read_bytes"])
    report["combined_actual_HTTP_budget"] = combined_http
    need(combined_http["HTTP_attempt_count"] <= history["original_total_limits"]["max_requests"]
         and combined_http["reserved_HTTP_response_read_bytes"] <=
             history["original_total_limits"]["max_transferred_bytes"],
         "all three independent actual HTTP ledgers stay inside original global caps")
    selected = parent.verify_selected_ledger(value, context["config"])
    report["complete_current_selected_ledger"] = selected
    consumed = dict(combined_http, attempted_selected_bytes=
                    history["actual_consumed"]["attempted_selected_bytes"]+selected["attempted_selected_bytes"])
    report["combined_actual_budgets"] = dict(
        historical_stages=history["historical_stages"], current_HTTP=http, current_selected=selected,
        combined=consumed, original_total_limits=history["original_total_limits"],
        distinct_reader_invocations=3, same_RangeFile_across_jobs_claimed=False,
        failed_attempt_reservations_included=True)
    need(consumed["attempted_selected_bytes"] <= history["original_total_limits"]["max_selected_bytes"],
         "all three actual selected ledgers stay inside original global cap")
    need(value["status"] == "PASS_REQUIRED_ORIGINAL_MEMBERS_RECOVERED" and value["error"] is None
         and value["archive_declared_digest"] == context["config"]["original_artifact_declared_digest"]
         and value["missing_requested_roles"] == [] and value["unread_requested_roles"] == []
         and value["actual_native_executed"] is False and value["actual_Torch"] is False
         and value["original_native_reexecuted"] is False and value["original_qualification_granted"] is False
         and value["original_archive_complete_digest_verified"] is False,
         "all eight required whole original bodies recovered, with no numerical execution")
    need(selected == dict(attempted_selected_bytes=118770, complete_selected_bytes=118770,
                          complete_member_count=8),
         "all eight actual whole original bodies, without missing or failed selected reads")
    verify_original_metadata(context, recovery, value)
    for key in ("input", "controls", "original_run_metadata", "original_artifact_metadata",
                "original_jobs_metadata", "original_member_index"):
        pin = value[key]
        unused_raw, fact = whole(recovery/pin["path"], SOURCE_CAP, pin)
        context["retention"].append((recovery/pin["path"], SOURCE_CAP, fact))
    rows = []
    report["whole_original_case_bodies"] = rows
    for expected, member, selector in zip(history["targets"], value["members"], context["config"]["selectors"]):
        need(member["role"] == expected["role"] == selector["role"]
             and member["requested_suffix"] == member["archive_path"] == expected["archive_path"] == selector["suffix"]
             and member["retained"]["path"] == expected["role"]+".json"
             and member["status"] == "COMPLETE_ORIGINAL_MEMBER"
             and member["present"] is True and member["encrypted"] is False
             and member["is_directory"] is False and member["complete_member_read"] is True
             and member["attempted_member_read"] is True,
             "each actual exact original member, without substitute or absent-body placeholder")
        need(all(member[key] == expected[key] for key in (
                 "zip_crc32", "original_bytes", "compressed_bytes", "compression_method", "header_offset"))
             and pin_identity(member["retained"]) == expected["identity"],
             "actual original ZIP metadata and three identities equal the complete historical64 records")
        path = recovery/member["retained"]["path"]
        case_raw, case_fact = whole_case_bytes(path, expected)
        case = decode(case_raw)
        need(type(case) is dict and case["name"] == expected["name"]
             and list(case) == member["complete_top_level_keys"]
             and member["diagnostic_projection"] == {key:case[key] for key in SMALL_FIELDS if key in case}
             and "backward_operations" in case and "complete_case_plan" in case,
             "whole original case object, including its complete backward_operations")
        context["retention"].append((path, MEMBER_CAP, case_fact))
        rows.append(dict(
            role=expected["role"], backend=expected["backend"], side=expected["side"],
            ordinal=expected["ordinal"], name=expected["name"],
            original_archive_path=expected["archive_path"], complete_original_body=case_fact,
            historical_original_identity=expected["identity"], original_zip_crc32=expected["zip_crc32"],
            independent_whole_EOF_three_identity_CRC_readback=True,
            complete_top_level_keys=list(case),
            complete_backward_operations_retained_in_original_body=True,
            backward_operations_value_type=type(case["backward_operations"]).__name__,
            actual_new_comparator_or_projection_calls=0))
    need(len(rows) == 8 and sum(row["complete_original_body"]["identity"]["bytes"] for row in rows) == 118770,
         "complete eight-body final census")
    for row in rows:
        before = row["complete_original_body"]
        unused_raw, after = whole(Path(before["path"]), MEMBER_CAP, before["identity"])
        need(after == before, "same complete original case physical file after all local inspection")
    report.update(status=READBACK_STATUS, complete_original_case_count=8,
                  complete_original_case_bytes=118770, all_original_case_files_unchanged=True,
                  complete_backward_operations_bytes_preserved=True,
                  actual_original_pure_projection_calls=0,
                  actual_new_comparator_or_projection_calls=0,
                  original_artifact_reader_report_retained=True)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--self-sha256", required=True)
    parser.add_argument("--mode", choices=("source", "inspect"), required=True)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--parent64-source", type=Path, required=True)
    parser.add_argument("--source-report", type=Path)
    parser.add_argument("--recovery", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "exact isolated non-optimized CPython3.12")
    need(not os.environ.get("GH_TOKEN"), "no HTTP token in exact-eight local SOURCE/inspection process")
    root = args.repository.resolve(strict=True)
    args.output = args.output.absolute()
    need(args.output.resolve() == args.output and not args.output.exists()
         and root != args.output and root not in args.output.parents,
         "fresh canonical output outside repository")
    args.output.mkdir(parents=True)
    report = dict(
        schema="heptatorch.permute-version.original8-whole-case-readback.v1",
        mode=args.mode, status="FAIL_SOURCE" if args.mode == "source" else "FAIL_WHOLE_CASE_READBACK",
        actual_CPython=True, actual_HTTP=False, actual_native=False, actual_Torch=False,
        actual_original_pure_projection_calls=0, complete_original_comparator_replayed=False,
        NativeEvidence_Owner_CAS_replayed=False, original_suite_rerun=False,
        original_case_functions_modified=False, original_54_comparator_modified=False,
        numerical_tolerance_changed=False, source_prediction_used_as_verdict=False,
        original_failure_status_unchanged=True, prior_25_selector_readback_status="FAIL_RECOVERY",
        original64_diagnostic_scope_expanded=False, original64_inspector_modified=False,
        full_original_qualification_revalidated=False, canonical_contract_admission=False,
        full_PyTorch_qualification=False, complete_retention_errors=[],
        primary_present=False, complete_primary_error=None)
    primary, context = None, None
    try:
        context = load_context(root, args.self_sha256)
        context["retention"] = []
        report["program"] = context["program"]
        report["fixed_inputs"] = FIXED
        report["complete_fixed_physical_inputs"] = context["facts"]
        report["compiled_python"] = context["compiled"]
        if args.mode == "source":
            need(args.source_report is None and args.recovery is None, "SOURCE-only has no artifact inputs")
            source(context, args, report)
        else:
            need(args.source_report is not None and args.recovery is not None,
                 "actual exact-eight SOURCE and original reader output required")
            inspect(context, args, report)
    except BaseException as error:
        primary = error
        report["primary_present"] = True
        report["complete_primary_error"] = error_record(error)
    finally:
        if context is not None:
            try:
                for pin, before in zip(FIXED, context["facts"]):
                    raw, after = whole(root/pin["path"], SOURCE_CAP, pin)
                    need(raw == context["bodies"][pin["path"]] and after == before["fact"],
                         "same complete fixed physical source input after execution")
                unused_raw, program_after = whole(Path(__file__), SOURCE_CAP, context["program"]["identity"])
                need(program_after == context["program"], "same whole executing program physical file")
                report["all_complete_source_inputs_unchanged"] = True
                for path, cap, before in context["retention"]:
                    unused_raw, after = whole(path, cap, before["identity"])
                    need(after == before, "all retained original SOURCE/metadata/body physical files unchanged")
                report["all_retained_physical_files_unchanged"] = True
                report["complete_physical_retention_readbacks"] = len(context["retention"])
            except BaseException as error:
                report["complete_retention_errors"].append(dict(
                    stage="final-whole-physical-readback", complete_error=error_record(error)))
                if primary is None:
                    primary = error
                    report["primary_present"] = True
                    report["complete_primary_error"] = error_record(error)
                report["status"] = "FAIL_WHOLE_PHYSICAL_RETENTION"
        output = args.output/("source-report.json" if args.mode == "source" else "raw-case-readback-report.json")
        fact = save(output, report, MEMBER_CAP)
        print(json.dumps(dict(schema=report["schema"], status=report["status"], complete_report=fact,
                              complete_original_case_count=report.get("complete_original_case_count"),
                              complete_control_count=report.get("complete_control_count"),
                              actual_native=False, actual_Torch=False,
                              original_failure_status_unchanged=True), sort_keys=True), flush=True)
    if primary is not None:
        raise primary


if __name__ == "__main__":
    main()
