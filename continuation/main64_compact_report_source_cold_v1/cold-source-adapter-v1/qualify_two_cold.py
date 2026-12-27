#!/usr/bin/env python3
"""Fixed NLL public API SOURCE and observing two-cold producer.

Actual producer, batch, object and materializer identities are explicit.
The complete SOURCE4400 parent and its shared-UA parent retain separate
physical histories. Historical14 and successor14 are independently read;
only the three complete NLL client changes are admitted. All original
source, object, toolchain, stop, report and readback gates remain.
No actual SOURCE, cold-build or numerical qualification is transferred.
The five early SOURCE CLI success streams use an explicit fact-only adapter;
their original full reports and all original readback gates remain unchanged.
Retained recovery uses an explicitly bound archive custody/selected-output
provider; original5771 independent physical-file qualification is not reused.
Only the two original 600-second Batch phases use the fixed own-main-thread
sampler; their original thirteen-word inner argv and all raw streams remain.
The optional bounded sidecar never establishes SOURCE or native qualification.
"""
import argparse
import hashlib
import os
from pathlib import Path
import platform
import stat
import struct
import sys
import traceback
import types

PREFIX = "continuation/main64_compact_report_source_cold_v1/cold-source-adapter-v1/"
PROFILE = "main64-nll-public-api-source-v1"
SCHEMA = "heptatorch.main64-own-main-thread-diagnostic-two-cold.input.v1"
STATUS = "PASS_COMPLETE_FINAL_MAIN64_OBSERVING_SOURCE_AND_TWO_COLD_ONLY"
READ_STATUS = "PASS_COMPLETE_STOPPED_FINAL_MAIN64_OBSERVING_TWO_COLD_READBACK"
STAGES = ("cold-a", "cold-b")
DRIVER_VARIANT = "main64-object-layout-observation-v1"
MATERIALIZER = {"path":"continuation/main64_pure_shrink_scope_cold_v1/observing-source-v1/materialize_source.py","blob_sha":"acd9a722c2a0dda38c3586450516478457dcbf61","bytes":90046,"sha256":"3b70f0f7b5d2510488b38412f1ba3ce3991e1f2fb10bb629b126d42b7249c43f"}
MATERIALIZER_INPUT = {"path":"continuation/main64_pure_shrink_scope_cold_v1/observing-source-v1/input.json","blob_sha":"46ad4c9e23f9b9dcfbc788dd595369572a8b2699","bytes":423966,"sha256":"0c24660d56503ef8d7a8926491642f7e044da3bfec12431c8e05fe60a09082b6"}
RECOVERY_PROVIDER = {
  "program": {
    "path": "continuation/main64_recovery_archive_provider_v1/archive_recovery_provider.py",
    "blob_sha": "bae711fb242768521de0695277f61374c256ac22",
    "bytes": 31141,
    "sha256": "d3a7b9255ef7ec7675d51f243c192c317ffa8d8f9170f5e09159384a053cc47d"
  },
  "input": {
    "path": "continuation/main64_recovery_archive_provider_v1/input.json",
    "blob_sha": "5b7e6cc1e03b2994eb00f1494a07b43d7fb0f846",
    "bytes": 7643,
    "sha256": "6b1109de2e45db1f5bdff6f3386b1c4c60aaacde6614eb48cb82b887f7f18631"
  },
  "driver": {
    "path": "continuation/main64_recovery_archive_provider_v1/run_recovery.py",
    "blob_sha": "c6e3fe7a99ca50e0afe60418b36312d255dba6d1",
    "bytes": 3213,
    "sha256": "eb7899959c161bcca364fcc9d8dbdc3428c6b7d9a272261e7dea03af01181504"
  }
}
SOURCE_BATCH = {"path":"continuation/main64_pure_shrink_scope_production_v1/source-cascade-v1/batch_source.py","blob_sha":"e2e08e65c494f85a918f3eb5a34c06ee603c08ef","bytes":65002,"sha256":"f912675031abf29c2cfcf6fa622ae78e61fc47bcc505f2fe1eb54dd5a530d4e8"}
SOURCE_BATCH_INPUT = {"path":"continuation/main64_pure_shrink_scope_production_v1/source-cascade-v1/input.json","blob_sha":"dc143962b42d6fcf49799a7584576e69c8e0ed56","bytes":356123,"sha256":"6d71e4c258a62f7b7c5ded24734afd092e086f2130c43fa20b7eaedb804f02d3"}
SOURCE_BATCH_DIAGNOSTIC_PROGRAM = {"path":"continuation/main64_pure_shrink_scope_cold_v1/diagnostic-v1/sample_main_thread.py","blob_sha":"975225683aeaef30a76046e3c444749db24275a4","bytes":21910,"sha256":"56d9fbf0d4099c9c6490dfb6de7be934f169908a27c0dede904f18a47360248d"}
SOURCE_BATCH_DIAGNOSTIC_INPUT = {"path":"continuation/main64_pure_shrink_scope_cold_v1/diagnostic-v1/input.json","blob_sha":"a8e6a88deffcb2397a7e24c73ac4f5f364309a99","bytes":3370,"sha256":"b5f3130d883393478dd8426805543197d4f1988143219da976ea60338d5e981a"}
FINAL_SOURCE_PROGRAM = {"path":"continuation/main64_scalar_identity_reuse_source_v1/production-v1/apply_source.py","blob_sha":"45b36e76cef345ed04c8905a4a964c90f6cdea66","bytes":91802,"sha256":"a92db8025f7d7f6ce357e4d2bc93c352ac3d8778d61a812faf9107f1d5e10dd5"}
FINAL_SOURCE_INPUT = {"path":"continuation/main64_scalar_identity_reuse_source_v1/production-v1/input.json","blob_sha":"6196944104c0db1e2f311a50b35c4554e9de770e","bytes":387823,"sha256":"bfabb5b088f89737fe0692dfe775849ff3cd6f1d0c8519523974ac7531e283f5"}
FINAL_SOURCE_DERIVATION = {"path":"continuation/main64_scalar_identity_reuse_source_v1/production-v1/complete-source-derivation.json","blob_sha":"dde17b96083f8b7d293023cc01416534b5438363","bytes":326199,"sha256":"9d368b39c0e35514e421c6515f4367bb8bacc7a639467ee0bf9239dc0355ecd1"}
FINAL_SOURCE_READY = {"path":"continuation/main64_scalar_identity_reuse_source_v1/production-v1/READY-source.json","blob_sha":"734b28714c44ddc62e4eac8f1c1cac5aacff6f90","bytes":64577,"sha256":"e0b5b415fd03cba4eec86ebc894f0cfe08275d91b2db25b97fdf3430d032eb15"}
ORIGINAL_OBSERVING_Q = {"path":"continuation/main64_object_layout_observation_v1/cold-source-adapter-v1/qualify_two_cold.py","blob_sha":"3023d0a41ccefad0a63e095a4d5ca0b1aa2d11d7","bytes":32152,"sha256":"af7fc3b2a533f6af4878d1ef1c6afef2b9a9bb4b10d5b22e53218ef5143d3571"}
ORIGINAL_OBSERVING_INPUT = {"path":"continuation/main64_object_layout_observation_v1/cold-source-adapter-v1/input.json","blob_sha":"dce6602216b975b0682dc978911f8f1207512ecc","bytes":162504,"sha256":"938fd1337f1505a321f373ba831f8fa63cfe3c415786c3d04757333eda7b634c"}
RUN_PHASE_SECONDS = 10500
PHASE_COUNT = 16
RUN_SECONDS = 11524
READ_SECONDS = 600
CONTROLLER_SECONDS = 12424
BASE3 = {"PATH": os.defpath, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}
UTILITY = {"blob_sha":"65b261e0e5d5ca121a974bd6c77d16839705ff46","bytes":82855,"path":"continuation/integrated_root_seed_profile_v1/build.py","sha256":"487ffdbb74325a8b9d0e1085f55f3f23201a7e0102b2c73c5eb27ae9a110ff42"}
SOURCE_PROGRAM = {"path":"continuation/main_f32_current86_source_union_v1/apply_source.py","blob_sha":"07feb5757ad443c497bc509b30634f490b1c97ec","bytes":18853,"sha256":"605f098e242b4bee88802e9db4c84d3741ee85d3d9e26059ab8067921edecefa"}
SOURCE_INPUT = {"path":"continuation/main_f32_current86_source_union_v1/input.json","blob_sha":"3570f6e4a4577d31395a2f18e6134b565acba7cf","bytes":68745,"sha256":"d78213d6d51b5302c7da56ce0d2c43fe19ce5b29c0e6670b5d77feabce3a3c81"}
RETAINED_PARENT_INPUT = {"blob_sha":"e76afc035407fe730a994985db8dc502dd8d6b36","bytes":141269,"path":"continuation/integrated_root_seed_profile_v1/input.json","sha256":"eaeeb8654392c8baa92a4351ac8118f205db9e08620e3a0d78747069c3990946"}
FORWARD_PROGRAM = {"path":"continuation/main_f32_current86_fourteen_forward_v1/apply_source.py","blob_sha":"29bc75d0b02361b19c1da62e22ecd16caa1441f4","bytes":25726,"sha256":"892d9866529c30c0b5b17e0ab3ca28d0bc595410f6993ed8bf071cbec88ab7f3"}
FORWARD_INPUT = {"path":"continuation/main_f32_current86_fourteen_forward_v1/input.json","blob_sha":"948708d4aa556cb277717aa5f7e1b1067186a310","bytes":127531,"sha256":"e593eb65b50bbb31e323b536d7d8c60943070d78536f73803bfe80470755e73c"}
ADAMW_PROGRAM = {"path":"continuation/main_f32_current86_adamw_v1/apply_source.py","blob_sha":"3cc772816e5d6bdc13f97868ebba5372498ad0d0","bytes":27015,"sha256":"83ab301ae8ab7ddcc78ad9392a81b915dd99f09f7f8fca9d9d6431a113e3d8c9"}
ADAMW_INPUT = {"path":"continuation/main_f32_current86_adamw_v1/input.json","blob_sha":"dd845b5c9781571f0ccb07d673c034a4bab5f561","bytes":90232,"sha256":"557beea55a8953c33fa3f22d172ec5eadcc85c257c0d7cf057230742b34491af"}
CLIENT_PROGRAM = {"path":"continuation/main_f32_current86_client_union_v1/apply_client.py","blob_sha":"fa708a57ff52e7897d77f76e3021e5c0c3068055","bytes":19404,"sha256":"7f0b3156ed3a7a4fbfe2fde67fadebb90ab761c0e7f5859ddb7372154883a0dd"}
CLIENT_INPUT = {"path":"continuation/main_f32_current86_client_union_v1/input.json","blob_sha":"2f50cf40daf1f3c8bb488aee540c26561b4e5212","bytes":73022,"sha256":"af1aea9d3068f8bc3637e550a1768b574c8c5266ecdd1a36cd609e048997c1cf"}
PREVIOUS_COLD = {"blob_sha":"59b30409f4554ee83d2a820c35d3fc1426b90fd7","bytes":36188,"path":"continuation/main_f32_current86_fourteen_forward_v1/cold-workflow-v1/qualify_two_cold.py","sha256":"acb3c797be6c3af01a9ac63c9bca367b1c1c4b0a74c75f022488e587af3422cd"}
PREVIOUS_INPUT = {"blob_sha":"acc4add9cc6654899e2da696db622a8ecc0f829d","bytes":143825,"path":"continuation/main_f32_current86_fourteen_forward_v1/cold-workflow-v1/input.json","sha256":"e8448b06a53ace1ae2126ece06740229442bfe6671b9b4c5469d78d1a4107828"}
CONV_PROGRAM = {"path":"continuation/main_f32_current86_conv_pair_v1/apply_source.py","blob_sha":"9dea68c5feca74221d97c73ff7fb2b1a7965de8f","bytes":33106,"sha256":"5dce70cbdb64ce0af56028d17129611a8c2abda543e902a6201a3ef387a5dd39"}
CONV_INPUT = {"path":"continuation/main_f32_current86_conv_pair_v1/input.json","blob_sha":"94dcf6ee8bb0e09692a4560fb4c069ad2f94d410","bytes":140447,"sha256":"0739604b411e0e2d2c0e9b93403347794df7c35775feab19843046e785ef527b"}
SOURCE_STDOUT_ADAPTER = {"path":"continuation/main64_source_cli_success_stdout_adapter_v1/source_success_stdout.py","blob_sha":"c133b3b980da4e41bde5ed0853e0130df29a17e7","bytes":10314,"sha256":"fbc3dac9291191e901998fb74db9f822ec4974f5af5f25c4b53c7f86a5174047"}
SOURCE_ROOT = "tools/current_runtime/source/"
RUNTIME = SOURCE_ROOT + "runtime.hepta"
MANIFEST = SOURCE_ROOT + "manifest.json"
BUILDER = "tools/current_runtime/build.py"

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


