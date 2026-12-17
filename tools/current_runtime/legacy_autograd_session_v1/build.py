#!/usr/bin/env python3
"""Build the exact legacy-session candidate twice with every original native tool and artifact gate."""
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
    "tools/current_runtime/linker_image16_v1/native-lock.json": {
        "bytes": 1029,
        "sha256": "90d5519167fe7b80102fd1cb36024d53a926f415b8b0154754f0a9014d98ec38"
    },
    "tools/stack_budget/inspect_stack.py": {
        "bytes": 4962,
        "sha256": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
    },
    "tools/current_runtime/public_leaf_canonical_handle_v1/compose.py": {
        "bytes": 10773,
        "sha256": "cb35defe0d2926719255deb0699402a3430ca64e59219c03e0358da5cf600f95"
    },
    "tools/current_runtime/public_leaf_canonical_handle_v1/source-edits.json": {
        "bytes": 28465,
        "sha256": "428851e9c096d15551438f1003a7fb83f5d92b7f77d7cf9dd5d30fcefa62452c"
    },
    "tools/current_runtime/public_leaf_canonical_handle_v1/leaf_enable.hepta": {
        "bytes": 1590,
        "sha256": "d276b12b6394866333f1031572d235fadabfab341c527f916f9623e09fe7f4cb"
    },
    "tools/current_runtime/legacy_autograd_session_v1/compose.py": {
        "bytes": 22562,
        "sha256": "43c8f3734c1ca9e74fa6bce63443628b96c3b11b67842fa44aaaf5120903323c"
    },
    "tools/current_runtime/legacy_autograd_session_v1/source-edits.json": {
        "bytes": 96416,
        "sha256": "16ceac2c37761447d4c440993d7f1f7000c07db6f39eb5c0dbb146c33bdf6e7e"
    },
    "tools/current_runtime/legacy_autograd_session_v1/gateways.hepta": {
        "bytes": 9050,
        "sha256": "ae4085b805973cba1a0335d976f2be50a7c5c0d6f1322ef7f247911206ed8674"
    },
    "tools/current_runtime/unified_autograd_v1/gateways.hepta": {
        "bytes": 20427,
        "sha256": "e6e679044d2f123cb79e68c9e3e7a94c02828e71f4262f27a0ca4852333d540c"
    },
    "tests/unified_autograd_isolation_v1/run.py": {
        "bytes": 25073,
        "sha256": "e88ae70119673dafd05104bedd28f5459cd4028ed8e3903a1010bc4f40dc2d12"
    }
}
PARENT = {"bytes":7734059,"sha256":"43783e6332706cbf05d57f882d552b915d7a479070c93e752041e019709b7284"}
CURRENT = {"bytes":7743169,"sha256":"2bd388dfd441f404dcd34a5dee007242d2fb6b3c1f6417032a39d6c407b35552"}
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
PREFIX = "hialegacysession"
PROFILE = "legacy-autograd-session2487-v1"
SOURCES = {"2487": {"parent": PARENT, "candidate": CURRENT}}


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
    for name in ("parent", "compiler", "linker", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--side", choices=("parent", "candidate"), required=True)
    parser.add_argument("--profile", choices=("2487",), required=True)
    args = parser.parse_args()
    original_expected = SOURCES[args.profile]["parent"]
    candidate_expected = SOURCES[args.profile]["candidate"]
    selected = original_expected if args.side == "parent" else candidate_expected
    functions = 2483 if args.side == "parent" else 2487
    profile = PROFILE
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "complete host invocation requires -I -S -B and assertions")
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
         "fixed CPython3.12 host")
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "fresh canonical output directory")
    parent, compiler, linker = (path.resolve(strict=True) for path in
                                (args.parent, args.compiler, args.linker))
    output.mkdir(parents=True, exist_ok=False)
    (output / "processes").mkdir()
    (output / "inputs").mkdir()
    inputs, snapshots, processes = {}, {}, []
    report = dict(schema="heptatorch.legacy-autograd-session.cold-build.v1", status="FAIL",
        profile=profile, selected_parent_profile="canonical2483", processes=processes,
        compiler_sha256=COMPILER, linker_sha256=LINKER,
        source=selected, original_source=original_expected, candidate_source=candidate_expected,
        side=args.side, functions=functions, parent_functions=2483,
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
        bind(parent, original_expected)
        compiler_raw, linker_raw = bind(compiler), bind(linker)
        need(identity(compiler_raw)["sha256"] == COMPILER and identity(linker_raw)["sha256"] == LINKER,
             "same exact native compiler and independent image16 linker")
        common = [sys.executable, "-I", "-S", "-B"]
        execute("compose", [*common, HERE / "compose.py",
            "--source", parent, "--output", output / "composed"], 600)
        candidate = read(output / "composed/aggregate.hepta")
        archived_parent = read(output / "composed/parent2483.hepta")
        source_path = output / "composed" / ("parent2483.hepta" if args.side == "parent" else "aggregate.hepta")
        source = read(source_path)
        proof_raw = read(output / "composed/source-admission.json")
        proof = json.loads(proof_raw)
        need(identity(candidate) == candidate_expected and identity(archived_parent) == original_expected
             and archived_parent == read(parent) and identity(source) == selected
             and proof["source"] == candidate_expected and proof["original_source"] == original_expected
             and proof["functions"] == 2487 and proof["unchanged_function_count"] == 2480
             and proof["status"] == "PASS_COMPLETE_LEGACY_SESSION_SOURCE_ONLY"
             and proof["schema"] == "heptatorch.canonical2483.legacy-autograd-session.source-admission.v1"
             and proof["profile"] == PROFILE
             and proof["complete_source_ledger"] == PINS["tools/current_runtime/legacy_autograd_session_v1/source-edits.json"]
             and proof["complete_gateways"] == PINS["tools/current_runtime/legacy_autograd_session_v1/gateways.hepta"]
             and len(proof["complete_unchanged_functions"]) == 2480
             and len(proof["complete_original_body_aliases"]) == 3
             and len(proof["typed_gateway_bodies"]) == 4
             and proof["changed_functions"] == ["entry", "command", "state_header"]
             and proof["appended_functions"] == ["legacy2483_frame_family", "legacy2483_previous_entry",
                 "legacy2483_previous_command", "legacy2483_previous_state_header"]
             and proof["legacy_version"] == 1 and proof["legacy_selector_offset"] == 4088
             and proof["legacy_committed_values"] == [0, 217, 220]
             and all(proof[key] is True for key in ("full_forward", "full_position_inverse",
                 "full_global_inverse", "new_version_and_explicit_mixed_routes_excluded"))
             and all(proof[key] is False for key in ("numeric_and_current_dispatch_bodies_changed",
                 "allocator_and_Owner_transaction_bodies_changed", "old_tests_or_expected_errors_changed",
                 "original_failure_reclassified", "native_compiler_executed", "native_executed", "Torch_executed",
                 "previous_qualification_transferred", "backward422_qualified",
                 "current_new_routes_regression_qualified", "public_acceptance_promoted")),
             "both complete sources, all four whole edits/inverses, version boundary and unchanged native contracts")
        leaf = proof["original_canonical_leaf_source_admission"]
        need(leaf["source"] == original_expected and leaf["functions"] == 2483
             and leaf["original_source"] == dict(bytes=7733851,
                 sha256="d745b998427b33386b01593388d62e1063370975f150283bf915ff4e4cc85cb0")
             and leaf["unchanged_function_count"] == 2482
             and leaf["status"] == "SOURCE_ONLY_CANONICAL_LEAF_HANDLE_DERIVED"
             and leaf["schema"] == "heptatorch.public-leaf-canonical-handle.source-admission.v1"
             and leaf["profile"] == "public_leaf_canonical_handle_2483"
             and leaf["complete_source_ledger"] == PINS["tools/current_runtime/public_leaf_canonical_handle_v1/source-edits.json"]
             and leaf["complete_replacement"] == PINS["tools/current_runtime/public_leaf_canonical_handle_v1/leaf_enable.hepta"]
             and len(leaf["local_edits"]) == 3 and len(leaf["whole_source_edits"]) == 1
             and len(leaf["complete_unchanged_functions"]) == 2482
             and len(leaf["complete_leaf_dependencies"]) == 28
             and list(leaf["complete_direct_callers"]) == ["u1524_rankn_leaf_command"]
             and all(leaf[key] is True for key in ("whole_forward", "whole_position_inverse",
                 "whole_global_inverse", "original_validation_and_requires_grad_write_preserved"))
             and all(leaf[key] is False for key in ("Owner_layout_changed", "Owner_header_fields_added",
                 "function_arity_changed", "command_format_or_version_changed", "host_response_projection_used",
                 "transaction_or_post_sync_changed", "compiler_executed", "native_executed", "Torch_executed",
                 "saved_failure_cause_confirmed", "previous_qualification_transferred", "runtime_qualified")),
             "whole original canonical leaf constructor and every original complete source predicate retained")
        for name in ("compose.py", "source-edits.json", "gateways.hepta"):
            relative = "tools/current_runtime/legacy_autograd_session_v1/" + name
            need(proof["producer"][name] == PINS[relative]
                 and read(output / "composed/producer" / name) == read(ROOT / relative),
                 "complete actual constructor inputs archived without substitution")
        execute("partition", [*common,
            ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py",
            "--runtime", source_path,
            "--rng", ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta",
            "--owners", ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta",
            "--name", profile, "--prefix", PREFIX, "--output", output / "source"], 600)
        manifest_raw = read(output / "source/manifest.json")
        manifest = json.loads(manifest_raw)
        need(len(manifest["units"]) == 44 and manifest["runtime"]["sha256"] == selected["sha256"],
             "all44 complete independently compiled source units")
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
                 and actual["functions"] == functions and actual["units_planned"] == 44
                 and actual["source_sha256"] == selected["sha256"]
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
             and read(source_path) == source
             and read(output / "composed/aggregate.hepta") == candidate
             and read(output / "composed/parent2483.hepta") == archived_parent,
             "complete source and admission outputs unchanged after both cold builds")
        for path, raw in inputs.items():
            need(read(path) == raw and read(output / snapshots[str(path)]["path"]) == raw,
                 "every whole input and snapshot unchanged")
        report.update(status="PASS_COMPLETE_LEGACY_SESSION_SIDE_TWO_COLD_BUILDS_ONLY",
            all_inputs_unchanged=True, complete_inputs=snapshots, complete_source_admission=identity(proof_raw),
            manifest=identity(manifest_raw), native=identity(images[0]), complete_object_count=44,
            complete_objects_and_native_reproduced=True, native_tool_processes=90,
            complete_original_portable_source_object_stack_and_process_predicates_executed=True,
            selected_source_path=str(source_path), complete_source_proof=proof,
            saved_failure_cause_confirmed=False, runtime_qualified=False)
    except BaseException:
        report["traceback"] = traceback.format_exc()
        raise
    finally:
        report["complete_inputs"] = snapshots
        save()
    print(json.dumps({key: report[key] for key in
        ("status", "functions", "native", "complete_object_count", "native_tool_processes",
         "side", "runtime_qualified", "public_qualification")}, sort_keys=True))


if __name__ == "__main__":
    main()
