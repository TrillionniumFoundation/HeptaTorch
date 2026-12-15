"""Whole physical original35 results, raw transport and finite source domain.

No native process or Torch import is performed by this reader. It preserves
the producer's original reports and binds the complete stored wire/journals.
"""
import hashlib
import json
from pathlib import Path
import stat
import struct
from binding import require, sha
import admission35
import observer as adapter
import source_bridge

FRAME = struct.Struct("<8sQ")
RESPONSE = struct.Struct("<8sQQQ")
RECORD = struct.Struct("<4Q")


def frames(raw, magic):
    result, cursor = [], 0
    while cursor < len(raw):
        require(len(raw) - cursor >= FRAME.size, "whole original frame header")
        tag, length = FRAME.unpack_from(raw, cursor)
        end = cursor + FRAME.size + length
        require(tag == magic and end <= len(raw), "whole original bounded frame")
        result.append(raw[cursor:end])
        cursor = end
    require(cursor == len(raw), "no omitted or trailing transport bytes")
    return result


def wire(original, directory, inputs):
    root = directory / "wire"
    require(root.resolve(strict=True) == root, "canonical original raw-wire tree")
    expected_files, expected_directories, rows = set(), set(), []
    total = 0
    for row in original["rows"]:
        case_directory = root / sha(row["case"].encode())[:16]
        require(case_directory.resolve(strict=True) == case_directory
                and case_directory not in expected_directories, "one original raw-wire directory per case")
        a, b = case_directory / "requests.frames.bin", case_directory / "responses.frames.bin"
        requests, responses = inputs.bind(a), inputs.bind(b)
        request_frames, response_frames = frames(requests, b"HTOWNR01"), frames(responses, b"HTOWNS01")
        require(len(request_frames) == len(response_frames) == row["frames"]
                and len(requests) == row["request_bytes"] and len(responses) == row["response_bytes"],
                "every original request/response byte and frame")
        journal = Path(row["private_node_observer"]["snapshot_directory"])
        events = json.loads(inputs.bind(journal / "events.json"))
        require(len(events) == len(request_frames), "complete wire-to-Owner event association")
        ordered = bytes(32)
        for request, response, event in zip(request_frames, response_frames, events):
            require(request[16:24] == b"HTORCH03" and len(response) >= 16 + RESPONSE.size,
                    "original protocol3 request and complete response")
            header, version, count, status = RESPONSE.unpack_from(response, 16)
            require(header == b"HTORSP03" and version == 3 and status == event["expected_status"],
                    "original protocol3 response and expected status")
            require(count == (0 if status else len(event["commands"])),
                    "all original command results or complete failed-frame refusal")
            cursor = 16 + RESPONSE.size
            for command in (event["commands"] if not status else ()):
                require(len(response) - cursor >= RECORD.size, "complete original result header")
                opcode, error, value, size = RECORD.unpack_from(response, cursor)
                cursor += RECORD.size
                require(opcode == command[0] and error == 0 and size <= len(response) - cursor,
                        "unmodified original result opcode/error and complete payload")
                cursor += size
            require(cursor == len(response), "exact original record stream with no trailing bytes")
            ordered = hashlib.sha256(ordered + request + response).digest()
        require(ordered.hex() == row["v3_bridge"]["ordered_wire_sha256"],
                "entire original native wire hash chain")
        expected_files.update((a, b))
        expected_directories.add(case_directory)
        total += len(request_frames)
        rows.append(dict(case=row["case"], frames=len(request_frames),
                         request_bytes=len(requests), request_sha256=sha(requests),
                         response_bytes=len(responses), response_sha256=sha(responses),
                         ordered_wire_sha256=ordered.hex()))
    files, directories = set(), set()
    for path in root.rglob("*"):
        state = path.lstat()
        require(not path.is_symlink(), "no raw-wire aliases")
        if stat.S_ISDIR(state.st_mode):
            directories.add(path)
        else:
            require(stat.S_ISREG(state.st_mode) and state.st_nlink == 1,
                    "ordinary single-link raw-wire evidence")
            files.add(path)
    require(files == expected_files and directories == expected_directories
            and len(rows) == 35 and total == 6344,
            "complete original35 transport population")
    return dict(cases=35, frames=6344, complete_files=70, rows=rows,
                original_protocol_or_numeric_values_normalized=False)


def compare_record(path, row, inputs):
    raw = inputs.bind(path, row["sha256"])
    require(len(raw) == row["bytes"]
            and stat.S_IMODE(Path(path).stat().st_mode) == row["mode"],
            "complete original input bytes and physical mode: " + str(path))
    return raw


def execution(directory, expected, command, budget, inputs, live=False):
    receipt = json.loads(inputs.bind(directory / "runner.json"))
    require(receipt == expected and receipt["argv"] == command
            and receipt["timeout_seconds"] == budget, "exact original phase command and budget")
    admission35.complete_exit(receipt)
    require(not receipt["running_descendants_after_cleanup"], "original phase has no remaining process")
    if not live:
        admission35.complete_runner(receipt)
    for name in ("stdout", "stderr"):
        raw = inputs.bind(directory / ("runner." + name), receipt[name + "_sha256"])
        require(len(raw) == receipt[name + "_bytes"], "all original phase streams")
    return receipt