def require_bound():
    require(isinstance(PROFILE, str) and bool(PROFILE),
            "the final sealed shared-UA-entry SOURCE profile is required")
    require(isinstance(RECOVERY_PROVIDER, dict)
            and set(RECOVERY_PROVIDER) == {"program", "input", "driver"},
            "actual explicit archive recovery authority roles")
    for role, pin in (
            ("recovery-provider", RECOVERY_PROVIDER["program"]),
            ("recovery-provider-input", RECOVERY_PROVIDER["input"]),
            ("recovery-driver", RECOVERY_PROVIDER["driver"]),
            ("materializer", MATERIALIZER), ("materializer-input", MATERIALIZER_INPUT),
            ("source-batch", SOURCE_BATCH), ("source-batch-input", SOURCE_BATCH_INPUT),
            ("source-batch-diagnostic", SOURCE_BATCH_DIAGNOSTIC_PROGRAM),
            ("source-batch-diagnostic-input", SOURCE_BATCH_DIAGNOSTIC_INPUT),
            ("final-source-program", FINAL_SOURCE_PROGRAM),
            ("final-source-input", FINAL_SOURCE_INPUT),
            ("final-source-derivation", FINAL_SOURCE_DERIVATION),
            ("final-source-ready", FINAL_SOURCE_READY)):
        require(isinstance(pin, dict)
                and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
                and isinstance(pin["path"], str) and bool(pin["path"])
                and not pin["path"].startswith("/") and chr(92) not in pin["path"]
                and all(part not in ("", ".", "..") for part in pin["path"].split("/"))
                and type(pin["bytes"]) is int and pin["bytes"] > 0
                and isinstance(pin["blob_sha"], str) and len(pin["blob_sha"]) == 40
                and isinstance(pin["sha256"], str) and len(pin["sha256"]) == 64
                and all(c in "0123456789abcdef" for c in pin["blob_sha"] + pin["sha256"]),
                "actual complete final authority required before any repository read: " + role)


