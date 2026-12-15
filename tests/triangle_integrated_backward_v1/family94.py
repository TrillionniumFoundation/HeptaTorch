#!/usr/bin/env python3
"""Execute five complete original backward/family gates on common2322."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import copy
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import struct
import subprocess
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GATES = {
    "branching12": ("typed_backward_branching_v1", True, "PASS_NATIVE_EXACT_BRANCHING_REGRESSION", "case_count", 12),
    "ieee52": ("typed_backward_ieee_v1", False, "PASS_NATIVE_IEEE_MATH_REGRESSION", "case_count", 52),
    "isolation8": ("unified_autograd_isolation_v1", True, "PASS_NATIVE_AUTOGRAD_SESSION_ISOLATION", "cases_executed", 8),
    "interleaving6": ("layout_autograd_v1", False, "PASS_NATIVE_LAYOUT_AUTOGRAD_INTERLEAVING", "case_count", 6),
    "empty16": ("typed_empty_backward_v1", True, "PASS_NATIVE_EMPTY_GRADIENT_LIFECYCLES_AND_ORIGINAL_REFUSALS", None, 16),
}


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(path):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), "ordinary complete input file")
    raw = path.read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def frame_bodies(path, magic):
    with path.open("rb") as stream:
        while True:
            header = stream.read(16)
            if not header:
                return
            need(len(header) == 16, "complete original frame header")
            found, length = struct.unpack("<8sQ", header)
            need(found == magic and 32 <= length <= 1048576, "literal bounded original frame")
            body = stream.read(length)
            need(len(body) == length, "complete original frame body")
            yield body


def read_raw(directory, wire, native_sha):
    """Read the full retained Owner and framed transport population without a native process."""
    files = sorted(p for p in directory.rglob("*") if p.is_file())
    need(all(not p.is_symlink() for p in directory.rglob("*")), "ordinary whole raw census")
    owners = {}
    observations = logical = frames = sessions = 0
    for path in files:
        if path.name != "owners.json":
            continue
        rows = json.loads(path.read_text())
        need(isinstance(rows, list) and rows, "complete original Owner observation list")
        for row in rows:
            digest = row["sha256"]
            need(re.fullmatch("[0-9a-f]{64}", digest) is not None
                 and row["file"] == "owners/" + digest + ".bin.gz" and row["bytes"] > 0,
                 "literal original complete Owner reference")
            target = path.parent / row["file"]
            if target not in owners:
                with gzip.open(target, "rb") as stream:
                    raw = stream.read()
                need(len(raw) == row["bytes"] and hashlib.sha256(raw).hexdigest() == digest,
                     "entire original retained Owner and gzip CRC/EOF")
                owners[target] = len(raw)
            need(owners[target] == row["bytes"], "consistent duplicate Owner length")
            observations += 1
            logical += row["bytes"]
    need({p for p in files if p.name.endswith(".bin.gz")} == set(owners),
         "every complete physical Owner is referenced and read")
    for path in files:
        if path.name != "transport.json":
            continue
        metadata = json.loads(path.read_text())
        need(metadata["exit_code"] == 0 and metadata["responses_before_stdin_eof"]
             and metadata["executable_sha256"] == native_sha
             and len(metadata["rows"]) == metadata["frames"], "all original process and frame receipts")
        responses = iter(frame_bodies(path.parent / "responses.frames.bin", wire.transport.RESPONSE_MAGIC))
        count = 0
        for request in frame_bodies(path.parent / "requests.frames.bin", wire.transport.REQUEST_MAGIC):
            response = next(responses, None)
            need(response is not None, "every original request has one complete response")
            magic, records, length, reserved = struct.unpack_from("<8s3Q", request)
            need(magic == b"HTORCH03" and length == len(request) and reserved == 0
                 and 0 <= records <= 16383 and 32 + 64 * records <= len(request),
                 "whole original request record census")
            status, result = wire.parse(response)
            if status == 0:
                need(len(result) == records and [r["opcode"] for r in result] ==
                     [struct.unpack_from("<Q", request, 32 + 64 * i)[0] for i in range(records)],
                     "complete ordered original response record census")
            count += 1
            row = metadata["rows"][count - 1]
            need(row["frame"] == count and row["pid"] == metadata["pid"]
                 and row["response_bytes"] == len(response) and row["stdin_open"],
                 "every retained original frame receipt matches the complete response")
        need(next(responses, None) is None and count == metadata["frames"],
             "exact original request/response streams through EOF")
        sessions += 1
        frames += count
    inventory = [dict(path=p.relative_to(directory).as_posix(), **identity(p)) for p in files]
    return dict(status="PASS_COMPLETE_ORIGINAL_FAMILY_RAW_READBACK", owner_observations=observations,
        cumulative_owner_bytes=logical, physical_owner_files=len(owners), transport_sessions=sessions,
        complete_frames=frames, complete_raw_files=len(files), exact_owner_and_frame_census=True), inventory


def compare_retained(label, native, original, references, lock):
    """Execute the exact original actual-reference comparison block without claiming a fresh capture."""
    short = "branching" if label == "branching12" else "ieee"
    package = original / "tests" / GATES[label][0]
    source = (package / "run.py").read_text()
    marker = "            if reference is not None:\n"
    need(source.count(marker) == 1, "unique complete original actual-reference block")
    start = source.index(marker)
    end = source.index("            report['cases'].append(row)", start)
    fragment = source[start:end]
    lines = fragment.splitlines(keepends=True)
    need(all(line.startswith(" " * 12) for line in lines), "unchanged original comparison indentation")
    executable = "".join(line[12:] for line in lines)
    need("".join(" " * 12 + line for line in executable.splitlines(keepends=True)) == fragment,
         "complete indentation-only inverse of the original actual comparison")
    reference = json.loads((references / short / "reference.json").read_text())
    old = json.loads((references / short / "report.json").read_text())
    need(reference["actual_torch_executed"] and reference["torch_version"] == "2.15.0+cpu"
         and reference["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and old["actual_torch_executed"] and old["torch_differential_passed"]
         and old["reference_process"]["exit_code"] == 0
         and old["reference"]["sha256"] == identity(references / short / "reference.json")["sha256"],
         "whole retained independent actual Torch reference and original capture process")
    producers = old["producer_files"] if short == "branching" else old["producers"]
    for name, pin in producers.items():
        need(identity(package / name) == {k: pin[k] for k in ("bytes", "sha256")},
             "exact unchanged original native/reference producer")
    if short == "branching":
        need(reference["status"] == "PASS_ACTUAL_TORCH_REFERENCE" and reference["cases"] == 12,
             "complete original branching actual12")
        for stream in ("stdout", "stderr"):
            need(identity(references / short / ("reference." + stream))["sha256"] ==
                 old["reference_process"][stream + "_sha256"], "whole original branching capture stream")
    else:
        need(reference["status"] == "PASS_ACTUAL_TORCH_IEEE_REFERENCE" and reference["cpu_capability"] == "AVX2",
             "whole fixed actual IEEE reference")
    scenarios = load(package / "scenarios.py", "retained_original_" + short + "_cases")
    specs = scenarios.specs() if short == "branching" else scenarios.rows()
    need(len(specs) == len(native["cases"]) == len(reference["observations"]) == GATES[label][4]
         and [row["name"] for row in native["cases"]] == [row["name"] for row in specs]
         and [row["name"] for row in reference["observations"]] == [row["name"] for row in specs],
         "complete ordered original input/native/actual-reference population")
    for index, (spec, observed) in enumerate(zip(specs, native["cases"])):
        row = copy.deepcopy(observed)
        namespace = dict(reference=reference, row=row, S=scenarios, spec=spec, case=spec, index=index)
        exec(compile(executable, str(package / "run.py") + ":original-reference-block", "exec"), namespace)
        need(row["actual_torch_differential_passed"], "original actual-reference predicate executed")
    return dict(status="PASS_ORIGINAL_ACTUAL_REFERENCE_PREDICATES_ON_RETAINED_OBSERVATIONS",
        cases=len(specs), actual_torch_executed_this_run=False, original_predicate_source=identity(package / "run.py"),
        original_fragment_sha256=hashlib.sha256(fragment.encode()).hexdigest(),
        executed_fragment_sha256=hashlib.sha256(executable.encode()).hexdigest(),
        complete_indentation_only_inverse=True, original_predicate_edits=0,
        reference=identity(references / short / "reference.json"),
        original_capture_report=identity(references / short / "report.json")), executable


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application", "parent-application", "original-repository", "reference-root", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--repository", type=Path, default=ROOT)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--timeout", type=int, default=1800)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use isolated Python -I -S -B")
    need(1 <= args.workers <= 5 and args.timeout > 0, "bounded original native workers")
    repository = args.repository.resolve(strict=True)
    original = args.original_repository.resolve(strict=True)
    references = args.reference_root.resolve(strict=True)
    application = args.application.resolve(strict=True)
    parent = args.parent_application.resolve(strict=True)
    lock_path = HERE / "family94-inputs.json"
    lock = json.loads(lock_path.read_text())
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    pins = {str(p): identity(p) for p in (Path(__file__).resolve(), lock_path)}
    report = dict(schema="heptatorch.triangle-integrated.original-family94.v1", status="RUNNING",
        actual_native_executed=False, actual_torch_executed_this_run=False, original_gate_source_edits=0,
        all_original_math_owner_rollback_predicates_unchanged=True, earlier_image_pass_transferred=False,
        original_capture_processes_reexecuted=False, full_original_training_integrator_qualified=False,
        native44_qualified_by_this_gate=False, full_pytorch_rewrite_complete=False, gates={})
    try:
        for relative, expected in lock["qualification_sources"].items():
            path = repository / relative
            need(identity(path) == expected, "complete frozen image-admission producer")
            pins[str(path)] = expected
        helper = load(repository / "tests/triangle_captured_training_v1/functional_sgd120.py", "family94_helper")
        binding = load(repository / "tests/triangle_integrated_training_v1/binding.py", "family94_binding")
        inherited = json.loads((repository / "tests/triangle_captured_training_v1/functional-sgd120-inputs.json").read_text())
        before, _ = binding.bind_application(application, parent, repository, inherited, helper, output / "build-before.json")
        need(before["source"]["sha256"] == lock["source_sha256"]
             and before["native_sha256"] == lock["native_sha256"], "fixed whole common2322 image")
        copied, captured = output / "original-repository", output / "actual-reference"
        for source_root, target_root, inventory in ((original, copied, lock["original_sources"]),
                (references, captured, lock["actual_reference_files"])):
            for relative, expected in inventory.items():
                path = source_root / relative
                need(identity(path) == expected, "whole original source or actual reference")
                pins[str(path)] = expected
                target = target_root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(path.read_bytes())
                need(identity(target) == expected, "complete exact original input copy")
                pins[str(target)] = expected
        binary = application / "native-first/heptatorch"
        def execute(label):
            package, has_repository, expected, count_key, count = GATES[label]
            argv = [sys.executable, "-I", "-S", "-B", str(copied / "tests" / package / "run.py"),
                    "--binary", str(binary), "--output", str(output / label)]
            if has_repository:
                argv += ["--repository", str(copied)]
            stdout, stderr = output / (label + ".stdout.bin"), output / (label + ".stderr.bin")
            with stdout.open("wb") as out, stderr.open("wb") as err:
                child = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                                       timeout=args.timeout, check=False)
            process = dict(argv=argv, exit_code=child.returncode, stdout_EOF=True, stderr_EOF=True,
                           stdout=identity(stdout), stderr=identity(stderr))
            dump(output / (label + ".process.json"), process)
            need(child.returncode == 0 and process["stderr"]["bytes"] == 0,
                 "unchanged original complete gate failed: " + label)
            result = json.loads((output / label / "report.json").read_text())
            need(result["status"] == expected and len(result["cases"]) == count
                 and (count_key is None or result[count_key] == count)
                 and result["binary"]["sha256"] == lock["native_sha256"]
                 and not result["actual_torch_executed"], "complete same-image original family population")
            return result, process
        results = {}
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures = {pool.submit(execute, label): label for label in GATES}
            for future in as_completed(futures):
                label = futures[future]
                results[label] = future.result()
                print(label + ": complete original native gate passed", flush=True)
        report["actual_native_executed"] = True
        b = results["branching12"][0]
        need(b["complete12"] and b["final_reclaimed_cases"] == 12 and b["backward_calls"] == 84
             and b["transaction_rollbacks"] == 108, "whole original shared-leaf schedule")
        i = results["ieee52"][0]
        need(i["backward_calls"] == 208 and i["all65536_patterns_each_opcode_dtype"],
             "complete original all-pattern IEEE population")
        i = results["isolation8"][0]
        need(i["complete8"] and i["neutral_no_binding_checks"] >= 48 and i["actual_native_executed"],
             "complete original family isolation and neutral controls")
        i = results["interleaving6"][0]
        need(i["backward_calls"] == i["layout_successes"] == i["layout_complete_rollbacks"] == 42,
             "all original mixed layout and backward transactions")
        i = results["empty16"][0]
        need(i["leaf_cases"] == 4 and i["chain_cases"] == 12 and i["backwards"] == 100
             and i["original_negative_cases"] == 2 and i["all_eight_table_reclamation_checks_passed"]
             and i["empty_gradient_never_substituted_with_none"] and not i["actual_torch_comparison"],
             "all original empty lifecycles and separately retained original refusal controls")
        wire = load(copied / "tests/typed_view_vjp_common_v1/original/wire/protocol.py", "family94_original_wire")
        totals = dict(cases=0, actual_reference_cases=0, owner_observations=0, cumulative_owner_bytes=0,
                      complete_frames=0, transport_sessions=0, complete_raw_files=0)
        for label, config in GATES.items():
            result, process = results[label]
            raw, inventory = read_raw(output / label, wire, lock["native_sha256"])
            inventory_path = output / (label + ".raw-files.json")
            dump(inventory_path, inventory)
            raw["inventory"] = identity(inventory_path)
            dump(output / (label + ".raw-readback.json"), raw)
            gate = dict(status=result["status"], cases=config[4], original_native_report=identity(output / label / "report.json"),
                        process=process, complete_raw_readback=raw)
            if label in ("branching12", "ieee52"):
                comparison, fragment = compare_retained(label, result, copied, captured, lock)
                fragment_path = output / (label + ".original-comparison.py")
                fragment_path.write_text(fragment)
                comparison["retained_executed_original_fragment"] = identity(fragment_path)
                dump(output / (label + ".actual-comparison.json"), comparison)
                gate["retained_actual_reference_comparison"] = comparison
                totals["actual_reference_cases"] += config[4]
            report["gates"][label] = gate
            totals["cases"] += config[4]
            for key in totals.keys() - {"cases", "actual_reference_cases"}:
                totals[key] += raw[key]
        need(totals["cases"] == lock["expected_population"] == 94
             and totals["actual_reference_cases"] == lock["actual_reference_cases"] == 64,
             "complete original native and independent actual-reference denominators")
        after, _ = binding.bind_application(application, parent, repository, inherited, helper, output / "build-after.json")
        need(before == after and all(identity(p) == expected for p, expected in pins.items()),
             "whole original inputs, actual records, new admission and common native build unchanged")
        report.update(status="PASS_ORIGINAL_FAMILY94_ON_TRIANGLE_INTEGRATED2322", totals=totals,
            source=before["source"], binary=identity(binary), functions=2322, complete_original94=True,
            complete_build_rechecks_equal=True, all_complete_inputs_unchanged=True,
            qualification_producers=pins, build_before=identity(output / "build-before.json"),
            build_after=identity(output / "build-after.json"))
    except BaseException as error:
        report.update(status="FAIL_ORIGINAL_FAMILY94_ON_TRIANGLE_INTEGRATED2322",
                      error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        dump(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "totals", "actual_torch_executed_this_run")}, sort_keys=True))


if __name__ == "__main__":
    main()
