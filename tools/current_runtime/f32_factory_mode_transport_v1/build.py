#!/usr/bin/env python3
"""Build the complete explicit per-call mode-wire2454 source twice with the fixed native tools."""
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
    }
}
PARENT = {"bytes": 7567571, "sha256": "c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e"}
MODE_PARENT = {"bytes": 7653654, "sha256": "8383f0c7d5ce8d3075f41dc0ab4414ab8dd575b3367dbbe71ddb48bf3f87f3cd"}
CURRENT = {"bytes": 7659142, "sha256": "34f2f0db30150564b197f834841b85e131e6f729de03b1103ba9dd7fc0362314"}
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
PREFIX = "hiaf32factorymodetransport"
PROFILE = "f32-factory-mode-transport2454-v1"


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
    args = parser.parse_args()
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
    report = dict(schema="heptatorch.f32-factory-mode-transport.cold-build.v1", status="FAIL",
        profile=PROFILE, processes=processes, compiler_sha256=COMPILER, linker_sha256=LINKER,
        source=CURRENT, original_source=PARENT, functions=2454, parent_functions=2440,
        mode_parent_source=MODE_PARENT, mode_parent_functions=2452,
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
        compiler_raw, linker_raw = bind(compiler), bind(linker)
        need(identity(compiler_raw)["sha256"] == COMPILER and identity(linker_raw)["sha256"] == LINKER,
             "same exact native compiler and independent image16 linker")
        common = [sys.executable, "-I", "-S", "-B"]
        execute("compose", [*common, HERE / "compose.py", "--parent", parent,
            "--rng", ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta",
            "--owners", ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta",
            "--output", output / "composed"], 600)
        source = read(output / "composed/aggregate.hepta")
        proof_raw = read(output / "composed/source-admission.json")
        proof = json.loads(proof_raw)
        mode_proof = proof["complete_factory_mode_source_admission"]
        need(mode_proof["source"] == MODE_PARENT
             and mode_proof["original_source"] == PARENT and mode_proof["functions"] == 2452
             and mode_proof["unchanged_original_functions"] == 2439
             and mode_proof["changed_original_functions"] == ["backward_command"]
             and len(mode_proof["added_functions"]) == 12
             and mode_proof["status"] == "PASS_COMPLETE_F32_EXPLICIT_FACTORY_MODE_SOURCE_AND_INVERSES"
             and mode_proof["complete_whole_source_inverse"]["complete_forward"] is True
             and mode_proof["complete_whole_source_inverse"]["complete_position_inverse"] is True
             and mode_proof["complete_whole_source_inverse"]["complete_global_inverse"] is True,
             "entire executed original2452 source constructor and all original body inverses")
        need(identity(source) == CURRENT and proof["source"] == CURRENT
             and proof["original_source"] == PARENT and proof["parent_source"] == MODE_PARENT
             and proof["functions"] == 2454 and proof["parent_functions"] == 2440
             and proof["mode_parent_functions"] == 2452
             and proof["unchanged_original_functions"] == 2438
             and proof["unchanged_mode_parent_functions"] == 2451
             and proof["changed_original_functions"] == ["backward_command", "command"]
             and proof["added_functions"] == mode_proof["added_functions"] +
                 ["f32_factory_modes_previous_command", "f32_factory_modes_wire_backward"]
             and len(proof["added_functions"]) == 14
             and proof["status"] == "PASS_COMPLETE_F32_EXPLICIT_FACTORY_MODE_WIRE_SOURCE_AND_INVERSES"
             and proof["schema"] == "heptatorch.f32-factory-mode-transport.source-admission.v1"
             and proof["constructor"] == PINS["tools/current_runtime/f32_factory_mode_transport_v1/compose.py"]
             and proof["complete_mode_parent_constructor"] == PINS["tools/current_runtime/f32_factory_explicit_modes_v1/compose.py"]
             and proof["complete_wire_bodies"] == PINS["tools/current_runtime/f32_factory_mode_transport_v1/changes.hepta"]
             and all(proof[key][field] is True
                     for key in ("complete_wire_source_inverse", "complete_whole_source_inverse")
                     for field in ("complete_forward", "complete_position_inverse", "complete_global_inverse"))
             and proof["wire_record"] == dict(words=8, bytes=64, opcode=60012, version=1, action=1,
                 fields=["opcode", "version", "action", "public_handle", "optional_seed_handle",
                         "retain_graph", "deterministic_algorithms", "fill_uninitialized_memory"],
                 boolean_words=[5, 6, 7], actual_response_opcode=60012)
             and all(proof[key] is True for key in (
                 "unchanged_original_entry_frame_Owner_transaction_and_post_command_sync",
                 "unchanged_original221_handlers", "original_Owner_layout_unchanged",
                 "no_new_Owner_mode_state", "no_new_allocator_or_Version_writes")),
             "entire executed2454 wire source, full2452 and2440 inverses and explicit per-call protocol")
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
                 and actual["functions"] == 2454 and actual["units_planned"] == 44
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
        report.update(status="PASS_COMPLETE2454_EXPLICIT_FACTORY_MODE_WIRE_TWO_COLD_BUILDS_ONLY",
            all_inputs_unchanged=True, complete_inputs=snapshots, complete_source_admission=identity(proof_raw),
            manifest=identity(manifest_raw), native=identity(images[0]), complete_object_count=44,
            complete_objects_and_native_reproduced=True, native_tool_processes=90,
            complete_original_portable_source_object_stack_and_process_predicates_executed=True,
            default_flags=proof["default_flags"], wire_record=proof["wire_record"], runtime_qualified=False)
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