def final_source_authority(repository, P, custody, M, binding):
    require_bound()
    MI = binding[6]
    final_pins = dict(program=FINAL_SOURCE_PROGRAM, input=FINAL_SOURCE_INPUT,
                      derivation=FINAL_SOURCE_DERIVATION, ready=FINAL_SOURCE_READY)
    require(P.same(M.BATCH, dict(program=SOURCE_BATCH, input=SOURCE_BATCH_INPUT))
            and P.same(M.FINAL_SOURCE, final_pins)
            and P.same(MI["batch"], M.BATCH)
            and P.same(MI["final_source"], final_pins)
            and MI["source_profile"] == PROFILE,
            "one explicit batch and final SOURCE authority across both bound programs")
    values, facts = {}, {}
    for role, pin in final_pins.items():
        raw = custody.read(P.relative(repository, pin["path"]), pin, 64 << 20)
        require(P.same(P.identity(raw), {k: pin[k] for k in ("blob_sha", "bytes", "sha256")}),
                "every whole final SOURCE authority has all three identities")
        facts[role] = dict(path=pin["path"], **P.identity(raw))
        if role != "program":
            values[role] = P.decode(raw)
    FI, FD, FR = values["input"], values["derivation"], values["ready"]
    actual_I, actual_D, actual_ready, object_input = M.source_contract(*binding[:7])
    require(P.same(FI, actual_I) and P.same(FD, actual_D) and P.same(FR, actual_ready)
            and FI["profile"] == FD["profile"] == FR["profile"] == PROFILE
            and P.same(FI["program"], FINAL_SOURCE_PROGRAM)
            and P.same(FD["program"], FINAL_SOURCE_PROGRAM)
            and P.same(FR["program"], FINAL_SOURCE_PROGRAM)
            and P.same(FI["derivation"], FINAL_SOURCE_DERIVATION)
            and P.same(FR["input"], FINAL_SOURCE_INPUT)
            and P.same(FR["derivation"], FINAL_SOURCE_DERIVATION),
            "whole fixed final program/input/derivation/READY and actual M source contract")
    counts = M.lookup_census(FD, MI["final_census_paths"])
    require(P.same(counts, MI["final_census"])
            and counts["functions"] == 4403 and counts["units"] == 64
            and 0 < counts["external_calls"] < 32768,
            "actual final4403/64 census from explicitly sealed derivation paths, never Conv constants")
    require(len(FI["source82"]) == 82 and len(FI["client14"]) == 14
            and P.same(FI["source82"], FD["source82_after"])
            and P.same(FI["source82"], MI["source82_before"])
            and P.same(FI["client14"], MI["client14"])
            and P.same(FI["source_runtime"], FI["source82"][RUNTIME])
            and P.same(FI["source_runtime"], FD["after_runtime"])
            and P.same(FI["source_runtime"], FR["after_runtime"])
            and P.same(FI["original14_limits"], FD["original14_limits"])
            and P.same(FI["original14_limits"], FR["original14_limits"])
            and len(FI["original14_limits"]) == 14
            and FI["qualification_transferred"] is False,
            "whole final source82/client14/aggregate/limits and qualification boundary")
    custody.stable()
    return dict(input=FI, derivation=FD, ready=FR, counts=counts,
                object_input=object_input, complete_authority_facts=facts)