def read_group(directory, build_directory, build, bodies, build_sha, inputs,
               torch_python, supervisor_python, source_directory):
    directory = Path(directory).resolve(strict=True)
    source_directory = Path(source_directory).resolve(strict=True)
    raw = inputs.bind(directory / "report.json")
    report = json.loads(raw)
    original_counts = admission35.qualify_current35(report, build_sha, directory, inputs)
    common = ["--build-directory", str(build_directory), "--expected-build-sha256", build_sha,
              "--output", str(directory)]
    commands = (
        ("native_and_live_reference", "native", 730, [str(torch_python), "-B",
         str(adapter.ROOT / "tests/current_runtime_torch.py"), "--source-observation",
         str(directory / "torch-source.json"), "--", str(source_directory / "worker.py"),
         "--phase", "native", *common]),
        ("strict_report", "strict", 60, [str(supervisor_python), "-I", "-S", "-B",
         str(source_directory / "worker.py"), "--phase", "strict", *common]),
        ("copied_controls", "controls", 90, [str(supervisor_python), "-I", "-S", "-B",
         str(source_directory / "worker.py"), "--phase", "controls", *common]),
    )
    for name, phase, budget, command in commands:
        execution(directory / (name + "-execution"), report["executions"][name],
                  command, budget, inputs, live=phase == "native")
        reference = report["current_adapter_stages"][phase]
        require(reference["path"] == phase + "-stage.json", "fixed original stage report path")
        stage_raw = inputs.bind(directory / reference["path"], reference["sha256"])
        require(len(stage_raw) == reference["bytes"], "complete original phase report")
        stage = json.loads(stage_raw)
        require(stage["status"] == "PASS" and stage["phase"] == phase
                and stage["actual_build_sha256"] == build_sha
                and stage["source_sha256"] == source_bridge.SOURCE
                and stage["native_sha256"] == source_bridge.IMAGE
                and stage["functions"] == 2044 and stage["native_units"] == 37
                and stage["changed_inputs"] == []
                and stage["reference_or_numeric_assertions_changed"] is False,
                "actual same-image original35 phase")
        for path, record in stage["inputs"].items():
            compare_record(path, record, inputs)
    require(set(report["current_adapter_stages"]) == {"native", "strict", "controls"},
            "all original35 phases represented")
    for path, record in report["checked_inputs"].items():
        compare_record(path, record, inputs)
    require(report["input_recheck_errors"] == [] and report["all_inputs_unchanged"] is True,
            "coordinator retained all actual unchanged inputs")
    owner, expected_adaptation = adapter.configure(build, bodies, build_directory, inputs)
    actual_adaptation = json.loads(inputs.bind(directory / "identity-adapter.json"))
    require(actual_adaptation == expected_adaptation,
            "reconstruct the complete explicit current/source identity adapter")
    wrapper = json.loads(inputs.bind(directory / "observer-report.json"))
    original_wrapper_raw = inputs.bind(directory / "observer-report.before-build-binding.json")
    copied_wrapper = dict(wrapper)
    cold_binding = copied_wrapper.pop("cold_build_admission")
    current_binding = copied_wrapper.pop("current_adapter_binding")
    require(copied_wrapper == json.loads(original_wrapper_raw)
            and current_binding["original_wrapper_sha256"] == sha(original_wrapper_raw)
            and current_binding["identity_adapter_sha256"] ==
                sha(inputs.bind(directory / "identity-adapter.json"))
            and current_binding["original_wrapper_fields_unchanged"] is True
            and current_binding["original_numeric_report_unchanged"] is True,
            "complete original wrapper preserved before the separate current binding")
    require(cold_binding["schema"] == "heptatorch.current-runtime.cold-build-admission.v1"
            and cold_binding["status"] == "ADMITTED_CURRENT_COLD_BUILD"
            and cold_binding["source_sha256"] == source_bridge.SOURCE
            and cold_binding["native_sha256"] == source_bridge.IMAGE
            and cold_binding["build_sha256"] == build_sha and cold_binding["functions"] == 2044
            and cold_binding["units"] == 37
            and cold_binding["native_executed_by_admission"] is False
            and cold_binding["Torch_executed_by_admission"] is False
            and cold_binding["runtime_qualification_inferred"] is False,
            "build identity is separate from actual original35 execution")
    for table in (cold_binding["files"], current_binding["inputs"]):
        for path, record in table.items():
            compare_record(path, record, inputs)
    original = json.loads(inputs.bind(directory / "original-report.json"))
    domain = source_bridge.recorded_domain(original["rows"], directory / "observer/owners", inputs)
    wire_result = wire(original, directory, inputs)
    census = []
    for path in sorted(directory.rglob("*")):
        state = path.lstat()
        require(not path.is_symlink(), "complete actual result tree has no aliases")
        if stat.S_ISDIR(state.st_mode):
            continue
        require(stat.S_ISREG(state.st_mode) and state.st_nlink == 1,
                "complete actual result tree has only ordinary files")
        data = inputs.bind(path)
        census.append(dict(path=path.relative_to(directory).as_posix(), bytes=len(data),
                           sha256=sha(data), mode=stat.S_IMODE(state.st_mode)))
    return dict(report_sha256=sha(raw), original_report_predicates=original_counts,
                actual_identity_adapter_sha256=sha(inputs.bind(directory / "identity-adapter.json")),
                source_domain=domain, original_wire=wire_result, complete_output_census=census,
                original_records_modified=False, native_or_Torch_executed_by_reader=False)
