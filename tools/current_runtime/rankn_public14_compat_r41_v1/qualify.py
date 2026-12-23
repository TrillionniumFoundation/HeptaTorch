#!/usr/bin/env python3
"""Run unchanged layout16 and graph20 observations with the fixed public 14-module client."""
import argparse
import copy
import hashlib
import json
import math
import os
from pathlib import Path
import stat
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
CLIENT_INDEX = {"bytes": 1786, "sha256": "2413343137089f0d7a167cafe6be82bb65ec74b19f538119a54678d0b6c88b3d"}
SUPERVISOR = {"bytes": 29904, "sha256": "6ac8543ead72b7271e0212ea3663fd27b2ee817d541e43062749219b4d300d39"}
GROUPS = (
    ("layout16", "rankn_mul_layout_r41_v1", "NATIVE_INPUTS.json", 16,
     {"bytes": 3599, "sha256": "de09090014453e7d82e1037cd723626a9b7829b1015b1f41471ddef0f8d81b09"},
     {"bytes": 19221, "sha256": "b1c24d9bb5eba685a03e876ef398e839fbc84433d1f604e878186330f01c262c"}),
    ("graph20", "rankn_mul_graph_r41_v1", "GRAPH20_NATIVE_INPUTS.json", 20,
     {"bytes": 4488, "sha256": "5a0d09950a6a2893187538cdc404326a1e0c1772a966c2ff5a4fce0ed851f10f"},
     {"bytes": 20397, "sha256": "d119d8c9ececf02e35179519773c5bc22f8b1aabccb63c5672f9301611aac9ab"}),
)
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
          "st_size", "st_mtime_ns", "st_ctime_ns")
BEFORE = 'need(len(client_pins) == 13, "exact complete 13-module current client")'
AFTER = 'need(len(client_pins) == 14, "exact complete 14-module public client")'


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def put(path, raw, mode=0o600):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    path.chmod(mode)
    need(path.read_bytes() == raw, "write/readback: " + str(path))


def read(path, watched, expected=None):
    first = path.lstat()
    need(path.is_absolute() and stat.S_ISREG(first.st_mode) and first.st_nlink == 1,
         "absolute single regular input inode: " + str(path))
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(all(getattr(first, k) == getattr(opened, k) for k in FIELDS), "opened input identity")
        raw = stream.read()
        final = os.fstat(stream.fileno())
    physical = {k: str(getattr(final, k)) for k in FIELDS}
    need(physical == {k: str(getattr(first, k)) for k in FIELDS}
         == {k: str(getattr(path.lstat(), k)) for k in FIELDS}, "stable complete input read")
    record = dict(pin(raw), physical=physical)
    if expected is not None:
        need(pin(raw) == {k: expected[k] for k in ("bytes", "sha256")}, "fixed input: " + str(path))
    need(str(path) not in watched or watched[str(path)] == record, "input remains physically unchanged")
    watched[str(path)] = record
    return raw


def supervise(owner, directory, argv, timeout):
    directory.mkdir(parents=True, exist_ok=False)
    put(directory / "request.json", encode({"argv": argv, "timeout_seconds": timeout}))
    with (directory / "stdout").open("xb") as stdout, (directory / "stderr").open("xb") as stderr:
        receipt = owner.supervise(argv, stdout, stderr, timeout)
    put(directory / "supervision.json", encode(receipt))
    closed = stdout.closed and stderr.closed
    clean = receipt.get("timed_out") is False and all(receipt.get(k) is True for k in (
        "cleanup_complete", "all_owned_children_reaped", "supervisor_reaped",
        "all_child_stream_descriptors_closed", "receipt_pipe_eof"))
    result = {"exit_code": receipt.get("exit_code"), "owned_process_cleanup_complete": clean,
              "entry_streams_closed": closed,
              "stdout": pin((directory / "stdout").read_bytes()),
              "stderr": pin((directory / "stderr").read_bytes()),
              "supervision": pin((directory / "supervision.json").read_bytes())}
    put(directory / "process.json", encode(result))
    need(clean and closed, "complete owned-process and stream cleanup")
    return result