def bootstrap(repository, input_path, input_sha256, retained_root):
    require_bound()
    repository = Path(repository).resolve(strict=True)
    M = module(initial_read(repository / MATERIALIZER["path"], MATERIALIZER),
               repository / MATERIALIZER["path"], "fixed_final_observing_materializer")
    binding = M.bind(repository, repository / MATERIALIZER_INPUT["path"],
                     MATERIALIZER_INPUT["sha256"], retained_root)
    require(len(binding) == 8 and binding[0] == repository
            and len(binding[2]) == 5 and len(binding[2][2]) == 15,
            "eight-slot final materializer, five-slot original materializer and original fifteen-slot cold bootstrap")
    old = binding[2][2]
    (repository, retained_root, P, S, U, R, original_input, SI, source_fact,
     PI, C, custody, original_bodies, interpreter, original_chain) = old
    require(len(original_chain) == 6 and len(binding[4]) == 5,
            "complete original six-slot SOURCE chain and original five-slot batch binding")
    batch, batch_binding, MI = binding[3], binding[4], binding[6]
    require(P.same(M.RECOVERY_PROVIDER, RECOVERY_PROVIDER)
            and P.same(MI["recovery_provider"], RECOVERY_PROVIDER)
            and P.same(P.input["program"], RECOVERY_PROVIDER["program"])
            and P.same(P.input["driver"], RECOVERY_PROVIDER["driver"])
            and P._custody is custody
            and Path(P.original_utility.__file__).resolve(strict=True)
                == repository / UTILITY["path"],
            "the actual old15 P slot is the explicitly bound archive facade")
    provider_input_raw = custody.read(
        repository / RECOVERY_PROVIDER["input"]["path"],
        RECOVERY_PROVIDER["input"], 4 << 20)
    require(P.same(P.decode(provider_input_raw), P.input),
            "whole fresh provider input equals the exact materializer binding")
    require(Path(batch.__file__).resolve(strict=True) == repository / SOURCE_BATCH["path"]
            and P.same(batch_binding[2]["program"], SOURCE_BATCH)
            and batch_binding[0] == repository
            and len(batch_binding[2]["stage_rows"]) == 9
            and P.same(batch_binding[2]["stage_rows"][-1]["program"], FINAL_SOURCE_PROGRAM)
            and P.same(batch_binding[2]["stage_rows"][-1]["input"], FINAL_SOURCE_INPUT)
            and P.same(batch_binding[2]["stage_rows"][-1]["ready"], FINAL_SOURCE_READY)
            and batch_binding[2]["stage_rows"][-1]["profile"] == PROFILE,
            "complete actual final batch and final-source stage authority")
    authority = final_source_authority(repository, P, custody, M, binding)
    FI = authority["input"]
    donor_raw = custody.read(repository / ORIGINAL_OBSERVING_INPUT["path"],
                             ORIGINAL_OBSERVING_INPUT, 4 << 20)
    donor = P.decode(donor_raw)
    custody.read(repository / ORIGINAL_OBSERVING_Q["path"], ORIGINAL_OBSERVING_Q, 4 << 20)
    input_path = Path(input_path).resolve(strict=True)
    require(input_path == repository / PREFIX / "input.json", "fixed final observing cold input path")
    raw = custody.read(input_path, limit=4 << 20)
    require(P.identity(raw)["sha256"] == input_sha256, "whole final observing cold input SHA")
    I = P.decode(raw)
    changed = {"schema", "profile", "program", "files", "file_count", "python_count",
               "full_file_bytes", "budget", "build_scope", "unchanged_original_objects",
               "materializer", "materializer_input"}
    additions = {"previous_observing_program": ORIGINAL_OBSERVING_Q,
                 "previous_observing_input": ORIGINAL_OBSERVING_INPUT,
                 "source_batch_program": SOURCE_BATCH, "source_batch_input": SOURCE_BATCH_INPUT,
                 "final_source_program": FINAL_SOURCE_PROGRAM,
                 "final_source_input": FINAL_SOURCE_INPUT,
                 "final_source_derivation": FINAL_SOURCE_DERIVATION,
                 "final_source_ready": FINAL_SOURCE_READY,
                 "archive_recovery_provider": RECOVERY_PROVIDER["program"],
                 "archive_recovery_provider_input": RECOVERY_PROVIDER["input"],
                 "archive_recovery_driver": RECOVERY_PROVIDER["driver"],
                 "source_batch_diagnostic_program": SOURCE_BATCH_DIAGNOSTIC_PROGRAM,
                 "source_batch_diagnostic_input": SOURCE_BATCH_DIAGNOSTIC_INPUT}
    require(set(I) == set(donor) | set(additions)
            and I["schema"] == SCHEMA and I["profile"] == PROFILE
            and I["build_driver_variant"] == DRIVER_VARIANT
            and P.same(I["materializer"], MATERIALIZER)
            and P.same(I["materializer_input"], MATERIALIZER_INPUT)
            and all(P.same(I[key], pin) for key, pin in additions.items()),
            "exact original cold fields and all explicit final authorities")
    for key in set(donor) - changed:
        require(P.same(I[key], donor[key]), "complete frozen original cold field: " + key)
    expected = {}

    def add(pin):
        previous = expected.get(pin["path"])
        require(previous is None or P.same(previous, pin), "single fixed runtime identity")
        expected[pin["path"]] = pin

    for pin in donor["files"] + MI["files"] + batch_binding[2]["files"] + FI["files"]:
        add(pin)
    for pin in (*additions.values(), MATERIALIZER, MATERIALIZER_INPUT,
                SOURCE_STDOUT_ADAPTER, I["program"]):
        add(pin)
    require([pin["path"] for pin in I["files"]] == sorted(expected)
            and all(P.same(pin, expected[pin["path"]]) for pin in I["files"])
            and len(I["files"]) == I["file_count"]
            and sum(pin["bytes"] for pin in I["files"]) == I["full_file_bytes"],
            "complete original, final materializer, batch and final source runtime union")
    bodies, compiled = {}, 0
    for pin in I["files"]:
        path = P.relative(repository, pin["path"])
        raw = custody.read(path, pin, 64 << 20)
        bodies[pin["path"]] = raw
        if pin["path"].endswith(".py"):
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
            compiled += 1
    require(compiled == I["python_count"], "every complete successor Python compiled")
    require(P.relative(repository, I["program"]["path"]) == Path(__file__).resolve(strict=True)
            and bodies[I["program"]["path"]] == custody.read(
                Path(__file__).resolve(strict=True), I["program"]), "whole executing final Q")
    require(P.same(FI["original14_limits"], I["limits"])
            and P.same(I["limits"], C["limits"]) and len(I["limits"]) == 14
            and P.same(I["compiler"], C["compiler"]) and P.same(I["linker"], C["linker"])
            and P.same(I["retained_files"], donor["retained_files"])
            and len(I["retained_files"]) == 68,
            "complete original14 limits, original compiler/linker and retained68")
    scope = I["build_scope"]
    counts = authority["counts"]
    require(set(scope) == set(donor["build_scope"])
            and all(scope[key] == counts[key] for key in ("functions", "blocks", "instructions", "units", "external_calls"))
            and P.same(scope["runtime"], FI["source_runtime"])
            and scope["source82"] == 82 and scope["tool_processes_per_build"] == 65
            and scope["products_per_build"] == 68
            and scope["main_client14"] == scope["current86_client14"] == scope["merged_client14"] == 14
            and scope["merged_client14_bytes"] == sum(p["bytes"] for p in FI["client14"].values())
            and scope["original_whole_unit_objects"] == len(I["unchanged_original_objects"])
            and scope["public_client_merge_complete"] is True
            and scope["source_chain_order"] == donor["build_scope"]["source_chain_order"] + list(batch.NAMES),
            "fixed final SOURCE and declared dynamic original-object expectation")
    core_budget = {
        "phase_count": PHASE_COUNT, "run_phase_cap_sum_seconds": RUN_PHASE_SECONDS,
        "new_run_process_envelope_seconds": RUN_SECONDS,
        "independent_complete_reader_seconds": READ_SECONDS,
        "new_combined_parent_envelope_seconds": CONTROLLER_SECONDS,
        "inner_run_and_read_caps_sum_seconds": RUN_SECONDS + READ_SECONDS,
        "controller_margin_seconds": 300, "builder_seconds_each": 330,
        "tool_seconds_each": 120,
        "explicit_supervisor_wait_seconds_per_phase_conservative": 31,
        "explicit_supervisor_wait_seconds_all_phases_conservative": PHASE_COUNT * 31,
        "remaining_run_validation_io_margin_after_explicit_waits_seconds": 528,
        "run_envelope_margin_seconds": PHASE_COUNT * 31 + 528,
        "additional_final_SOURCE_batch_run_seconds": 600,
        "additional_final_SOURCE_batch_read_seconds": 600}
    require(all(I["budget"][key] == value for key, value in core_budget.items())
            and RUN_SECONDS == RUN_PHASE_SECONDS + PHASE_COUNT * 31 + 528
            and CONTROLLER_SECONDS == RUN_SECONDS + READ_SECONDS + 300
            and I["budget"]["actual_runtime_pending"] is True
            and I["budget"]["actual_duration_pending"] is True,
            "exact sixteen-phase budget; validation IO margin is not an observed runtime guarantee")
    chain = (*original_chain, M, binding)
    custody.stable()
    return repository, retained_root, P, S, U, R, I, SI, source_fact, PI, C, custody, bodies, interpreter, chain


def commands(repository, retained_root, P, I, PI, output, interpreter):
    require_bound()
    RI = PI["fixed"]["recovery_input"]
    main_RI = I["main_recovery_input"]
    main_R = I["main_recovery_program"]
    source = [interpreter, "-I", "-S", "-B", str(repository / SOURCE_STDOUT_ADAPTER["path"]),
              str(repository / SOURCE_PROGRAM["path"]),
              "--repository", str(repository), "--input", str(repository / SOURCE_INPUT["path"]),
              "--input-sha256", SOURCE_INPUT["sha256"],
              "--recovery-output", str(output / "main-recovery"),
              "--output", str(output / "source")]
    retained = [interpreter, "-I", "-S", "-B",
                str(repository / RECOVERY_PROVIDER["driver"]["path"]),
                "--repository", str(repository),
                "--input", str(repository / RECOVERY_PROVIDER["input"]["path"]),
                "--input-sha256", RECOVERY_PROVIDER["input"]["sha256"],
                "--retained-root", str(retained_root),
                "--scope", str(output / "recovery")]
    recovered = [interpreter, "-I", "-S", "-B", str(repository / main_R["path"]),
                 "--mode", "run", "--repository", str(repository),
                 "--input", str(repository / main_RI["path"]),
                 "--input-sha256", main_RI["sha256"],
                 "--output", str(output / "main-recovery")]
    def next_source(program, pin, previous, target):
        argv = [interpreter, "-I", "-S", "-B", str(repository / SOURCE_STDOUT_ADAPTER["path"]),
                str(repository / program["path"]),
                "--repository", str(repository), "--input", str(repository / pin["path"]),
                "--input-sha256", pin["sha256"],
                "--recovery-output", str(output / "main-recovery"),
                "--source-output", str(output / "source")]
        for name in previous:
            argv.extend(["--" + name + "-output", str(output / name)])
        return argv + ["--output", str(output / target)]
    client = next_source(CLIENT_PROGRAM, CLIENT_INPUT, (), "client")
    adamw = next_source(ADAMW_PROGRAM, ADAMW_INPUT, ("client",), "adamw")
    forward = next_source(FORWARD_PROGRAM, FORWARD_INPUT, ("client", "adamw"), "fourteen")
    conv = next_source(CONV_PROGRAM, CONV_INPUT, ("client", "adamw", "fourteen"), "conv")
    original = P.decode(P.Custody().read(repository / RI["path"], RI))
    tools = output / "recovery/recovered" / original["toolchain_output_directory"]
    compiler = tools / original["toolchain"]["compiler"]["file"]
    linker = tools / original["toolchain"]["linker"]["file"]
    batch = [interpreter, "-I", "-S", "-B", str(repository / SOURCE_BATCH["path"]),
             "--repository", str(repository), "--input", str(repository / SOURCE_BATCH_INPUT["path"]),
             "--input-sha256", SOURCE_BATCH_INPUT["sha256"],
             "--scope", str(output), "--output", str(output / "source-cascade")]
    # The original twelve option words remain; each phase appends its mode.
    # The fixed wrapper checks the complete thirteen-word original inner argv.
    batch = (batch[:4] + [str(repository / SOURCE_BATCH_DIAGNOSTIC_PROGRAM["path"]),
             "--diagnostic-input", str(repository / SOURCE_BATCH_DIAGNOSTIC_INPUT["path"]),
             "--diagnostic-input-sha256", SOURCE_BATCH_DIAGNOSTIC_INPUT["sha256"], "--"]
             + batch[4:])
    phases = [("retained", retained, 2040),
            ("main-recovery", recovered, 600),
            ("source", source + ["--mode", "run"], 600),
            ("source-read", source + ["--mode", "read"], 600),
            ("client", client + ["--mode", "run"], 600),
            ("client-read", client + ["--mode", "read"], 600),
            ("adamw", adamw + ["--mode", "run"], 600),
            ("adamw-read", adamw + ["--mode", "read"], 600),
            ("fourteen", forward + ["--mode", "run"], 600),
            ("fourteen-read", forward + ["--mode", "read"], 600),
            ("conv", conv + ["--mode", "run"], 600),
            ("conv-read", conv + ["--mode", "read"], 600),
            ("source-batch", batch + ["--mode", "run"], 600),
            ("source-batch-read", batch + ["--mode", "read"], 600)] + [
            (label, P.builder_argv(interpreter, output / "observing-source/source82",
                                  compiler, linker, output / label), 330)
            for label in STAGES]
    require(len(phases) == PHASE_COUNT
            and sum(seconds for _, _, seconds in phases) == RUN_PHASE_SECONDS
            and [label for label, _, _ in phases][-4:]
                == ["source-batch", "source-batch-read", "cold-a", "cold-b"],
            "unchanged first twelve phases, two independent batch phases and both original330 cold builds")
    return phases


