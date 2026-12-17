#!/usr/bin/env python3
"""Collect complete original Boolean and actual C10 InferenceMode states, scopes and raw refusals.

The host imports no Torch or HIA; the independent C++ child calls actual C10.
"""
import argparse
import fcntl
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import re
import shlex
import shutil
import stat
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CONTRACT_SHA = "e03f2f9aa397ba79810e2c1d04a886d7cd5131b67d24f3fc85cf44c486c5e585"
CONTRACT = HERE / "reference-contract.json"


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def dump(path, value):
    with Path(path).open("x") as stream:
        stream.write(canonical(value) + "\n")


class Inputs:
    def __init__(self):
        self.files = {}

    def read(self, path, expected=None):
        path = Path(path).resolve(strict=True)
        before = path.stat()
        need(stat.S_ISREG(before.st_mode), "complete ordinary reference input")
        raw = path.read_bytes()
        after = path.stat()
        fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns",
                  "st_ctime_ns", "st_nlink")
        fact = identity(raw)
        need(len(raw) == before.st_size
             and all(getattr(before, key) == getattr(after, key) for key in fields),
             "complete reference input remains stable through read: " + str(path))
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "complete pinned reference input: " + str(path))
        need(str(path) not in self.files or self.files[str(path)] == fact,
             "repeated whole reference input remains unchanged: " + str(path))
        self.files[str(path)] = fact
        return raw

    def json(self, path, expected=None):
        return json.loads(self.read(path, expected))

    def recheck(self):
        for path, fact in list(self.files.items()):
            self.read(path, fact)
        return dict(self.files)


def module(path, expected, inputs, name):
    raw = inputs.read(path, expected)
    specification = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(specification)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    need(inputs.read(path, expected) == raw, "whole original support source stable during load")
    return result


def completed(receipt, directory, inputs, empty_stderr):
    directory = Path(directory).resolve(strict=True)
    need(receipt["started"] is True and receipt["exit_code"] == 0
         and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
         and receipt["forced_cleanup"] is False and not receipt.get("timed_out")
         and not receipt.get("execution_error")
         and not receipt["cleanup_errors"] and not receipt["running_descendants_after_cleanup"]
         and not receipt["terminated_process_groups"],
         "complete owned reference process ended with both EOFs and no cleanup")
    for channel in ("stdout", "stderr"):
        inputs.read(directory / ("runner." + channel),
                    dict(bytes=receipt[channel + "_bytes"], sha256=receipt[channel + "_sha256"]))
    if empty_stderr:
        need(inputs.read(directory / "runner.stderr") == b"", "complete successful reference stderr")
    need(inputs.json(directory / "runner.json") == receipt, "whole original process receipt")
    return identity(inputs.read(directory / "runner.json"))


# Device parser errors retain raw bytes; the old UTF8-only dtype decoder is inverse-preserved.


# The original dtype-only packed encoder is preserved in the whole-source inverse.


def records(directory, contract, inputs):
    """Read every original/new word without modeling valid C10 flags/keyset transitions."""
    cases_path = "tests/inference_mode_state_v1/cases.py"
    rows_path = "tests/inference_mode_state_v1/reference_rows.py"
    cases = module(ROOT / cases_path, contract["reference_sources"][cases_path], inputs,
                   "autograd_boolean_complete_result_free_requests")
    rows = module(ROOT / rows_path, contract["reference_sources"][rows_path], inputs,
                  "autograd_boolean_complete_actual_framing")
    return rows.read(directory, contract, inputs, cases)


