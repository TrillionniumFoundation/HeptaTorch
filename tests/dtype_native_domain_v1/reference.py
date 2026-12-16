#!/usr/bin/env python3
"""Collect an independent complete official-ATen native dtype reference.

This process does not import Torch or load HIA. The separately compiled C++
child calls both official ATen declarations for all 48-by-48 input pairs.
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
CONTRACT_SHA = "7b2b3bda8866ab7456f6db5b499894ebe0221116332100ab00231cfba709d0e2"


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


def recorded_message(exception):
    need(exception["class"] == "c10::Error"
         and set(exception) == {"class", "dynamic_type_hex", "message_hex", "what_hex",
                                "what_without_backtrace_hex", "context_hex"},
         "every actual native exception retains all original C++ error fields")
    for key in ("dynamic_type_hex", "message_hex", "what_hex", "what_without_backtrace_hex"):
        value = exception[key]
        need(type(value) is str and re.fullmatch(r"(?:[0-9a-f]{2})*", value) is not None,
             "entire unnormalized C++ exception byte string")
    need(exception["dynamic_type_hex"] and exception["message_hex"]
         and type(exception["context_hex"]) is list
         and all(type(value) is str and re.fullmatch(r"(?:[0-9a-f]{2})*", value) is not None
                 for value in exception["context_hex"]),
         "actual dynamic C++ class and every complete exception context")
    return bytes.fromhex(exception["message_hex"]).decode("utf-8")


def packed_actual(api, left_name, right_name, outcome):
    """Encode an ACTUAL returned value/error; never evaluate a dtype rule."""
    if outcome["kind"] == "returned":
        need(set(outcome) == {"kind", "type", "value"}, "whole actual returned record")
        value = outcome["value"]
        if api == 0:
            need(outcome["type"] == "bool" and type(value) is bool,
                 "actual can_cast native return is exactly bool")
            return int(value)
        need(outcome["type"] == "ScalarType" and type(value) is int and 0 <= value < 47,
             "actual successful native promotion returns a materialized type")
        return value
    need(outcome["kind"] == "raised" and set(outcome) == {"kind", "exception"} and api == 1,
         "complete actual promotion exception, with no fabricated can_cast error status")
    message = recorded_message(outcome["exception"])
    exact = {
        "promoteTypes with quantized numbers is not handled yet; figure out what "
        "the correct rules should be, offending types: " + left_name + " " + right_name: 2,
        "Promotion from " + left_name + " and " + right_name + " is unsupported.": 3,
        "Promotion for Float8 Types is not supported, attempted to promote "
        + left_name + " and " + right_name: 4,
        "Promotion for uint16, uint32, uint64 types is not supported, attempted to promote "
        + left_name + " and " + right_name: 5,
    }
    if message in exact:
        return exact[message] << 32
    for side, code in (("a", 6), ("b", 7)):
        if re.fullmatch(r"ix_" + side + r" != -1 INTERNAL ASSERT FAILED at .+ScalarType\.cpp"
                        r".+please report a bug to PyTorch\..*", message, flags=re.S):
            return code << 32
    raise ValueError("unrecognized complete actual C++ promotion exception: " + message)


def records(directory, contract, inputs):
    raw = inputs.read(directory / "rows.jsonl")
    lines = raw.splitlines(keepends=True)
    need(len(lines) == 4608 and all(line.endswith(b"\n") and line.strip() for line in lines),
         "all 48-by-48-by-2 complete actual native records")
    names = [row["name"] for row in contract["types"]]
    returned, raised = [0, 0], [0, 0]
    materialized, undefined, packed = 0, [], bytearray()
    for index, line in enumerate(lines):
        row = json.loads(line)
        api, within = divmod(index, 48 * 48)
        left, right = divmod(within, 48)
        need(set(row) == {"index", "request", "left_name_hex", "right_name_hex", "outcome"}
             and type(row["index"]) is int and type(row["request"]) is list
             and len(row["request"]) == 3 and all(type(value) is int for value in row["request"])
             and row["index"] == index and row["request"] == [api, left, right]
             and row["left_name_hex"] == names[left].encode().hex()
             and row["right_name_hex"] == names[right].encode().hex(),
             "every complete actual native input, exact enum name and source order")
        word = packed_actual(api, names[left], names[right], row["outcome"])
        packed.extend(struct.pack("<5Q", index, api, left, right, word))
        (returned if row["outcome"]["kind"] == "returned" else raised)[api] += 1
        if left < 47 and right < 47:
            materialized += 1
        else:
            undefined.append(dict(index=index, request=row["request"], actual_packed=word))
    report = inputs.json(directory / "report.json")
    need(report["schema"] == "heptatorch.dtype-native-domain.actual-cpp-reference.v1"
         and report["status"] == "OBSERVED_COMPLETE4608_ATEN_NATIVE_CALLS"
         and report["calls"] == 4608 and report["dtype_count"] == 48
         and report["undefined"] == 47 and report["num_options"] == 48
         and report["returned"] == returned and report["raised"] == raised
         and report["unexpected_exceptions"] == 0
         and report["actual_Torch_native_executed"] is True
         and report["HIA_executed"] is False and report["Python_Torch_imported"] is False
         and report["candidate_values_read"] is False and report["native_schema_qualified"] is False
         and materialized == 4418 and len(undefined) == 190,
         "entire actual C++ completion and all original/additional reference records")
    return bytes(packed), dict(calls=4608, materialized_dtype_calls=materialized,
        additional_undefined_calls=len(undefined), returned=returned, raised=raised,
        undefined_actual_rows=undefined, expected_values_derived_only_from_actual_records=True)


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
    required = {"torch/include/ATen/ops/can_cast.h", "torch/include/ATen/ops/can_cast_ops.h",
        "torch/include/ATen/ops/promote_types.h", "torch/include/ATen/ops/promote_types_ops.h",
        "torch/include/c10/core/ScalarType.h", "torch/include/torch/headeronly/core/ScalarType.h",
        "torch/include/c10/util/Exception.h", "torch/include/torch/csrc/api/include/torch/version.h"}
    need(required <= official, "both actual generated ATen operation headers and complete type/error headers")
    link_files = list(build.rglob("heptatorch_dtype_native_reference.dir/link.txt"))
    need(len(link_files) == 1, "complete actual reference linker command")
    link_command = inputs.read(link_files[0]).decode()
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
    contract = inputs.json(HERE / "reference-contract.json", dict(sha256=CONTRACT_SHA))
    need(contract["schema"] == "heptatorch.dtype-native-domain.reference-contract.v1"
         and contract["population"]["calls"] == 4608,
         "complete independently frozen native reference contract")
    for group in ("support_sources", "reference_sources"):
        for path, fact in contract[group].items():
            inputs.read(ROOT / path, fact)
    support = contract["support_sources"]
    environment_path = "tests/rankn_float_copysign_v1/reference_environment.py"
    supervisor_path = "tests/current_runtime_process.py"
    upstream_path = "tests/public_dtype_reference_v1/upstream.py"
    environment = module(ROOT / environment_path, support[environment_path], inputs,
                         "native_dtype_complete_private_environment")
    supervisor = module(ROOT / supervisor_path, support[supervisor_path], inputs,
                        "native_dtype_original_process_owner")
    upstream = module(ROOT / upstream_path, support[upstream_path], inputs,
                      "native_dtype_complete_upstream_sources")
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "fresh canonical complete reference collection")
    output.mkdir(parents=True)
    report = dict(schema="heptatorch.dtype-native-domain.reference-collection.v1",
        status="FAIL_INCOMPLETE_NATIVE_REFERENCE_COLLECTION", actual_Torch_native_executed=False,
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
        source_before = upstream.verify(args.source_evidence.resolve(strict=True), inputs)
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
        receipts = []
        report["process_receipts"] = receipts
        commands = [
            ("configure", [str(cmake), "-G", "Unix Makefiles", "-S", str(HERE), "-B", str(build),
                "-DCMAKE_CXX_COMPILER=" + str(cxx), "-DCMAKE_MAKE_PROGRAM=" + str(make),
                "-DCMAKE_BUILD_TYPE=Release", "-DCMAKE_EXPORT_COMPILE_COMMANDS=ON",
                "-DHEPTATORCH_OFFICIAL_TORCH_ROOT=" + str(torch_root)]),
            ("compile", [str(cmake), "--build", str(build), "--target",
                "heptatorch_dtype_native_reference", "--parallel", "1"]),
        ]
        for label, command in commands:
            directory = execution / label
            directory.mkdir()
            receipt = supervisor.execute(command, directory,
                contract["process_budgets_seconds"][label], cwd=ROOT)
            process = dict(stage=label, receipt=receipt)
            receipts.append(process)
            process["identity"] = completed(receipt, directory, inputs, False)
        report["header_custody"] = dependencies(build.resolve(strict=True), torch_root, output, anchor, inputs)
        executable = build / "heptatorch_dtype_native_reference"
        report["reference_executable"] = dict(path=str(executable), **identity(inputs.read(executable)))
        directory = execution / "observe"
        directory.mkdir()
        command = [str(executable), "--output", str(observed)]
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
        process["identity"] = completed(receipt, directory, inputs, True)
        actual = inputs.json(observed / "report.json")
        need(actual["pid"] == receipt["pid"] and receipt["argv"] == command,
             "actual native reference report belongs to its complete owned child")
        packed, population = records(observed, contract, inputs)
        with (output / "actual-packed.raw").open("xb") as stream:
            stream.write(packed)
        need(inputs.read(output / "actual-packed.raw") == packed, "whole actual native reference encoding")
        maps = mapped_libraries(observed, torch_root, anchor, inputs)
        after = environment.verify(prefix, wheel, copied_manifest)
        source_after = upstream.verify(args.source_evidence.resolve(strict=True), inputs)
        need(after == before and source_after == source_before,
             "complete private installation and both original upstream sources unchanged")
        dump(output / "private-after.json", after)
        dump(output / "upstream-after.json", source_after)
        need("torch" not in sys.modules
             and not any(name.startswith("torch.") for name in sys.modules),
             "host collector imported no Torch or HIA module")
        report.update(status="OBSERVED_COMPLETE4608_NATIVE_REFERENCE_WITH_FULL_CUSTODY",
            actual_Torch_native_executed=True, reference_record=actual, population=population,
            actual_packed=identity(packed), process_receipts=receipts, mapped_libraries=maps,
            complete_private_installation_before_and_after=before,
            complete_original_upstream_sources=source_before, complete_inputs=inputs.recheck(),
            original_public47_population_not_reclassified=True,
            source_and_observation_only_no_native_schema_qualification=True)
        dump(output / "report.json", report)
        print(canonical(dict(status=report["status"], calls=4608,
            materialized_dtype_calls=4418, additional_undefined_calls=190)), flush=True)
        return report
    except BaseException as error:
        report["error"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        if not (output / "report.json").exists():
            dump(output / "report.json", report)
        raise
    finally:
        if lock is not None:
            fcntl.flock(lock, fcntl.LOCK_UN)
            lock.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("prefix", "wheel", "copied-manifest", "source-evidence", "output", "cmake", "cxx"):
        parser.add_argument("--" + name, type=Path, required=True)
    collect(parser.parse_args())


if __name__ == "__main__":
    main()