def source_state(repository, retained_root, P, S, U, R, I, SI, source_fact,
                 PI, C, custody, bodies, output, interpreter, chain):
    require_bound()
    require(len(chain) == 8, "six frozen SOURCE slots plus explicit final observing provider")
    M, binding = chain[-2:]
    require(len(binding) == 8, "actual final materializer eight-slot binding")
    authority = final_source_authority(repository, P, custody, M, binding)
    FI, counts, MI, O = authority["input"], authority["counts"], binding[6], binding[5]
    admission = M.read_source(*binding, output, output / "observing-source")
    require(admission["status"] == "PASS_COMPLETE_STOPPED_FINAL_OBSERVING_SOURCE_READBACK"
            and admission["profile"] == "main64-nll-public-api-observing-source-v1"
            and admission["source_profile"] == PROFILE
            and admission["build_driver_variant"] == DRIVER_VARIANT
            and admission["source_only"] is True
            and admission["compiler_executed"] is False
            and admission["linker_executed"] is False
            and admission["native_executed"] is False
            and admission["Torch_executed"] is False
            and admission["numerical_qualification"] is False
            and admission["compatibility_qualification"] is False
            and admission["qualification_transferred"] is False
            and admission["original_Q_modified"] is False
            and admission["original_batch_or_SOURCE_stages_modified"] is False,
            "entire independent final observing admission with every original SOURCE gate retained")
    original = admission["original_source_state"]
    source82, final_read = admission["source82"], admission["complete_final_SOURCE"]
    before_source_input = binding[4][4][8][2][3][4]
    client_contract = M.nll_client_contract(
        repository, P, custody, original["complete_merged_client14"],
        FI["client14"], FI["source82"], before_source_input=before_source_input)
    client_readback = admission["client14_succession"]
    require(P.same(client_readback, M.nll_expected_client_readback(client_contract, output))
            and P.same(client_readback, admission["report"]["value"]["client14_succession"]),
            "entire independently recomputed old14/new14 and SOURCE13 client succession")
    require(admission["source_root"] == str(output / "observing-source/source82")
            and admission["client_root"] == str(output / "shared-ua-entry/client14")
            and P.same(source82, MI["source82_after"])
            and P.same(admission["whole_client14"], FI["client14"])
            and P.same(original["complete_merged_client14"], client_contract["before_client14"])
            and P.same(admission["whole_client14"], client_contract["after_client14"])
            and len(source82) == 82 and len(admission["whole_client14"]) == 14
            and final_read["profile"] == PROFILE
            and final_read["status"] == binding[4][4][8][0]["read_status"]
            and final_read["public_source_merge_complete"] is True
            and all(final_read[key] is False for key in (
                "native_executed", "Torch_executed", "numerical_qualification",
                "compatibility_qualification", "qualification_transferred"))
            and P.same(final_read["report"]["value"]["source_runtime"], FI["source_runtime"])
            and P.same(final_read["report"]["value"]["whole_client14"], FI["client14"]),
            "actual final source/client roots and complete original final SOURCE readback")
    report_raw = custody.read(output / "observing-source" / M.REPORT, limit=64 << 20)
    require(report_raw == P.encode(admission["report"]["value"])
            and P.same(P.decode(report_raw), admission["report"]["value"]),
            "entire saved final SOURCE-ADMISSION body and returned complete value")
    transfer = admission["object_domain_transfer"]
    require(P.same(transfer, dict(
                admission_root=str(output / "shared-ua-entry/source82"),
                observing_root=str(output / "observing-source/source82"),
                source82_before=FI["source82"], source82_after=source82,
                changed_paths=[BUILDER], unchanged_file_count=81,
                whole_manifest_equal=True, all64_units_equal=True,
                complete_domain_equal=True, helper_invoked_on_observing_root=False,
                pure_authority_substituted=False, qualification_transferred=False))
            and set(source82) == set(FI["source82"])
            and sorted(name for name in source82
                       if not P.same(source82[name], FI["source82"][name])) == [BUILDER],
            "all81 non-builder files and all64 unit bytes transfer from actual shared-UA-entry only")
    object_admission, domain = admission["original_object_admission"], admission["original_object_domain"]
    require(object_admission["status"] == "PASS_COMPLETE_PHYSICAL_ORIGINAL_OBJECT_DOMAIN_READ"
            and object_admission["candidate_root"] == str(output / "shared-ua-entry/source82")
            and P.same(object_admission["source82"], FI["source82"])
            and P.same(object_admission["source_authorities"], dict(
                source_input=FINAL_SOURCE_INPUT, source_derivation=FINAL_SOURCE_DERIVATION,
                source_ready=FINAL_SOURCE_READY))
            and P.same(object_admission["domain"], domain)
            and object_admission["physical_source82_whole_read"] is True
            and object_admission["physical_unit64_whole_read"] is True
            and object_admission["original_contract_whole_read"] is True
            and object_admission["admission_must_be_saved_before_first_cold"] is True
            and object_admission["cold_processes_required_per_build"] == 65
            and object_admission["whole_products_required_per_build"] == 68
            and object_admission["two_independent_cold_builds_required"] is True
            and object_admission["qualification_transferred"] is False
            and P.same(I["original_contract"], O.CONTRACT),
            "complete actual final original-object authority and immutable original contract")
    manifest = P.decode(custody.read(output / "observing-source/source82" / MANIFEST,
                                     source82[MANIFEST]))
    derived = O.derive_domain(C, source82, manifest)
    require(P.same(derived, domain)
            and P.same(I["unchanged_original_objects"], domain["unchanged_original_objects"])
            and admission["original_object_names"] == sorted(domain["unchanged_original_objects"])
            and domain["counts"]["original_units"] == 52
            and domain["counts"]["current_units"] == 64
            and domain["counts"]["omitted_original_units"] == 0
            and domain["all_eligible_original_object_gates_retained"] is True
            and domain["qualification_transferred"] is False
            and P.same(domain["original14_limits"], I["limits"])
            and P.same(domain["original_compiler"], C["compiler"])
            and P.same(domain["original_linker"], C["linker"]),
            "complete dynamically derived original-object domain; no inherited25/39 expectation")
    candidate = admission["final_candidate"]
    summary = candidate["summary"]
    require(P.same(candidate["after_source82"], source82)
            and candidate["external_call_sites"] == counts["external_calls"]
            and summary["functions"] == summary["complete_core_bodies_matched"] == counts["functions"]
            and summary["blocks"] == counts["blocks"]
            and summary["instructions"] == counts["instructions"]
            and summary["units_planned"] == counts["units"]
            and summary["source_sha256"] == FI["source_runtime"]["sha256"]
            and P.same(admission["report"]["value"]["source_checks"]["census"], counts),
            "complete physical final census agrees with sealed final SOURCE authority")
    custody.stable()
    return dict(original_SOURCE_state=original, observing_SOURCE_admission=admission,
                final_SOURCE_authority=authority, complete_final_SOURCE=final_read,
                original_object_admission=object_admission, original_object_domain=domain,
                object_domain_transfer=transfer, build_driver_variant=DRIVER_VARIANT,
                source_root=admission["source_root"], source82=source82, candidate=candidate,
                original_object_names=admission["original_object_names"], final_counts=counts,
                complete_merged_client14=admission["whole_client14"],
                client14_succession=client_readback,
                separate_main_client14=original["separate_main_client14"],
                separate_current86_client14=original["separate_current86_client14"])