def dependencies(build, torch_root, output, anchor, inputs):
    commands = inputs.json(build / "compile_commands.json")
    need(type(commands) is list and len(commands) == 1
         and Path(commands[0]["file"]).resolve(strict=True) == HERE / "reference.cpp"
         and Path(commands[0]["directory"]).resolve(strict=True) == build,
         "one complete independent official-ATen translation unit")
    command = shlex.split(commands[0]["command"])
    need("-c" in command and command[command.index("-c") + 1] == str(HERE / "reference.cpp"),
         "exact recorded independent reference compiler source")
    files = list(build.rglob("reference.cpp.o.d"))
    need(len(files) == 1, "one complete actual compiler dependency file")
    dep_path = files[0].resolve(strict=True)
    text = inputs.read(dep_path).decode()
    need(": " in text, "complete GNU dependency target")
    labels = shlex.split(text.split(": ", 1)[1].replace("\\\n", " "))
    need(labels and len(labels) == len(set(labels)), "all unique actual compiler dependency labels")
    copied = output / "header-inputs"
    copied.mkdir()
    rows, official = [], set()
    for index, label in enumerate(labels):
        selected = Path(label)
        path = (selected if selected.is_absolute() else build / selected).resolve(strict=True)
        raw = inputs.read(path)
        fact = identity(raw)
        member = None
        if path.is_relative_to(torch_root):
            member = "torch/" + path.relative_to(torch_root).as_posix()
            need(member in anchor["members"] and anchor["members"][member]["kind"] == "file"
                 and all(fact[key] == anchor["members"][member][key] for key in ("bytes", "sha256")),
                 "every actual official header equals the full fixed wheel anchor")
            official.add(member)
        saved = copied / (str(index).zfill(6) + ".bin")
        with saved.open("xb") as stream:
            stream.write(raw)
        need(inputs.read(saved) == raw, "complete copied compiler header bytes")
        rows.append(dict(label=label, path=str(path), member=member,
                         copy=str(saved.relative_to(output)), **fact))
    required = {"torch/include/c10/core/InferenceMode.h", "torch/include/c10/core/impl/LocalDispatchKeySet.h",
        "torch/include/c10/core/DispatchKeySet.h", "torch/include/c10/core/DispatchKey.h",
        "torch/include/c10/core/AutogradState.h", "torch/include/c10/core/GradMode.h",
        "torch/include/c10/core/SafePyObject.h", "torch/include/c10/macros/Export.h",
        "torch/include/torch/csrc/api/include/torch/version.h"}
    need(required <= official, "every actual complete C10 state/guard/dependency/version header")
    need("-DNDEBUG" in command and not any(value.startswith("-UNDEBUG") for value in command),
         "the actual release compiler command preserves the full fixed NDEBUG profile")
    link_files = list(build.rglob("heptatorch_inference_mode_state_reference.dir/link.txt"))
    need(len(link_files) == 1, "complete actual reference linker command")
    link_command = inputs.read(link_files[0]).decode()
    need("-Wl,--no-as-needed" in shlex.split(link_command),
         "actual linker retains both original official implementation libraries")
    inputs.read(build / "CMakeCache.txt")
    return dict(compile_commands=commands, compiler_argv=command, dependency_file=str(dep_path),
        dependencies=rows, all_compiler_reported_headers_copied=True,
        official_header_count=len(official), linker_command=link_command)


def mapped_libraries(directory, torch_root, anchor, inputs):
    reports = []
    for label in ("before", "after"):
        raw = inputs.read(directory / ("maps-" + label + ".txt"))
        mappings, official = [], {}
        for line in raw.decode().splitlines():
            parts = line.split(maxsplit=5)
            need(len(parts) >= 5, "complete actual process map line")
            if len(parts) != 6 or not parts[5].startswith("/"):
                continue
            name = parts[5]
            need(not name.endswith(" (deleted)"), "mapped reference file remains present")
            path = Path(name).resolve(strict=True)
            need(str(path) == name, "ordinary canonical actual reference map path")
            fact = identity(inputs.read(path))
            member = None
            if path.is_relative_to(torch_root):
                member = "torch/" + path.relative_to(torch_root).as_posix()
                need(member in anchor["members"] and anchor["members"][member]["kind"] == "file"
                     and all(fact[key] == anchor["members"][member][key] for key in ("bytes", "sha256")),
                     "actual mapped official library equals the complete private wheel anchor")
                official[member] = fact
            elif path.name.startswith(("libtorch", "libc10")):
                raise ValueError("Torch library mapped outside the complete private installation")
            mappings.append(dict(line=line, path=str(path), member=member, **fact))
        need({"torch/lib/libtorch_cpu.so", "torch/lib/libc10.so"} <= set(official),
             "both actual fixed ATen implementation and c10 library are mapped")
        reports.append(dict(phase=label, maps=identity(raw), mappings=mappings, official=official))
    need(reports[0]["official"] == reports[1]["official"],
         "same complete official native libraries before and after all calls")
    return reports


