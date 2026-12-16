#!/usr/bin/env python3
"""Build the complete2483 typed-layout/F32-mode union twice with the fixed native tools."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import stat
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PINS = {
    "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py": {
        "bytes": 6372,
        "sha256": "ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py": {
        "bytes": 18770,
        "sha256": "6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta": {
        "bytes": 23515,
        "sha256": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta": {
        "bytes": 19708,
        "sha256": "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"
    },
    "tools/current_runtime/linker_input32_v1/portable.py": {
        "bytes": 18771,
        "sha256": "ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a"
    },
    "tools/current_runtime/linker_image16_v1/portable.py": {
        "bytes": 3844,
        "sha256": "2e7ab60d526a2f201af23ab7f7ea1486c2f971b23cb75f7aeb2692219988171d"
    },
    "tools/current_runtime/f32_factory_explicit_modes_v1/compose.py": {
        "bytes": 32042,
        "sha256": "2b37939c63b875b545bdd1a918b0b25a74bc64b995164bce4fe69ce9806aa4a5"
    },
    "tools/current_runtime/f32_factory_explicit_modes_v1/changes.hepta": {
        "bytes": 86837,
        "sha256": "6acfdee62ed171c5b9ef1684c677d12215f9be09262a32717db90041c5349d22"
    },
    "tools/current_runtime/f32_factory_explicit_modes_v1/source-edits.json": {
        "bytes": 794263,
        "sha256": "f89e90790ca2c2fa333b3de916f34944efb1036ca9991e4ada5dd16f401e03a1"
    },
    "tools/current_runtime/linker_image16_v1/native-lock.json": {
        "bytes": 1029,
        "sha256": "90d5519167fe7b80102fd1cb36024d53a926f415b8b0154754f0a9014d98ec38"
    },
    "tools/stack_budget/inspect_stack.py": {
        "bytes": 4962,
        "sha256": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
    },
    "tools/current_runtime/f32_factory_mode_transport_v1/compose.py": {
        "bytes": 22752,
        "sha256": "0cd5d3f52382c696ab56ea0a332c44d9398a16f52e611fe4c2f76ac61aee24a8"
    },
    "tools/current_runtime/f32_factory_mode_transport_v1/changes.hepta": {
        "bytes": 7549,
        "sha256": "53342c1531668475e534282e46654b7930686bc9d633cbb92303ea7bf4412294"
    },
    "tools/current_runtime/f32_factory_mode_transport_v1/source-edits.json": {
        "bytes": 272172,
        "sha256": "99e3822bcde7052e97b91311a7c7068e2b7f36959835b7cc345e65e41a71a168"
    },
    "tools/current_runtime/f32_factory_explicit_modes_v1/build.py": {
        "bytes": 14815,
        "sha256": "677f7161ce08e8cda0ee6677daacff49ba3431b84553bdde07f50c6d7c93e646"
    },
    "tools/current_runtime/nested_options_int32_public_ad_direct_ieee_compare_bitwise_v1/compose.py": {
        "bytes": 36602,
        "sha256": "cff0b44b4a5ba6d98720d3be24bb6257403e7b3c6910e7621f413d9285ee1ac9"
    },
    "reports/f32_factory_mode_transport_v1/complete-candidate2454.hepta": {
        "bytes": 7659142,
        "sha256": "34f2f0db30150564b197f834841b85e131e6f729de03b1103ba9dd7fc0362314"
    },
    "reports/f32_factory_explicit_modes_v1/original2440.hepta": {
        "bytes": 7567571,
        "sha256": "c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e"
    },
    "tools/current_runtime/typed_triangle60011_direct_layout_v1/patch.py": {
        "bytes": 38249,
        "sha256": "0176571bd3d81c2fc9ac74348387e849b2a343994356c9dc663112637c385853"
    },
    "tools/current_runtime/typed_triangle60011_direct_layout_v1/source-edits.json": {
        "bytes": 57886,
        "sha256": "afd5a463b75798e362d9bdec69e62b2dc9bdf02c807e1a80433194a82df01c7e"
    },
    "tools/current_runtime/typed_triangle60011_direct_layout_v1/kernels.hepta": {
        "bytes": 44353,
        "sha256": "b34c4a6ba5fe8ccfbe38506bac2783f24ab71fcbcc25e3652e0975c145868f95"
    },
    "tools/current_runtime/typed_triangle60011_direct_layout_v1/changes.hepta": {
        "bytes": 43686,
        "sha256": "36169e793b51de035f2589c15d5a144b0333d9f15070ec42e313eae0838e6e57"
    },
    "tools/current_runtime/typed_triangle60011_direct_cfg_v1/patch.py": {
        "bytes": 15950,
        "sha256": "6748297a0e540bd8cd8d00141213d4ae674a0e1d8412fe800be5628fc65a3a21"
    },
    "tools/current_runtime/typed_triangle60011_direct_cfg_v1/source-edits.json": {
        "bytes": 7653,
        "sha256": "550b7508a6091dca8e479421a4c90a9679b0244e8f2225504f8e3db7b159bb92"
    },
    "tools/current_runtime/typed_triangle60011_direct_cfg_v1/changes.hepta": {
        "bytes": 2140,
        "sha256": "11bec758c241f16c995ba522f79d9c038410b56b891fdb7a3ed198d55234b71b"
    },
    "tools/current_runtime/typed_triangle60011_direct_ieee_v1/patch.py": {
        "bytes": 19445,
        "sha256": "c62b49c5c0166c87e908fc9eb01de5279251f3f38ccc9867307a7c4c4d6b5fe5"
    },
    "tools/current_runtime/typed_triangle60011_direct_ieee_v1/source-edits.json": {
        "bytes": 12570,
        "sha256": "1fd73488a8680f7f8b070f9251ef5cbb70433ae9dc10ef435788ca1e1917a174"
    },
    "tools/current_runtime/typed_triangle60011_direct_ieee_v1/kernels.hepta": {
        "bytes": 4262,
        "sha256": "4e3a675ee76def44940a63a93b6d6a392a0d9e04d731487c4839240ee78a680e"
    },
    "tools/current_runtime/typed_triangle60011_direct_ieee_v1/changes.hepta": {
        "bytes": 10847,
        "sha256": "7bb16e8dfa322eb4ec5f48ae182a63d784b3b5db89f0cb6544157771a5b5e9f0"
    },
    "tools/current_runtime/rankn_int32_compare_v1/patch.py": {
        "bytes": 22521,
        "sha256": "0beb86f328997ec2156ebe507ee422920092572d88d4456402fd15f339702c26"
    },
    "tools/current_runtime/rankn_int32_compare_v1/source-edits.json": {
        "bytes": 15155,
        "sha256": "24cbd1872d52bad87015084cc68ae572da424a6f48b53780c83d07c40451d12d"
    },
    "tools/current_runtime/rankn_int32_compare_v1/kernels.hepta": {
        "bytes": 13606,
        "sha256": "fa646523bf0cac28e01161a0948c0a4a856bee47fe9b6bf31c73786be8f82097"
    },
    "tools/current_runtime/rankn_int32_compare_v1/command.hepta": {
        "bytes": 3778,
        "sha256": "b2f79542c62b9ad2e0b5f7dd841f652868bb41a3134cf61914ad35d656510263"
    },
    "tools/current_runtime/rankn_int32_bitwise_v1/patch.py": {
        "bytes": 29102,
        "sha256": "ffb19400dad6f6218d5efdfde704e0a5763f5db9a492d6dc710a12ab2e199ba1"
    },
    "tools/current_runtime/rankn_int32_bitwise_v1/source-edits.json": {
        "bytes": 15313,
        "sha256": "1645c1bc0a286fb0f713a77182f52f69f23934f8a7c669b4a059c3801580f2f0"
    },
    "tools/current_runtime/rankn_int32_bitwise_v1/kernels.hepta": {
        "bytes": 11427,
        "sha256": "88fabee987446d702f5151c24e8837fc379b95570f2b7f804546868b7323cac2"
    },
    "tools/current_runtime/rankn_int32_bitwise_v1/command.hepta": {
        "bytes": 3782,
        "sha256": "cdb8c55bbda3a3a7717c72acdc9c2a41f2eab71b50c7844d0c6ce3e42f78d2e7"
    },
    "tools/current_runtime/f32_factory_mode_transport_v1/build.py": {
        "bytes": 18269,
        "sha256": "0456ddba2cc56aaef71527f5fd422372520fa83137fd465b44e24bf426cbfd7a"
    },
    "tools/current_runtime/nested_options_f32_modes_union_v1/compose.py": {
        "bytes": 28603,
        "sha256": "fd7ae30ebbca60db8641cb3ed57e8da02fecc741425b5995b048fcac083af532"
    },
    "tools/current_runtime/nested_options_f32_modes_union_v1/source-edits.json": {
        "bytes": 24466,
        "sha256": "cb4c2d274596d12443c59ec3c8e478ea99d16790a4bf3047347ba5b89bb3b877"
    },
    "reports/nested_options_f32_modes_union_v1/original2469.hepta": {
        "bytes": 7642280,
        "sha256": "c05114cd1435e82c330ec6dd4e074aa40c3953c8fd82096cedbda2133f4db817"
    },
    "reports/nested_options_f32_modes_union_v1/complete-candidate2483.hepta": {
        "bytes": 7733851,
        "sha256": "d745b998427b33386b01593388d62e1063370975f150283bf915ff4e4cc85cb0"
    }
}
PARENT = {"bytes": 7642280, "sha256": "c05114cd1435e82c330ec6dd4e074aa40c3953c8fd82096cedbda2133f4db817"}
MODE_PARENT = {"bytes": 7653654, "sha256": "8383f0c7d5ce8d3075f41dc0ab4414ab8dd575b3367dbbe71ddb48bf3f87f3cd"}
DONOR = {"bytes": 7659142, "sha256": "34f2f0db30150564b197f834841b85e131e6f729de03b1103ba9dd7fc0362314"}
COMMON = {"bytes": 7567571, "sha256": "c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e"}
CURRENT = {"bytes": 7733851, "sha256": "d745b998427b33386b01593388d62e1063370975f150283bf915ff4e4cc85cb0"}
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
PREFIX = "hianestedf32modesunion"
PROFILE = "nestedf32modesunion_2483"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    need(path.is_file() and not path.is_symlink(), "regular nonsymlink input: " + str(path))
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, key) == getattr(after, key) for key in fields),
         "complete stable input read: " + str(path))
    return raw


def write_json(path, value):
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")
    temporary.replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent", "donor", "common", "compiler", "linker", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "complete host invocation requires -I -S -B and assertions")
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
         "fixed CPython3.12 host")
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "fresh canonical output directory")
    parent, donor, ancestor, compiler, linker = (path.resolve(strict=True) for path in
        (args.parent, args.donor, args.common, args.compiler, args.linker))
    output.mkdir(parents=True, exist_ok=False)
    (output / "processes").mkdir()
    (output / "inputs").mkdir()
    inputs, snapshots, processes = {}, {}, []
    report = dict(schema="heptatorch.nested-options-f32-modes-union.cold-build.v1", status="FAIL",
        profile=PROFILE, processes=processes, compiler_sha256=COMPILER, linker_sha256=LINKER,
        source=CURRENT, parent_source=PARENT, donor_source=DONOR, common_source=COMMON,
        functions=2483, parent_functions=2469, donor_functions=2454, common_functions=2440,
        full_pytorch_rewrite_complete=False, public_qualification="HOLD",
        native_runtime_executed=False, actual_Torch_executed=False,
        historical_runtime_or_objects_reused=False, numerical_qualification_transferred=False)
    report_path = output / "candidate.json"

    def save():
        write_json(report_path, report)

    def bind(path, expected=None):
        raw = read(path)
        fact = identity(raw)
        need(expected is None or fact == expected, "complete input identity: " + str(path))
        need(path not in inputs or inputs[path] == raw, "bound complete input changed")
        inputs[path] = raw
        relative = "inputs/" + fact["sha256"] + ".bin"
        target = output / relative
        if target.exists():
            need(read(target) == raw, "whole duplicate snapshot")
        else:
            target.write_bytes(raw)
            target.chmod(0o400)
        snapshots[str(path)] = dict(path=relative, mode=stat.S_IMODE(path.stat().st_mode), **fact)
        return raw

    def execute(label, argv, timeout):
        destination = output / "processes" / label
        destination.mkdir(exist_ok=False)
        row = dict(label=label, argv=list(map(str, argv)), cwd=str(ROOT),
                   timeout_seconds=timeout, started=False, stdout_EOF=False, stderr_EOF=False)
        processes.append(row)
        save()
        started = time.monotonic_ns()
        process = None
        stdout, stderr = b"", b""
        try:
            process = subprocess.Popen(row["argv"], cwd=ROOT, stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
            row.update(started=True, pid=process.pid)
            try:
                stdout, stderr = process.communicate(timeout=timeout)
                row["timed_out"] = False
            except subprocess.TimeoutExpired:
                row["timed_out"] = True
                os.killpg(process.pid, signal.SIGKILL)
                stdout, stderr = process.communicate()
            row.update(exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True)
        finally:
            row.update(elapsed_ns=time.monotonic_ns() - started,
                       stdout=identity(stdout), stderr=identity(stderr))
            (destination / "stdout.bin").write_bytes(stdout)
            (destination / "stderr.bin").write_bytes(stderr)
            write_json(destination / "process.json", row)
            save()
        need(row.get("exit_code") == 0 and not row.get("timed_out") and not stderr,
             "complete supervised build stage: " + label)
        print(json.dumps(dict(stage=label, status="PASS_COMPLETE_BUILD_PROCESS",
                              elapsed_ns=row["elapsed_ns"]), sort_keys=True), flush=True)

    try:
        bind(Path(__file__).resolve())
        bind(Path(sys.executable).resolve())
        for relative, expected in PINS.items():
            bind(ROOT / relative, expected)
        bind(parent, PARENT)
        bind(donor, DONOR)
        bind(ancestor, COMMON)
        compiler_raw, linker_raw = bind(compiler), bind(linker)
        need(identity(compiler_raw)["sha256"] == COMPILER and identity(linker_raw)["sha256"] == LINKER,
             "same exact native compiler and independent image16 linker")
        common = [sys.executable, "-I", "-S", "-B"]
        execute("compose", [*common, HERE / "compose.py", "--parent", parent,
            "--donor", donor, "--common", ancestor,
            "--rng", ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta",
            "--owners", ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta",
            "--output", output / "composed"], 7200)
        source = read(output / "composed/aggregate.hepta")
        proof_raw = read(output / "composed/source-admission.json")
        proof = json.loads(proof_raw)
        ledger_raw = inputs[HERE / "source-edits.json"]
        ledger = json.loads(ledger_raw)
        need(identity(source) == CURRENT and proof["source"] == CURRENT
             and source == inputs[ROOT / "reports/nested_options_f32_modes_union_v1/complete-candidate2483.hepta"]
             and proof["schema"] == "heptatorch.nested-options-f32-modes-union.source.v1"
             and proof["status"] == "PASS_COMPLETE2483_F32_MODE_UNION_SOURCE_AND_INVERSES"
             and proof["profile"] == PROFILE and proof["prefix"] == PREFIX
             and proof["functions"] == 2483 and proof["parent_functions"] == 2469
             and proof["donor_functions"] == 2454 and proof["common_functions"] == 2440
             and proof["parent"] == PARENT and proof["donor"] == DONOR and proof["common"] == COMMON
             and proof["constructor"] == PINS["tools/current_runtime/nested_options_f32_modes_union_v1/compose.py"]
             and proof["complete_fixed_source_ledger"] == identity(ledger_raw)
             and proof["changed_parent_functions"] == ledger["mode_changed_functions"]
             and proof["added_functions"] == ledger["mode_added_functions"]
             and proof["unchanged_parent_functions"] == 2467
             and proof["complete_parent_inverse_identity"] == PARENT
             and proof["complete_donor_inverse_identity"] == DONOR
             and proof["complete_common_inverse_identity"] == COMMON,
             "entire exact2483 union and all three complete source inverses")
        expected_paths = dict(parent=parent, donor=donor, common=ancestor,
            rng=ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta",
            owners=ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta")
        need(proof["input_paths"] == {name:str(path) for name,path in expected_paths.items()}
             and proof["input_identities"] ==
                 {name:identity(inputs[path]) for name,path in expected_paths.items()},
             "all five explicit complete constructor input paths and whole byte identities")
        for path, fact in proof["inputs"].items():
            bind(Path(path), fact)
        need(set(proof["complete_original_native_branch_controls"]) ==
                 {"direct", "compare", "bitwise", "math", "cfg"}
             and set(proof["complete_native_branch_admissions"]) ==
                 set(ledger["expected_native_branch_sources"])
             and all(proof["complete_native_branch_admissions"][name]["source"] == fact
                     for name,fact in ledger["expected_native_branch_sources"].items()),
             "all five original source control APIs and every full reconstructed native branch")
        union = proof["complete_union_source_admission"]
        need(union["source"] == CURRENT and union["parent"] == PARENT
             and union["donor"] == DONOR and union["common"] == COMMON
             and union["complete_parent_inverse"] == PARENT
             and union["complete_donor_inverse"] == DONOR
             and union["complete_common_inverse"] == COMMON
             and union["changed_name_intersection"] == [] and union["added_name_intersection"] == []
             and union["all_unaffected_parent_and_donor_bodies_byte_identical"] is True
             and all(union["complete_literal_parent_inverse"][key] is True for key in
                 ("complete_forward", "complete_position_inverse", "complete_global_inverse")),
             "whole receiving-source literal inverse and both full unaffected parent populations")
        protected = proof["complete_protected_parent_dependency_closures"]
        closure = proof["complete_current_F32_dependency_closure"]
        support = proof["complete_Owner_and_RNG_support"]
        need(set(protected) == set(ledger["protected_full_closure_roots"])
             and all(value["all_current_parent_bodies_and_edges_unchanged"] is True
                     for value in protected.values())
             and closure["original_donor_reachable_count"] == 685
             and closure["current_reachable_count"] == 694
             and sorted(closure["changed_complete_dependencies"]) ==
                 sorted(ledger["current_F32_transitive_changes"])
             and closure["added_reachable_dependencies"] ==
                 ["runtime:" + name for name in ledger["new_F32_reachable_dependencies"]]
             and closure["removed_reachable_dependencies"] ==
                 ["runtime:" + name for name in ledger["removed_F32_reachable_dependencies"]]
             and closure["every_other_shared_complete_dependency_byte_identical"] is True
             and closure["donor_numerical_qualification_transferred"] is False
             and support["complete_support_unit_sources_unchanged"] is True
             and support["all_owner_import_bodies_and_full_ABIs_unchanged"] is True
             and len(support["complete_owner_imports"]) == 19,
             "whole current protected dependency closures and all original support import ABIs")
        call_audit = proof["complete_current_native_SSA_and_call_audit"]
        need(call_audit["functions"] == 2483 and call_audit["unique_ssa"] is True
             and call_audit["full_call_arity"] is True
             and len(proof["complete_current_CFG"]) == 2483
             and all(not value["unreachable"] for value in proof["complete_current_CFG"].values())
             and set(proof["complete_F32_mode_SSA_and_call_types"]) ==
                 set(ledger["mode_changed_functions"] + ledger["mode_added_functions"])
             and proof["complete_deterministic_partition"] == ledger["expected_partition"]
             and proof["units"] == 44 and proof["core_units"] == 42,
             "every complete current function, CFG, call ABI and deterministic source unit")
        need(all(proof[key] is True for key in
                 ("complete_fixed_actual2440_anchor", "all_original_native_branch_APIs_reexecuted",
                  "both_complete_parent_sources_independently_reconstructed",
                  "all_newer_parent_numeric_and_layout_bodies_byte_identical", "source_only"))
             and all(proof[key] is False for key in
                 ("old_outer_cold_admission_reexecuted", "original_frozen_source_files_modified",
                  "old_failed_build_or_numerical_verdicts_reclassified",
                  "numerical_predicates_or_native_resource_limits_changed",
                  "native_built", "native_executed", "actual_Torch_executed",
                  "old_numerical_qualification_transferred", "runtime_qualified",
                  "full_pytorch_rewrite_complete"))
             and proof["public_qualification"] == "HOLD"
             and proof["required_same_image_tests"] == ledger["required_same_image_tests"],
             "the complete source result carries no old cold or numerical qualification")
        donor_proof = proof["complete_F32_mode_and_wire_donor_admission"]
        mode_proof = donor_proof["complete_factory_mode_source_admission"]
        need(mode_proof["source"] == MODE_PARENT
             and mode_proof["original_source"] == COMMON and mode_proof["functions"] == 2452
             and mode_proof["unchanged_original_functions"] == 2439
             and mode_proof["changed_original_functions"] == ["backward_command"]
             and len(mode_proof["added_functions"]) == 12
             and mode_proof["status"] == "PASS_COMPLETE_F32_EXPLICIT_FACTORY_MODE_SOURCE_AND_INVERSES"
             and mode_proof["complete_whole_source_inverse"]["complete_forward"] is True
             and mode_proof["complete_whole_source_inverse"]["complete_position_inverse"] is True
             and mode_proof["complete_whole_source_inverse"]["complete_global_inverse"] is True,
             "entire executed original2452 source constructor and all original body inverses")
        need(identity(inputs[donor]) == DONOR and donor_proof["source"] == DONOR
             and donor_proof["original_source"] == COMMON and donor_proof["parent_source"] == MODE_PARENT
             and donor_proof["functions"] == 2454 and donor_proof["parent_functions"] == 2440
             and donor_proof["mode_parent_functions"] == 2452
             and donor_proof["unchanged_original_functions"] == 2438
             and donor_proof["unchanged_mode_parent_functions"] == 2451
             and donor_proof["changed_original_functions"] == ["backward_command", "command"]
             and donor_proof["added_functions"] == mode_proof["added_functions"] +
                 ["f32_factory_modes_previous_command", "f32_factory_modes_wire_backward"]
             and len(donor_proof["added_functions"]) == 14
             and donor_proof["status"] == "PASS_COMPLETE_F32_EXPLICIT_FACTORY_MODE_WIRE_SOURCE_AND_INVERSES"
             and donor_proof["schema"] == "heptatorch.f32-factory-mode-transport.source-admission.v1"
             and proof["inputs"][str(ROOT / "tools/current_runtime/f32_factory_mode_transport_v1/compose.py")] ==
                 PINS["tools/current_runtime/f32_factory_mode_transport_v1/compose.py"]
             and donor_proof["complete_mode_parent_constructor"] == PINS["tools/current_runtime/f32_factory_explicit_modes_v1/compose.py"]
             and donor_proof["complete_wire_bodies"] == PINS["tools/current_runtime/f32_factory_mode_transport_v1/changes.hepta"]
             and all(donor_proof[key][field] is True
                     for key in ("complete_wire_source_inverse", "complete_whole_source_inverse")
                     for field in ("complete_forward", "complete_position_inverse", "complete_global_inverse"))
             and donor_proof["wire_record"] == dict(words=8, bytes=64, opcode=60012, version=1, action=1,
                 fields=["opcode", "version", "action", "public_handle", "optional_seed_handle",
                         "retain_graph", "deterministic_algorithms", "fill_uninitialized_memory"],
                 boolean_words=[5, 6, 7], actual_response_opcode=60012)
             and all(donor_proof[key] is True for key in (
                 "unchanged_original_entry_frame_Owner_transaction_and_post_command_sync",
                 "unchanged_original221_handlers", "original_Owner_layout_unchanged",
                 "no_new_Owner_mode_state", "no_new_allocator_or_Version_writes")),
             "entire executed2454 wire source, full2452 and2440 inverses and explicit per-call protocol")
        need(proof["default_factory_mode_flags"] == donor_proof["default_flags"]
             and proof["wire_record"] == donor_proof["wire_record"],
             "current exact default modes and eight-word explicit protocol")
        execute("partition", [*common,
            ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py",
            "--runtime", output / "composed/aggregate.hepta",
            "--rng", ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta",
            "--owners", ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta",
            "--name", PROFILE, "--prefix", PREFIX, "--output", output / "source"], 600)
        manifest_raw = read(output / "source/manifest.json")
        manifest = json.loads(manifest_raw)
        need(len(manifest["units"]) == 44 and manifest["runtime"]["sha256"] == CURRENT["sha256"],
             "all44 complete independently compiled source units")
        expected_units = proof["complete_deterministic_partition"]["units"]
        need(len(expected_units) == len(manifest["units"])
             and all(entry["name"] == expected["name"] and
                 identity(read(output / "source" / entry["path"])) ==
                     dict(bytes=expected["bytes"], sha256=expected["sha256"])
                 for entry, expected in zip(manifest["units"], expected_units)),
             "the independent partition reproduces all44 complete admitted source units")
        cold, objects, images = [], [], []
        for label in ("cold-a", "cold-b"):
            execute(label, [*common, ROOT / "tools/current_runtime/linker_image16_v1/portable.py",
                "--manifest", output / "source/manifest.json", "--source-root", output / "source",
                "--compiler", compiler, "--linker", linker, "--output", output / label], 7200)
            raw = read(output / label / "build.json")
            actual = json.loads(raw)
            need(actual["schema"] == "heptatorch.complete-runtime-build.v1"
                 and actual["status"] == "PASS_NATIVE_BUILD_ONLY"
                 and actual["all_inputs_unchanged"] is True
                 and actual["objects_reused"] is False
                 and actual["result_executable_executed"] is False
                 and actual["functions"] == 2483 and actual["units_planned"] == 44
                 and actual["source_sha256"] == CURRENT["sha256"]
                 and actual["compiler_sha256"] == COMPILER and actual["linker_sha256"] == LINKER
                 and actual["link_exit"] == 0 and len(actual["units"]) == 44
                 and len(actual["processes"]) == 45
                 and all(row["exit_code"] == 0 and row["stdout_EOF"] is True
                         and row["stderr_EOF"] is True and row["stderr_bytes"] == 0
                         and not row.get("timed_out", False) for row in actual["processes"]),
                 "all44 complete cold compiles plus native link preserve every original process gate")
            image = read(output / label / "heptatorch")
            need(identity(image) == dict(bytes=actual["native_bytes"], sha256=actual["native_sha256"])
                 and stat.S_IMODE((output / label / "heptatorch").stat().st_mode) == 0o500,
                 "actual entire native image and original executable mode")
            complete_objects = []
            for entry, unit in zip(manifest["units"], actual["units"]):
                raw_source = read(output / "source" / entry["path"])
                obj = read(output / label / (entry["name"] + ".o"))
                need(entry["name"] == unit["name"] and identity(raw_source)["sha256"] ==
                     entry["sha256"] == unit["source_sha256"]
                     and identity(obj) == dict(bytes=unit["object_bytes"], sha256=unit["object_sha256"]),
                     "every actual complete source and native object")
                complete_objects.append(obj)
            objects.append(complete_objects)
            images.append(image)
            cold.append(actual)
            report.setdefault("cold_builds", []).append(dict(label=label, report=identity(raw),
                source_sha256=actual["source_sha256"], native=identity(image),
                units=actual["units"], stack=actual["stack"], limits=actual["limits"]))
            save()
        need(objects[0] == objects[1] and images[0] == images[1]
             and cold[0]["units"] == cold[1]["units"] and cold[0]["stack"] == cold[1]["stack"]
             and cold[0]["limits"] == cold[1]["limits"],
             "all44 whole objects, both whole native images and complete stack records reproduce")
        need(read(output / "source/manifest.json") == manifest_raw
             and read(output / "composed/source-admission.json") == proof_raw
             and read(output / "composed/aggregate.hepta") == source,
             "complete source and admission outputs unchanged after both cold builds")
        for path, raw in inputs.items():
            need(read(path) == raw and read(output / snapshots[str(path)]["path"]) == raw,
                 "every whole input and snapshot unchanged")
        report.update(status="PASS_COMPLETE2483_F32_MODE_UNION_TWO_COLD_BUILDS_ONLY",
            all_inputs_unchanged=True, complete_inputs=snapshots, complete_source_admission=identity(proof_raw),
            manifest=identity(manifest_raw), native=identity(images[0]), complete_object_count=44,
            complete_objects_and_native_reproduced=True, native_tool_processes=90,
            complete_original_portable_source_object_stack_and_process_predicates_executed=True,
            default_flags=proof["default_factory_mode_flags"], wire_record=proof["wire_record"],
            complete_fixed_source_count=len(proof["inputs"]),
            complete_current_ancestry_and_dependency_predicates_executed=True,
            compose_host_timeout_seconds=7200, native_resource_limits_changed=False,
            runtime_qualified=False)
    except BaseException:
        report["traceback"] = traceback.format_exc()
        raise
    finally:
        report["complete_inputs"] = snapshots
        save()
    print(json.dumps({key: report[key] for key in
        ("status", "functions", "native", "complete_object_count", "native_tool_processes",
         "default_flags", "runtime_qualified", "public_qualification")}, sort_keys=True))


if __name__ == "__main__":
    main()