def elf_header(A, raw, expected_kind):
    A.need(len(raw) >= 64 and raw[:6] == b"\x7fELF\x02\x01"
           and struct.unpack_from("<H", raw, 18)[0] == 62
           and struct.unpack_from("<H", raw, 16)[0] == expected_kind, "complete x86-64 ELF header")

def verify_cold(A, custody, C, candidate, directory, source_report, *, changed_units):
    B = A.decode(custody.read(directory / "build.json", limit=4 << 20))
    A.need(B["schema"] == "heptatorch.complete-runtime-build.v1"
           and B["status"] == "PASS_NATIVE_BUILD_ONLY" and B["objects_reused"] is False
           and B["all_inputs_unchanged"] is True and B["link_exit"] == 0,
           "actual fresh complete native build")
    for key in ("source_sha256", "functions", "blocks", "instructions", "units_planned",
                "complete_core_bodies_matched", "global_exports", "module_dependencies"):
        A.need(A.same(B[key], source_report["summary"][key]),
               "entire current SOURCE summary matches the actual builder report")
    A.need(C["build_counts"] == dict(complete_core_bodies_matched=4211, functions=4211, units_planned=52)
           and B["functions"] == B["complete_core_bodies_matched"] == 4403
           and B["units_planned"] == 64, "original4211/52 and current4403/64 scopes remain distinct")
    A.need(A.same(B["limits"], C["limits"]) and len(B["limits"]) == 14, "all14 unchanged limits")
    A.need(B["compiler_sha256"] == C["compiler"]["sha256"]
           and B["linker_sha256"] == C["linker"]["sha256"], "unchanged original toolchain")
    A.need(B["source_sha256"] == source_report["after_source82"][A.RUNTIME]["sha256"]
           and B["manifest_sha256"] == source_report["after_source82"][A.MANIFEST]["sha256"],
           "exact transformed aggregate and manifest")
    manifest_raw = custody.read(candidate / A.MANIFEST, source_report["after_source82"][A.MANIFEST])
    manifest = A.decode(manifest_raw)
    units = {u["name"]: u for u in B["units"]}
    A.need(len(units) == len(B["units"]) == 64
           and [u["name"] for u in B["units"]] == [u["name"] for u in manifest["units"]],
           "all64 units in the exact final manifest order")
    A.need(len(B["processes"]) == 65
           and [p["name"] for p in B["processes"]] == [u["name"] for u in manifest["units"]] + ["link"],
           "all65 complete original compiler and linker process records")
    for path, pin in B["inputs"].items():
        custody.read(Path(path), pin)
    products, objects, relocations = {}, {}, 0
    for p in B["processes"]:
        name = p["name"]
        A.need(p["started"] is True and p["exit_code"] == 0
               and p["stdout_EOF"] is True and p["stderr_EOF"] is True
               and not p.get("timed_out"), "all65 complete successful tool processes")
        ip = directory / ("link.request.bin" if name == "link" else name + ".hepta")
        op = directory / ("heptatorch" if name == "link" else name + ".o")
        data = custody.read(ip, dict(bytes=p["input_bytes"], sha256=p["input_sha256"]))
        image = custody.read(op, dict(bytes=p["stdout_bytes"], sha256=p["stdout_sha256"]))
        err = custody.read(directory / (name + ".stderr"),
                           dict(bytes=p["stderr_bytes"], sha256=p["stderr_sha256"]))
        A.need(not err, "all original tool stderr remains empty")
        elf_header(A, image, 2 if name == "link" else 1)
        products[op.name] = dict(path=str(op), **A.identity(image))
        if name == "link":
            A.need(len(image) <= C["limits"]["image_bytes"]
                   and B["native_bytes"] == len(image) and B["native_sha256"] == A.identity(image)["sha256"],
                   "whole observed native image and unchanged image cap")
            continue
        u = units[name]
        A.need(u["compiler_exit"] == 0 and u["compiler_stderr_bytes"] == 0
               and u["source_sha256"] == p["input_sha256"]
               and u["object_bytes"] == len(image) and u["object_sha256"] == A.identity(image)["sha256"],
               "complete unit process/object/source correspondence")
        expected_source = candidate / A.SOURCE_ROOT / "units" / (name + ".hepta")
        A.need(data == custody.read(expected_source), "exact whole compiler source input")
        A.need(len(image) <= C["limits"]["object_bytes"], "original object cap")
        if name not in changed_units:
            original = C["products"][name + ".o"]
            A.need(A.identity(image)["bytes"] == original["bytes"]
                   and A.identity(image)["sha256"] == original["sha256"], "all unchanged original object bytes")
        objects[name] = image
        offset = struct.unpack_from("<Q", image, 40)[0]
        entry_size, count = struct.unpack_from("<HH", image, 58)
        A.need(entry_size == 64 and 0 < count and offset + entry_size * count <= len(image),
               "complete ELF section table")
        for index in range(count):
            h = struct.unpack_from("<IIQQQQIIQQ", image, offset + index * entry_size)
            if h[1] == 4:
                A.need(h[9] == 24 and h[5] % 24 == 0 and h[4] + h[5] <= len(image),
                       "complete exact relocation table")
                relocations += h[5] // 24
    A.need(C["counts"]["external_calls"] == 22154
           and type(source_report["external_call_sites"]) is int
           and 0 < relocations == source_report["external_call_sites"] < 32768,
           "all current source external relocations equal actual physical ELF tables; original22154 retained separately")
    packet = b"HIACGS01" + struct.pack("<3Q", 64, 4, 0) + b"step"
    packet += b"".join(struct.pack("<Q", len(objects[u["name"]])) + objects[u["name"]]
                       for u in manifest["units"])
    A.need(len(packet) <= C["limits"]["link_bytes"]
           and custody.read(directory / "link.request.bin") == packet, "entire exact ordered link packet")
    A.need(custody.read(directory / "runtime.hepta") == custody.read(candidate / A.RUNTIME)
           and custody.read(directory / "manifest.json") == manifest_raw, "whole compiler aggregate and manifest")
    for name in ("link.request.bin", "runtime.hepta", "manifest.json"):
        raw = custody.read(directory / name)
        products[name] = dict(path=str(directory / name), **A.identity(raw))
    A.need(len(products) == 68, "all68 whole build products")
    for role, name in (("compiler", "stack-module-compiler"), ("linker", "stack-linker-session")):
        custody.read(directory / "toolchain" / name, C[role])
    A.need(B["stack"]["maximum_path_bytes"] <= C["limits"]["stack_path_bytes"],
           "original complete native stack bound")
    custody.stable()
    return dict(report=dict(path=str(directory / "build.json"), **A.identity(custody.read(directory / "build.json"))),
                products=products, original_counts=C["counts"],
                current_counts=dict(functions=4403, source_files=82, units=64,
                                    cold_processes=65, external_calls=source_report["external_call_sites"]),
                limits=C["limits"], stack=B["stack"],
                all65_started_exit_zero_full_streams=True, all_unchanged_objects_exact=True,
                unchanged_object_count=64 - len(changed_units),
                all_current_source_external_relocations_exact=True, all68_whole_products_read=True,
                native_qualification=False)