def collect(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.platform == "linux" and platform.machine() == "x86_64",
         "isolated unoptimized Linux x86_64 CPython3.12 source/custody collector")
    need("torch" not in sys.modules, "reference collector does not import Torch")
    inputs = Inputs()
    inputs.read(Path(__file__))
    contract = inputs.json(CONTRACT, dict(sha256=CONTRACT_SHA))
    need(contract["schema"] == "heptatorch.inference-mode-state.reference-contract.v1"
         and contract["population"]["requests"] == 477339
         and contract["population"]["response_words"] == 2055627
         and contract["population"]["native_export_calls"] == 1531359
         and contract["raw_uint64_refusals_are_C10_API_results"] is False
         and contract["process_budgets_seconds"] == dict(configure=180, compile=180, observe=180),
         "complete independently frozen actual C10 and wrapper-framing reference contract")
    for group in ("support_sources", "reference_sources"):
        for path, fact in contract[group].items():
            inputs.read(ROOT / path, fact)
    support = contract["support_sources"]
    environment_path = "tests/rankn_float_copysign_v1/reference_environment.py"
    supervisor_path = "tests/current_runtime_process.py"
    upstream_path = "tests/inference_mode_state_v1/upstream.py"
    environment = module(ROOT / environment_path, support[environment_path], inputs,
                         "native_dtype_complete_private_environment")
    supervisor = module(ROOT / supervisor_path, support[supervisor_path], inputs,
                        "native_dtype_original_process_owner")
    upstream = module(ROOT / upstream_path, contract["reference_sources"][upstream_path], inputs,
                      "native_dtype_complete_upstream_sources")
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "fresh canonical complete reference collection")
    output.mkdir(parents=True)
    report = dict(schema="heptatorch.inference-mode-state.reference-collection.v1",
        status="FAIL_INCOMPLETE_INFERENCE_MODE_STATE_REFERENCE_COLLECTION", actual_Torch_native_executed=False,
        HIA_executed=False, native_schema_qualified=False, public_acceptance_promoted=False)
    lock = None
    try:
        prefix = args.prefix.resolve(strict=True)
        wheel = args.wheel.resolve(strict=True)
        copied_manifest = args.copied_manifest.resolve(strict=True)
        need(wheel == prefix / "pytorch-reference-wheel.whl"
             and (prefix / "bin/python3.12").is_file(), "complete original copied private reference installation")
        lock_path = prefix / "strict-oracle.lock"
        lock = lock_path.open("rb")
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        state = os.fstat(lock.fileno())
        report["private_lock"] = dict(path=str(lock_path), device=state.st_dev, inode=state.st_ino,
            operation="LOCK_EX|LOCK_NB", held_before_reference_compilation_and_execution=True)
        inputs.read(copied_manifest)
        before = environment.verify(prefix, wheel, copied_manifest)
        dump(output / "private-before.json", before)
        source_directory = output / "upstream"
        upstream.capture(source_directory)
        source_before = upstream.verify(source_directory, inputs)
        dump(output / "upstream-before.json", source_before)
        anchor = inputs.json(ROOT / "compatibility/pytorch-official-wheel-members.json")
        torch_root = prefix / "lib/python3.12/site-packages/torch"
        need(torch_root == torch_root.resolve(strict=True), "ordinary complete private Torch root")
        for member, fact in contract["required_official_members"].items():
            path = prefix / "lib/python3.12/site-packages" / member
            inputs.read(path, {key: fact[key] for key in ("bytes", "sha256")})
        cmake = args.cmake.resolve(strict=True)
        cxx = args.cxx.resolve(strict=True)
        make_name = shutil.which("make", path=os.defpath)
        need(make_name is not None, "ordinary explicit GNU Make dependency generator")
        make = Path(make_name).resolve(strict=True)
        tools = {name: dict(path=str(path), **identity(inputs.read(path)))
                 for name, path in (("cmake", cmake), ("cxx", cxx), ("make", make))}
        report["host_tool_inputs"] = tools
        execution = output / "execution"
        execution.mkdir()
        build = output / "build"
        observed = output / "observed"
        observed.mkdir()
        cases_path = "tests/inference_mode_state_v1/cases.py"
        cases = module(ROOT / cases_path, contract["reference_sources"][cases_path], inputs,
                       "autograd_boolean_complete_result_free_input_writer")
        requests_directory = output / "requests"
        request_manifest = cases.write(requests_directory)
        requests_path = requests_directory / "requests.bin"
        request_bytes, request_population = cases.encoded()
        need(inputs.read(requests_path) == request_bytes
             and inputs.json(requests_directory / "request-manifest.json") == request_manifest,
             "all complete eight-u64 requests, retained original four-u64 prefix and result-free manifest")
        report["complete_request_manifest"] = request_manifest
        receipts = []
        report["process_receipts"] = receipts
        commands = [
            ("configure", [str(cmake), "-G", "Unix Makefiles", "-S", str(HERE), "-B", str(build),
                "-DCMAKE_CXX_COMPILER=" + str(cxx), "-DCMAKE_MAKE_PROGRAM=" + str(make),
                "-DCMAKE_BUILD_TYPE=Release", "-DCMAKE_EXPORT_COMPILE_COMMANDS=ON",
                "-DHEPTATORCH_OFFICIAL_TORCH_ROOT=" + str(torch_root)]),
            ("compile", [str(cmake), "--build", str(build), "--target",
                "heptatorch_inference_mode_state_reference", "--parallel", "1"]),
        ]
        for label, command in commands:
            directory = execution / ("inference-mode-cpp-" + label)
            directory.mkdir()
            receipt = supervisor.execute(command, directory,
                contract["process_budgets_seconds"][label], cwd=ROOT)
            process = dict(stage=label, receipt=receipt)
            receipts.append(process)
            process["identity"] = completed(receipt, directory, inputs, False)
        report["header_custody"] = dependencies(build.resolve(strict=True), torch_root, output, anchor, inputs)
        executable = build / "heptatorch_inference_mode_state_reference"
        report["reference_executable"] = dict(path=str(executable), **identity(inputs.read(executable)))
        directory = execution / "inference-mode-cpp-observe"
        directory.mkdir()
        command = [str(executable), "--output", str(observed), "--requests", str(requests_path)]
        report["reference_process_attempted"] = True
        report["actual_Torch_native_executed"] = None
        receipt = supervisor.execute(command, directory,
            contract["process_budgets_seconds"]["observe"], cwd=ROOT)
        process = dict(stage="observe", receipt=receipt)
        receipts.append(process)
        if (observed / "report.json").is_file():
            reported = inputs.json(observed / "report.json")
            report["reference_record"] = reported
            seen = reported.get("actual_Torch_native_executed")
            report["actual_Torch_native_executed"] = seen if type(seen) is bool else None
        process["identity"] = completed(receipt, directory, inputs, False)  # Retain actual C10 parser warnings.
        actual = inputs.json(observed / "report.json")
        need(actual["pid"] == receipt["pid"] and receipt["argv"] == command,
             "actual native reference report belongs to its complete owned child")
        packed, population = records(observed, contract, inputs)
        with (output / "actual-answers.bin").open("xb") as stream:
            stream.write(packed)
        need(inputs.read(output / "actual-answers.bin") == packed, "whole actual native reference encoding")
        maps = mapped_libraries(observed, torch_root, anchor, inputs)
        need(inputs.read(observed / "answers.bin") == packed, "all observed answers remain byte-identical")
        after = environment.verify(prefix, wheel, copied_manifest)
        source_after = upstream.verify(source_directory, inputs)
        need(after == before and source_after == source_before,
             "complete private installation and both original upstream sources unchanged")
        dump(output / "private-after.json", after)
        dump(output / "upstream-after.json", source_after)
        need("torch" not in sys.modules
             and not any(name.startswith("torch.") for name in sys.modules),
             "host collector imported no Torch or HIA module")
        report.update(status="OBSERVED_COMPLETE_INFERENCE_MODE_STATE_REFERENCE_WITH_FULL_CUSTODY",
            actual_Torch_native_executed=True, reference_record=actual, population=population,
            actual_records=identity(packed), process_receipts=receipts, mapped_libraries=maps,
            complete_private_installation_before_and_after=before,
            complete_original_upstream_sources=source_before, complete_inputs=inputs.recheck(),
            all_requested_boolean_and_inference_observations_retained=True,
            invalid_uint64_outputs_are_wrapper_contract_only=True,
            source_and_observation_only_no_native_schema_qualification=True)
        dump(output / "collection.json", report)
        print(canonical(dict(status=report["status"], requests=population["requests"],
            response_words=population["response_words"], actual_C10_requests=population["actual_C10_requests"],
            raw_wrapper_refusals=population["raw_wrapper_refusals"],
            actual_reference_processes=3)), flush=True)
        return report
    except BaseException as error:
        report["error"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        if not (output / "collection.json").exists():
            dump(output / "collection.json", report)
        raise
    finally:
        if lock is not None:
            fcntl.flock(lock, fcntl.LOCK_UN)
            lock.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("prefix", "wheel", "copied-manifest", "output", "cmake", "cxx"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--readback-output", type=Path)
    args = parser.parse_args()
    if not args.verify_only:
        need(args.readback_output is None, "fresh collection does not overwrite a readback verdict")
        return collect(args)
    inputs = Inputs()
    reader = module(HERE / "reference_readback.py", None, inputs,
                    "autograd_boolean_complete_independent_reader")
    proof, answers = reader.read(args.output, inputs)
    need(proof["complete_private_before"]["prefix"] == str(args.prefix.resolve(strict=True))
         and proof["complete_private_before"]["wheel"]["path"] == str(args.wheel.resolve(strict=True))
         and proof["copied_manifest"]["path"] == str(args.copied_manifest.resolve(strict=True))
         and proof["complete_collection_report"]["host_tool_inputs"]["cmake"]["path"] ==
             str(args.cmake.resolve(strict=True))
         and proof["complete_collection_report"]["host_tool_inputs"]["cxx"]["path"] ==
             str(args.cxx.resolve(strict=True)),
         "all explicit pure-reader inputs agree with the complete actual collection")
    need(identity(answers) == proof["complete_actual_answers"], "entire unchanged actual answer return")
    if args.readback_output is not None:
        output = args.readback_output.absolute()
        directory = args.output.resolve(strict=True)
        need(output == output.resolve() and not output.exists() and directory not in output.parents,
             "fresh pure verdict outside the frozen reference collection")
        output.parent.mkdir(parents=True, exist_ok=True)
        dump(output, proof)
    print(canonical(dict(status=proof["status"], requests=proof["population"]["requests"],
        response_words=proof["population"]["response_words"], actual_reference_processes=3,
        current_reader_native_executed=False, current_reader_Torch_executed=False)), flush=True)
    return proof


if __name__ == "__main__":
    main()