def binding(original_directory, destination, index_name, index_raw, resources):
    raw = resources["native.py"]
    text = raw.decode()
    need(text.count(BEFORE) == 1 and AFTER not in text, "exact one original module-count guard")
    bound = text.replace(BEFORE, AFTER).encode()
    need(bound.decode().replace(AFTER, BEFORE).encode() == raw, "complete controller byte inverse")
    compile(bound, str(destination / "resources/native.py"), "exec")
    original_index = json.loads(index_raw)
    need(encode(original_index) == index_raw, "original index canonical byte representation")
    index = copy.deepcopy(original_index)
    need(index["files"]["native.py"] == pin(raw), "original controller resource pin")
    index["files"]["native.py"] = pin(bound)
    new_index_raw = encode(index)
    inverse = copy.deepcopy(index)
    inverse["files"]["native.py"] = pin(raw)
    need(encode(inverse) == index_raw, "complete resource-index byte inverse")
    destination.mkdir(parents=True, exist_ok=False)
    put(destination / "original-native.py", raw)
    put(destination / "original-index.json", index_raw)
    for name, content in resources.items():
        put(destination / "resources" / name, bound if name == "native.py" else content,
            stat.S_IMODE((original_directory / name).stat().st_mode))
    put(destination / "resources" / index_name, new_index_raw)
    proof = {
        "schema": "heptatorch.public14-frozen-controller-binding.v1",
        "original_controller": pin(raw), "bound_controller": pin(bound),
        "original_resource_index": pin(index_raw), "bound_resource_index": pin(new_index_raw),
        "change": {"before": BEFORE, "after": AFTER, "count": 1},
        "full_original_controller_byte_inverse": True,
        "full_original_resource_index_byte_inverse": True,
        "only_changed_resource_pin": "native.py",
        "all_other_original_resource_bytes_unchanged": True,
        "observer_reference_values_layout_identity_lifetime_and_replay_unchanged": True}
    for name, content in resources.items():
        if name != "native.py":
            need((destination / "resources" / name).read_bytes() == content, "unchanged copied resource")
    put(destination / "BINDING.json", encode(proof))
    return destination / "resources/native.py", proof


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("repository", "client", "native", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--expected-image-sha256", required=True)
    parser.add_argument("--timeout", type=float, default=900)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized isolated python -I -S -B")
    need(math.isfinite(args.timeout) and args.timeout > 0, "positive finite timeout")
    need(all(getattr(args, n).is_absolute() for n in ("repository", "client", "native", "output")),
         "all paths must be absolute")
    repository = args.repository.resolve(strict=True)
    client = args.client.resolve(strict=True)
    native = args.native.resolve(strict=True)
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    watched, results, setup_errors = {}, [], []
    client_index, image_pin, native_products = {}, None, {}
    try:
        read(Path(__file__).resolve(), watched)
        client_index = json.loads(read(HERE / "CURRENT14_CLIENT_INDEX.json", watched, CLIENT_INDEX))
        need(len(client_index) == 14 and set(p.name for p in (client / "heptatorch").iterdir())
             == set(client_index), "exact public 14-module set")
        for name, expected in client_index.items():
            read(client / "heptatorch" / name, watched, expected)
        for name in ("heptatorch", "runtime.hepta", "manifest.json", "build.json"):
            native_products[name] = pin(read(native / name, watched))
        image_pin = native_products["heptatorch"]
        need(image_pin["sha256"] == args.expected_image_sha256, "explicit native image identity")
        build = json.loads((native / "build.json").read_bytes())
        need(build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["functions"] == 3968
             and len(build["units"]) == 43 and len(build["processes"]) == 44
             and build["objects_reused"] is False, "fixed cumulative native build profile")
        need(build["native_sha256"] == image_pin["sha256"]
             and build["native_bytes"] == image_pin["bytes"]
             and build["source_sha256"] == native_products["runtime.hepta"]["sha256"]
             and build["manifest_sha256"] == native_products["manifest.json"]["sha256"],
             "build manifest matches actual image and source bytes")
        source = repository / "tools/current_runtime/grad_owned_f64_dag_r39_v1/process_supervisor.py"
        raw = read(source, watched, SUPERVISOR)
        owner = types.ModuleType("public14_frozen_owned_supervisor")
        owner.__file__ = str(source)
        exec(compile(raw, str(source), "exec"), owner.__dict__)
        prepared = []
        for name, package, index_name, count, index_pin, runner_pin in GROUPS:
            directory = repository / "tools/current_runtime" / package
            index_raw = read(directory / index_name, watched, index_pin)
            index = json.loads(index_raw)
            resources = {}
            for path, expected in index["files"].items():
                need(not Path(path).is_absolute() and ".." not in Path(path).parts, "contained resource")
                resources[path] = read(directory / path, watched, expected)
            need(pin(resources["native.py"]) == runner_pin, "complete original frozen controller")
            prepared.append((name, directory, index_name, count, index_raw, resources))
        put(output / "inputs-before.json", encode(watched))
        put(output / "request.json", encode({
            "argv": sys.argv, "client": str(client), "client_index": client_index,
            "native": str(native), "products": native_products, "supervisor": SUPERVISOR,
            "scope": "Only the complete client module-count binding changes; all frozen observations remain exact.",
            "original_module_binding_failure_must_be_preserved_before_adaptation": True}))
        for name, directory, index_name, count, index_raw, resources in prepared:
            row = {"name": name, "cases": count, "status": "FAIL", "passed": 0, "failed": count}
            results.append(row)
            try:
                rejected_output = output / (name + "-original-refusal-output")
                original_argv = [sys.executable, "-I", "-S", "-B", str(directory / "native.py"),
                                 "--client", str(client), "--binary", str(native / "heptatorch"),
                                 "--expected-image-sha256", args.expected_image_sha256,
                                 "--output", str(rejected_output)]
                refusal_dir = output / (name + "-original-module-binding")
                refusal = supervise(owner, refusal_dir, original_argv, args.timeout)
                error_text = (refusal_dir / "stderr").read_text()
                row["original_binding_refusal"] = refusal
                need(refusal["exit_code"] == 1
                     and "AssertionError: exact complete 13-module current client" in error_text
                     and not rejected_output.exists(), "preserved original pre-observer module-count refusal")
                row["original_binding_refusal"]["status"] = "ORIGINAL_MODULE_BINDING_REFUSAL_PRESERVED"
                runner, proof = binding(directory, output / "bindings" / name, index_name, index_raw, resources)
                for path in sorted(runner.parent.parent.rglob("*")):
                    if path.is_file():
                        read(path, watched)
                row["binding"] = proof
                target = output / (name + "-public14")
                argv = [sys.executable, "-I", "-S", "-B", str(runner),
                        "--client", str(client), "--binary", str(native / "heptatorch"),
                        "--expected-image-sha256", args.expected_image_sha256,
                        "--output", str(target)]
                process = supervise(owner, output / (name + "-public14-supervision"), argv, args.timeout)
                row["process"] = process
                report_raw = (target / "report.json").read_bytes()
                report = json.loads(report_raw)
                row["report"] = pin(report_raw)
                row["report_path"] = str(target / "report.json")
                for key in ("passed", "failed", "lifetime_passed", "wire_replay_passed",
                            "semantic_differences", "complete_population"):
                    row[key] = report[key]
                need(process["exit_code"] == 0 and report["status"] == "PASS"
                     and report["cases"] == report["passed"] == count
                     and report["failed"] == report["semantic_differences"] == 0
                     and report["lifetime_passed"] == report["wire_replay_passed"] == count
                     and report["complete_population"] is True and report["all_inputs_unchanged"] is True,
                     "complete original frozen population, exact effects, lifetime and replay")
                need(report["client"] == client_index and report["image"] == image_pin
                     and report["runner"] == pin(runner.read_bytes()), "actual fixed public client and native products")
                row["status"] = "PASS"
            except BaseException as error:
                row["error"] = {"type": type(error).__name__, "message": str(error),
                                "traceback": traceback.format_exc()}
    except BaseException as error:
        setup_errors.append({"type": type(error).__name__, "message": str(error),
                             "traceback": traceback.format_exc()})
    after, input_errors = {}, []
    for name, before in watched.items():
        try:
            read(Path(name), after)
            need(after[name] == before, "all input bytes and nine physical fields unchanged: " + name)
        except BaseException as error:
            input_errors.append({"path": name, "type": type(error).__name__, "message": str(error)})
    put(output / "inputs-after.json", encode(after))
    passed = not setup_errors and not input_errors and len(results) == len(GROUPS) and all(
        row["status"] == "PASS" for row in results)
    report = {
        "schema": "heptatorch.public14-frozen-layout16-graph20-compatibility.v1",
        "status": "PASS" if passed else "FAILURES_PRESERVED",
        "image": image_pin, "native_products": native_products, "client": client_index,
        "populations": results, "cases": 36,
        "passed": sum(row["passed"] for row in results),
        "lifetime_passed": sum(row.get("lifetime_passed", 0) for row in results),
        "wire_replay_passed": sum(row.get("wire_replay_passed", 0) for row in results),
        "all_inputs_unchanged": not input_errors,
        "inputs": pin((output / "inputs-after.json").read_bytes()),
        "setup_errors": setup_errors, "input_errors": input_errors,
        "original_two_module_binding_failures_preserved": len(results) == 2 and all(
            row.get("original_binding_refusal", {}).get("status") == "ORIGINAL_MODULE_BINDING_REFUSAL_PRESERVED"
            for row in results),
        "frozen_observer_reference_and_semantic_predicates_changed": False,
        "current_torch_execution": False, "full_pytorch_rewrite_complete": False}
    put(output / "report.json", encode(report))
    print(json.dumps({key: report[key] for key in (
        "status", "cases", "passed", "lifetime_passed", "wire_replay_passed",
        "all_inputs_unchanged", "original_two_module_binding_failures_preserved")}, sort_keys=True), flush=True)
    return 0 if passed else 2


if __name__ == "__main__":
    raise SystemExit(main())