def compare_builds(A, custody, C, builds, *, expected_original_objects, expected_external_calls):
    A.need(len(builds) == 2 and [row["label"] for row in builds] == list(STAGES),
           "both fresh independent current union cold groups")
    left, right = [row["complete_build"] for row in builds]
    A.need(left["unchanged_object_count"] == right["unchanged_object_count"] == expected_original_objects
           and set(left["products"]) == set(right["products"])
           and len(left["products"]) == 68
           and len([name for name in left["products"] if name.endswith(".o")]) == 64,
           "all admitted unchanged original objects and both complete68-product rosters")
    for name in left["products"]:
        a, b = left["products"][name], right["products"][name]
        A.need(custody.read(Path(a["path"]), a) == custody.read(Path(b["path"]), b),
               "all68 entire products identical across independent backward inputs cold builds")
    A.need(A.same(left["stack"], right["stack"])
           and left["current_counts"]["external_calls"] == right["current_counts"]["external_calls"] == expected_external_calls
           and A.same(left["limits"], C["limits"]) and A.same(right["limits"], C["limits"]),
           "same complete stack analyses, exact admitted physical relocations and all original limits")
    return {row["label"]: row["complete_build"]["products"]["heptatorch"] for row in builds}



def output_tree(P, custody, output):
    names = [name for name in P.inventory(output) if name not in ("REPORT.json", "FAILURE.json")]
    rows, total, first_exceeded = {}, 0, None
    all_initial_files_read = membership_stable = stable_reread = False
    secondary = secondary_exception = None
    phase, current_name = "whole-file-read", None
    try:
        for name in names:
            current_name = name
            path = P.relative(output, name)
            raw = custody.read(path, limit=64 << 20)
            rows[name] = dict(path=str(path), **P.identity(raw))
            total += len(raw)
            if total > 1 << 30 and first_exceeded is None:
                prefix = dict(files=dict(rows), physical_custody={
                    key: custody.files[str(P.relative(output, key))] for key in rows})
                first_exceeded = dict(
                    path=str(path), relative_path=name,
                    prefix_count=len(rows), prefix_bytes=total,
                    prefix_names=list(rows), prefix_identity=P.identity(P.encode(prefix)))
        all_initial_files_read = True
        phase, current_name = "membership-recheck", None
        require(names == [name for name in P.inventory(output)
                          if name not in ("REPORT.json", "FAILURE.json")],
                "complete stable output membership")
        membership_stable = True
        if first_exceeded is not None:
            phase = "whole-custody-reread"
            custody.stable()
            stable_reread = True
    except (OSError, ValueError) as error:
        if first_exceeded is None:
            raise
        secondary_exception = error
        secondary = dict(phase=phase, relative_path=current_name,
                         type_module=type(error).__module__,
                         type=type(error).__name__, message=str(error),
                         traceback=traceback.format_exc())
    if first_exceeded is not None:
        complete = all_initial_files_read and membership_stable and stable_reread and secondary is None
        groups, identities = {}, {}
        for name, row in rows.items():
            group = name.split("/", 1)[0]
            summary = groups.setdefault(group, dict(count=0, bytes=0))
            summary["count"] += 1
            summary["bytes"] += row["bytes"]
            key = (row["bytes"], row["sha256"], row["blob_sha"])
            identities.setdefault(key, []).append(name)
        same_identity = [
            dict(bytes=key[0], sha256=key[1], blob_sha=key[2], paths=paths)
            for key, paths in sorted(identities.items()) if len(paths) > 1]
        audit = dict(
            schema="heptatorch.output-tree-budget-failure.v2",
            root=str(output), files=rows, count=len(rows), bytes=total,
            file_limit_bytes=64 << 20, total_limit_bytes=1 << 30,
            observed_excess_bytes=total - (1 << 30),
            total_root_bytes=total if complete else None,
            first_exceeded=first_exceeded,
            initial_inventory_count=len(names),
            initial_unread_names=[name for name in names if name not in rows],
            observed_top_level_groups=groups,
            same_observed_whole_file_identity_groups=same_identity,
            observed_physical_custody={
                name: custody.files[str(P.relative(output, name))] for name in rows},
            first_prefix_records_reconstruct_from_prefix_names=True,
            excluded_top_level=["REPORT.json", "FAILURE.json"],
            ledger_complete=complete,
            completeness="complete" if complete else "partial_after_first_overflow",
            complete_initial_inventory_read=all_initial_files_read,
            complete_original_root_read=all_initial_files_read and membership_stable,
            complete_original_root_membership_stable=membership_stable,
            every_original_file_stable_reread=stable_reread,
            secondary_error=secondary,
            no_evidence_removed_or_reclassified=True,
            deduplication_performed=False, compression_performed=False,
            qualification_transferred=False)
        error = ValueError("original whole output tree1GiB limit")
        error.complete_output_tree_audit = audit
        if secondary_exception is not None:
            raise error from secondary_exception
        raise error
    return dict(files=rows, count=len(rows), bytes=total,
                file_limit_bytes=64 << 20, total_limit_bytes=1 << 30)


def calculate(bound, output):
    require_bound()
    (repository, retained_root, P, S, U, R, I, SI, source_fact,
     PI, C, custody, bodies, interpreter, chain) = bound
    require(output.is_dir() and not output.is_symlink(), "complete physical build output")
    source = source_state(repository, retained_root, P, S, U, R, I, SI, source_fact,
                         PI, C, custody, bodies, output, interpreter, chain)
    terminal_rows = []
    for label, argv, seconds in commands(repository, retained_root, P, I, PI, output, interpreter):
        terminal_rows.append(dict(label=label, complete=P.observed_terminal(
            custody, S, output / "processes" / label, argv, seconds)))
    counts, domain = source["final_counts"], source["original_object_domain"]
    manifest = P.decode(custody.read(output / "observing-source/source82" / MANIFEST,
                                     source["source82"][MANIFEST]))
    unit_names = [unit["name"] for unit in manifest["units"]]
    original_names = set(domain["unchanged_original_objects"])
    changed = set(unit_names) - original_names
    require(len(unit_names) == len(set(unit_names)) == 64
            and unit_names == domain["manifest_unit_order"]
            and original_names <= set(unit_names)
            and [name for name in unit_names if name in changed] == domain["changed_units"]
            and len(original_names) == domain["counts"]["unchanged_original_objects"]
            and len(changed) == domain["counts"]["without_original_object_equality"]
            and len(original_names) + len(changed) == 64
            and P.same(domain["unchanged_original_objects"], I["unchanged_original_objects"])
            and len(original_names) == I["build_scope"]["original_whole_unit_objects"]
            and counts["external_calls"] == I["build_scope"]["external_calls"],
            "actual final64 manifest and complete admitted original-object complement")
    builds = []
    for label in STAGES:
        build = verify_cold(P.api(), custody, C, output / "observing-source/source82",
                            output / label / "native", source["candidate"], changed_units=changed)
        builds.append(dict(label=label, complete_build=build))
    images = compare_builds(P.api(), custody, C, builds,
                            expected_original_objects=len(original_names),
                            expected_external_calls=counts["external_calls"])
    tree = output_tree(P, custody, output)
    custody.stable()
    return dict(schema="heptatorch.main64-final-observing-two-cold.report.v1", status=STATUS,
        build_driver_variant=DRIVER_VARIANT,
        profile=PROFILE, source=source, terminals=terminal_rows, builds=builds,
        images=images, complete_output_tree=tree,
        complete_input_custody={key:custody.files[key] for key in sorted(custody.files)
                                if key not in (str(output / "REPORT.json"), str(output / "FAILURE.json"))},
        complete_source82=True, complete_separate_main14=True, complete_separate_current86_14=True,
        complete_merged_client14=True, complete_SOURCE_chain=True,
        functions=counts["functions"], blocks=counts["blocks"],
        instructions=counts["instructions"], units=counts["units"],
        tools_per_build=65, products_per_build=68, original_unchanged_objects=len(original_names),
        actual_external_relocations_per_build=counts["external_calls"], all68_products_equal=True,
        all14_limits=I["limits"], retained68_complete=True,
        cold_build_executed=True, linked_HIA_image_executed=False,
        public_client_merge_complete=True, numerical_qualification=False,
        Torch_executed=False, historical_qualification_transferred=False)


def encode_main_report(P, value):
    return (P.json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=True, allow_nan=False) + "\n").encode()


def put_main_report(P, path, value):
    raw = encode_main_report(P, value)
    P.need(len(raw) <= P.REPORT_LIMIT,
           "complete SOURCE report exceeds its fixed64MiB contract")
    path = Path(path)
    P.no_links(path.parent)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "wb") as stream:
        P.need(stream.write(raw) == len(raw), "short complete report write")
        stream.flush()
        os.fsync(stream.fileno())
    check = P.Custody()
    P.need(check.read(path, P.identity(raw), P.REPORT_LIMIT) == raw,
           "complete report write/readback")
    return dict(path=str(path), **P.identity(raw))


def read_complete(bound, output):
    require_bound()
    P = bound[2]
    result = calculate(bound, output)
    raw = bound[11].read(output / "REPORT.json", limit=64 << 20)
    require(raw == encode_main_report(P, result)
            and P.same(P.decode(raw), result),
            "entire independently recomputed final main64 report bytes/value")
    return dict(status=READ_STATUS, report=dict(path=str(output / "REPORT.json"), **P.identity(raw)),
                value=result, numerical_qualification=False,
                linked_HIA_image_executed=False, public_client_merge_complete=True)


def run(bound, output):
    require_bound()
    (repository, retained_root, P, S, U, R, I, SI, source_fact,
     PI, C, custody, bodies, interpreter, chain) = bound
    require(not output.exists() and not output.is_symlink()
            and output not in (repository, retained_root)
            and all(output not in root.parents and root not in output.parents
                    for root in (repository, retained_root)), "fresh independent build output")
    output.mkdir(parents=True, mode=0o700)
    (output / "processes").mkdir()
    (output / "recovery").mkdir()
    phase = "initial"
    try:
        for label, argv, seconds in commands(repository, retained_root, P, I, PI, output, interpreter):
            phase = label
            if label == STAGES[0]:
                phase = "observing-source-admission"
                M, binding = chain[-2:]
                admitted = M.run_source(*binding, output, output / "observing-source")
                independently_read = M.read_source(*binding, output, output / "observing-source")
                require(P.same(admitted, independently_read),
                        "complete SOURCE admission saved and independently read before first cold")
                phase = label
            if label in STAGES:
                (output / label).mkdir()
            receipt = P.run_process(P.api(), custody, S, argv,
                output / "processes" / label, seconds, repository, {0, 1}, False)
            require(receipt["value"]["exit_code"] == 0
                    and receipt["value"]["stderr_bytes"] == 0,
                    "original successful phase exit and empty stderr: " + label)
        phase = "complete-result-validation"
        value = calculate(bound, output)
        put_main_report(P, output / "REPORT.json", value)
        return read_complete(bound, output)
    except BaseException as error:
        failure = dict(schema="heptatorch.main64-final-observing-two-cold.failure.v1", status="FAIL",
                       phase=phase, type=type(error).__name__, message=str(error),
                       traceback=traceback.format_exc(), numerical_qualification=False,
                       linked_HIA_image_executed=False)
        if type(error) is ValueError and hasattr(error, "complete_output_tree_audit"):
            audit = error.complete_output_tree_audit
            failure["complete_output_tree_budget_audit"] = audit
            failure["output_tree_budget_audit_preservation"] = dict(
                full_audit_in_this_record=True, ledger_complete=audit["ledger_complete"],
                original_report_limit_bytes=64 << 20)
            full_failure_raw = P.encode(failure)
            if len(full_failure_raw) > 64 << 20:
                del failure["complete_output_tree_budget_audit"]
                first = audit["first_exceeded"]
                failure["output_tree_budget_audit_preservation"] = dict(
                    full_audit_in_this_record=False, complete_ledger_saved=False,
                    ledger_computation_complete=audit["ledger_complete"],
                    original_report_limit_bytes=64 << 20,
                    full_failure_encoded_bytes=len(full_failure_raw),
                    unsaved_complete_audit_identity=P.identity(P.encode(audit)),
                    first_exceeded_summary={key: first.get(key) for key in (
                        "path", "relative_path", "prefix_count", "prefix_bytes", "prefix_identity")},
                    secondary_audit_storage_issue=dict(
                        phase="before_original_put_report",
                        reason="whole failure record with audit exceeds original 64 MiB report bound"),
                    audit_saved_path=None, truncated_audit_claimed_complete=False)
        try:
            P.put_report(output / "FAILURE.json", failure)
        except BaseException as secondary:
            if hasattr(error, "add_note"):
                error.add_note("Failure preservation also failed: " + repr(secondary))
        raise


def main():
    require_bound()
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--mode", choices=("run", "read"), required=True)
    for name in ("repository", "input", "input-sha256", "retained-root", "output"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    bound = bootstrap(args.repository, args.input, args.input_sha256, args.retained_root)
    output = Path(args.output).resolve()
    result = (run if args.mode == "run" else read_complete)(bound, output)
    # Full body remains in REPORT.json; stdout is only its strict complete identity.
    P = bound[2]
    sys.stdout.buffer.write(P.encode(dict(status=result["status"], report=result["report"],
        functions=result["value"]["functions"], units=result["value"]["units"],
        products_per_build=68, numerical_qualification=False,
        linked_HIA_image_executed=False)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
