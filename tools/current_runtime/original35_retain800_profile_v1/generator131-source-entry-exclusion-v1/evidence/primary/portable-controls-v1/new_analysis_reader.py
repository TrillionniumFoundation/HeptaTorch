"""Independent native births and complete original Generator raw population."""
import argparse
import builtins
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import struct
import subprocess
import sys
import traceback
import types
from analysis_derivation import verify_derived_reader

BIRTH_SHA = "1ee2500fff0c8071bd5ddfdf89d5f95ebbcd56b123aefcc33e07d0e8085f7185"
PROBE = "4b4d4ac159ac16c2ce03239ecbf4e84e98e88c95e87ce49bb973a1eee5d5a0ec"
REORDER = "ef6be0ab8c0cf04c04e3466d20c6fdc9af853e32e715fd53a65e124d19d54648"
SCHEMA = "heptatorch.generator131.independent-process-population.v1"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")

def need(ok, message):
    if not ok: raise ValueError("Generator population: " + message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def save(path, value):
    Path(path).write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")

def normalized(value):
    return json.loads(json.dumps(value, sort_keys=True, allow_nan=False))

def relative(root, name):
    need(type(name) is str and name, "nonempty original relative path")
    path = PurePosixPath(name)
    need(not path.is_absolute() and str(path) == name
         and all(part not in ("", ".", "..") for part in path.parts), "canonical original relative path")
    result = Path(root).joinpath(*path.parts)
    need(result.resolve(strict=True) == result.absolute(), "no source or output symlink")
    return result

class Reads:
    def __init__(self, bind=None):
        self.bind, self.rows, self.physical = bind, {}, {}
    def read(self, path, expected=None):
        path = Path(path).absolute()
        need(path.resolve(strict=True) == path, "canonical complete input")
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single-link regular original")
        raw = path.read_bytes() if self.bind is None else self.bind(path, expected)
        after = path.lstat()
        need(type(raw) is bytes and all(getattr(before, k) == getattr(after, k) for k in FIELDS),
             "stable entire original read")
        row = dict(**identity(raw), mode=stat.S_IMODE(after.st_mode))
        need(expected is None or row["sha256"] == expected, "whole original SHA: " + str(path))
        physical = {k: getattr(after, k) for k in FIELDS}
        need(self.rows.setdefault(str(path), row) == row
             and self.physical.setdefault(str(path), physical) == physical,
             "repeated complete bytes and physical identity")
        return raw
    def unchanged(self):
        for name, row in list(self.rows.items()): self.read(Path(name), row["sha256"])
        return True

def module(path, raw, name):
    result = types.ModuleType(name); result.__file__ = str(path)
    builtins.exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result

class Capture:
    def __init__(self, output, births, allowed):
        self.output, self.births_module, self.allowed = Path(output), births, set(allowed)
        self.births, self.attempts = None, []
    def __getattr__(self, name):
        # Original ReferenceAudit.run retains real subprocess.run and its Popen.
        return getattr(subprocess, name)
    def Popen(self, argv, *args, **kwargs):
        if self.births is None: self.births = self.births_module.Births(self.output, self.allowed)
        row = dict(index=len(self.attempts), argv=list(argv), returned=False, birth_index=None, error=None)
        self.attempts.append(row); save(self.output / "attempts.json", self.attempts)
        before = len(self.births.rows)
        try:
            process = self.births.Popen(argv, *args, **kwargs)
            need(len(self.births.rows) == before + 1, "one original Popen birth")
            row.update(returned=True, birth_index=before, pid=process.pid)
            return process
        except BaseException:
            row["error"] = traceback.format_exc()
            if len(self.births.rows) == before + 1: row["birth_index"] = before
            raise
        finally: save(self.output / "attempts.json", self.attempts)
    def finish(self, success):
        need(self.births is not None or not success, "actual original population exists")
        rows = [] if self.births is None else self.births.finish(success)
        if success:
            need(len(self.attempts) == len(rows)
                 and all(r["returned"] is True and r["error"] is None and r["birth_index"] == i
                         for i, r in enumerate(self.attempts)), "all attempted native calls captured")
        return rows

def owner_snapshot(root, row, observe, owner, reads):
    need(row["passed"] is True and row["error"] is None, "complete original owner observation")
    def payload(record, compressed=False):
        raw = reads.read(relative(root, record["path"]))
        if compressed: raw = gzip.decompress(raw)
        need(identity(raw) == {k: record[k] for k in ("bytes", "sha256")},
             "every original owner byte and compressed EOF")
        return raw
    control = payload(row["control_raw"])
    need(len(control) == 264 and struct.unpack_from("<2Q", control, 32) == (row["pointer"], row["length"])
         and struct.unpack_from("<Q", control, 192)[0] == 1
         and control[128:192] == bytes(64) and control[256:264] == bytes(8), "entire original control")
    raw = payload(row["raw"], True)
    need(len(raw) == row["length"] and bool(row["pointer"]) == bool(raw), "whole actual owner extent")
    if not raw or raw[:8] == b"HTCGST01":
        decoded = observe.decode_generator(raw, row["pointer"])
        verification = dict(native_compact_owner_header_and_unique_records=True,
                            every_live_state_5056_bytes_captured=True)
    else:
        decoded = owner.decode_owner(raw, row["pointer"]); verification = owner.verify_snapshot(decoded)
        need(verification["all_original_84Q_predicates_retained"] is True, "original Tensor owner predicates")
        decoded = dict(decoded, family="tensor")
    need(json.loads(payload(row["decoded"], True)) == normalized(decoded)
         and row["family"] == decoded["family"] and row["verification"] == normalized(verification),
         "original owner decoding recomputed from whole bytes")
    return raw, decoded


def original_population(index, report, tool_images):
    """Require exact equality with every original group, including all probes."""
    group = index["selected_group"]
    names = ["oracle24", "native11", "entry59", "dispatch"] if group == "all" else [group]
    need(set(report["groups"]) == set(names), "exact original group inventory")
    expected_audits = [dict(relative_directory=name + "/native",
                           rows=report["groups"][name]["native_children"]) for name in names]
    need(index["audits"] == expected_audits,
         "each complete independent audit equals its original group report in order")
    expected_tools = []
    if "entry59" in names:
        rows = list(report["groups"]["entry59"]["tool_and_probe_processes"])
        need(len(rows) == 71, "whole original entry59 tool/probe snapshot")
        if "dispatch" in names:
            probes = report["groups"]["dispatch"]["probe_processes"]
            need(len(probes) == 31, "all original dispatcher ABI probe records")
            rows += probes
        expected_tools = [dict(relative_directory="entry59/tool-and-probe-processes", rows=rows)]
    need(index["tools"] == expected_tools, "exact complete original tool and dispatcher probe ledger")
    need(index["tool_images"] == sorted(tool_images), "fixed complete compiler and linker image population")
    calls = index["oracle_definition_calls"]
    need(len(calls) == int("oracle24" in names), "all and only original oracle definition invocations")
    return dict(original_groups=names, whole_group_audits=len(expected_audits),
                whole_original_tool_records=sum(len(row["rows"]) for row in expected_tools))


def readback_population(output, bind=None, classify=None, analysis=None):
    """classify(body, owner_bytes, capacity=None) returns a source-bound dict.

    A missing classifier leaves expectation construction explicitly pending.
    This reader never reads or derives expected rows from observer trace output.
    """
    need(__debug__, "assertion-enabled reader")
    root = Path(output).resolve(strict=True); reads = Reads(bind)
    raw_index = reads.read(root / "independent-population.json"); index = json.loads(raw_index)
    need(index["schema"] == SCHEMA and index["original_exit_code"] == 0
         and index["capture_complete"] is True and index["hardware_observer_used_for_expected_population"] is False,
         "successful independent original collection")
    report_raw = reads.read(root / "report.json", index["original_report"]["sha256"])
    need(identity(report_raw) == index["original_report"], "entire unchanged original report")
    report = json.loads(report_raw); group = index["selected_group"]
    groups = {"all": {"oracle24", "native11", "entry59", "dispatch"},
              "oracle24": {"oracle24"}, "native11": {"native11"}, "entry59": {"entry59"}}[group]
    need(set(report["groups"]) == groups and all(r["status"] == "PASS" for r in report["groups"].values())
         and report["all_inputs_unchanged"] is True, "all original comparisons and inputs")
    if group == "all":
        need(report["cases"] == 131 and report["status"] == "PASS_CURRENT3632_GENERATOR131",
             "all original 131 cases under one profile")
    else: need(report["status"] == "PASS_SELECTED_GROUP_ONLY", "original selected-group result")
    package = Path(index["package_directory"]).resolve(strict=True)
    manifest = json.loads(reads.read(package / "package-manifest.json"))
    need(manifest["schema"] == "heptatorch.generator3632-original-qualification-source.v1",
         "fixed complete original profile")
    for name, pin in manifest["files"].items():
        raw = reads.read(relative(package, name), pin["sha256"])
        need(identity(raw) == {k: pin[k] for k in ("bytes", "sha256")}
             and reads.rows[str(package / name)]["mode"] == pin["mode"], "whole package source and mode")
    actual = {p.relative_to(package).as_posix() for p in package.rglob("*") if p.is_file()}
    need(actual == set(manifest["files"]) | {"package-manifest.json"}, "complete package file census")
    need(verify_derived_reader(reads.read(package / "process_population.py"), Path(__file__).read_bytes())
         and identity(reads.read(package / "process_births.py"))["sha256"] == BIRTH_SHA,
         "whole original basis, exact new analysis-reader derivation, and unchanged Births")
    previous = sys.modules.get("admission")
    try:
        admission = module(package / "admission.py", reads.read(package / "admission.py"), "population_admission")
        sys.modules["admission"] = admission
        observe = module(package / "observe.py", reads.read(package / "observe.py"), "population_observe")
        path = root / "executed-tensor-owner.py"
        owner = module(path, reads.read(path, report["tensor_observer_source_inverse"]["executed_sha256"]),
                       "population_owner")
        owner.bind_profile(report["source_sha256"], report["native_sha256"], 3632)
    finally:
        if previous is None: sys.modules.pop("admission", None)
        else: sys.modules["admission"] = previous
    original_groups = original_population(index, report,
        {admission.COMPILER, admission.LINKER, admission.RUNTIME_LINKER, admission.OLD_LINKER})
    if index["oracle_definition_calls"]:
        need(index["oracle_definition_calls"][0]["source"] ==
             identity(reads.read(package / "pytorch_cpu_generator_oracle.py")),
             "complete original oracle source for the independent invocation")
    birth_root = root / "independent-processes"
    births = json.loads(reads.read(birth_root / "population.json"))
    attempts = json.loads(reads.read(birth_root / "attempts.json"))
    need(births == index["births"] and attempts == index["attempts"]
         and len(births) == len(attempts) > 0, "whole original attempts and birth population")
    by_pid = {}
    for i, birth in enumerate(births):
        attempt = attempts[i]
        need(birth["index"] == i and attempt["index"] == i and attempt["birth_index"] == i
             and attempt["returned"] is True and attempt["error"] is None
             and attempt["pid"] == birth["pid"] and attempt["argv"] == birth["argv"]
             and birth["started"] is True and birth["complete_actual_proc_exe_read"] is True
             and not birth.get("forced_cleanup") and not birth.get("capture_failed")
             and type(birth["exit_code"]) is int and type(birth["pid"]) is int
             and type(birth["start_ticks"]) is int and birth["start_ticks"] > 0,
             "every original attempt, live birth and terminal")
        directory = birth_root / ("child-%04d" % i)
        need(Path(birth["directory"]) == directory
             and json.loads(reads.read(directory / "terminal.json")) == birth, "whole independent terminal")
        born = json.loads(reads.read(directory / "birth.json"))
        need(born == dict(birth, exit_code=None), "unchanged live birth")
        raw = reads.read(directory / "birth.proc-stat.bin", birth["birth"]["sha256"])
        fields = raw[raw.rfind(b")") + 2:].split()
        need(identity(raw) == birth["birth"] and int(raw.split(b" ", 1)[0]) == birth["pid"]
             and int(fields[1]) == birth["parent_pid"] and int(fields[19]) == birth["start_ticks"],
             "independent whole proc stat and start ticks")
        exe = reads.read(relative(birth_root, birth["actual_exe_artifact"]), birth["actual_proc_exe"]["sha256"])
        need(identity(exe) == birth["actual_proc_exe"] == birth["executable"]
             and birth["pid"] not in by_pid, "unique original PID and complete live executable")
        by_pid[birth["pid"]] = birth
    expected, sessions, probes, tools, matched, classifications = [], [], [], [], set(), []
    source_counts = Counter()
    def joined(row, image, exit_code):
        pid = row["pid"]
        need(pid in by_pid and pid not in matched, "bidirectional original native population")
        birth = by_pid[pid]
        need(birth["actual_proc_exe"]["sha256"] == image and birth["exit_code"] == exit_code,
             "whole independent image and original terminal")
        matched.add(pid); return birth
    def expected_row(birth, counts):
        return dict(pid=birth["pid"], start_ticks=birth["start_ticks"],
            image_sha256=birth["actual_proc_exe"]["sha256"], exit_code=birth["exit_code"],
            minimum_entry_calls=sum(counts.values()), wire_sha256_counts=dict(sorted(counts.items())))
    def count_entry(body, state, capacity, counts, pid, frame):
        if analysis is not None: analysis(body, state, capacity, pid, frame)
        if classify is None: return
        result = classify(body, state, capacity)
        need(type(result) is dict and type(result.get("reached_entry")) is bool,
             "source classifier strict reached_entry result")
        classifications.append(dict(pid=pid, frame=frame, request=identity(body),
                                    owner=identity(state), output_capacity=capacity, classification=result))
        if result["reached_entry"]: counts[identity(body)["sha256"]] += 1


    for audit in index["audits"]:
        origin = relative(root, audit["relative_directory"]); rows = audit["rows"]
        observe.require_children(rows)
        for child in rows:
            birth = joined(child, child["expected_image_sha256"], 0)
            need(child["proc_exe_sha256"] == child["expected_image_sha256"], "same actual persistent image")
            directory = relative(origin, child["directory"])
            need(json.loads(reads.read(directory / "transport.json")) == child, "entire original child report")
            request_hash, response_hash, counts = hashlib.sha256(), hashlib.sha256(), Counter()
            for number, frame in enumerate(child["frames"]):
                target = relative(origin, frame["directory"])
                need(target.parent == directory and frame["index"] == number
                     and json.loads(reads.read(target / "transport.json")) == frame
                     and frame["original_call_returned"] is True and frame["early_stdout_EOF"] is False
                     and frame["error"] is None, "every original frame and its child")
                request = reads.read(target / "request.bin", frame["request_sha256"])
                response = reads.read(target / "response.bin", frame["response_sha256"])
                need(len(request) == frame["request_bytes"] and len(response) == frame["response_bytes"]
                     and reads.read(target / "attempted-request.bin") == request
                     and len(request) >= 16 and len(response) >= 16
                     and request[:8] == b"HTOWNR01" and response[:8] == b"HTOWNS01"
                     and struct.unpack_from("<Q", request, 8)[0] == len(request) - 16
                     and struct.unpack_from("<Q", response, 8)[0] == len(response) - 16,
                     "entire actual original request and response")
                old, before = owner_snapshot(origin, frame["owner_before"], observe, owner, reads)
                new, after = owner_snapshot(origin, frame["owner_after"], observe, owner, reads)
                body, reply = request[16:], response[16:]
                if reply[:8] == b"HTCGRS01":
                    need(len(reply) >= 64 and after["family"] in ("empty", "generator"), "original CG reply")
                    code, size, live, allocation, last, epoch, reserved = struct.unpack_from("<7Q", reply, 8)
                    need(reserved == 0 and size == len(reply) - 64
                         and (live, allocation, last, epoch) ==
                         (after["live"], after["allocation"], after["last"], after["epoch"])
                         and frame["generator_reply_bound_to_full_physical_owner"] is True,
                         "CG reply matches complete physical owner")
                    if code:
                        need(size == 0 and old == new
                             and frame["owner_before"]["pointer"] == frame["owner_after"]["pointer"],
                             "entire original refused CG owner")
                    elif len(body) >= 64 and body[:8] == b"HTCGEN01":
                        op, handle, count, start = struct.unpack_from("<4Q", body, 8)
                        if op in (4, 5):
                            offset = after["records"][str(handle)]["offset"] + 32
                            need(reply[64:] == new[offset:offset + (8 if op == 4 else 5056)],
                                 "whole actual original seed or RNG state")
                        if op == 18: need(reply[64:] == new[start:start + count], "whole physical dump")
                else:
                    need(reply[:8] == b"HTORSP03" and len(reply) >= 32, "original Tensor reply")
                    version, count, code = struct.unpack_from("<3Q", reply, 8)
                    need(version == 3, "original Tensor reply version")
                    if code:
                        need(count == 0 and len(reply) == 32 and old == new
                             and frame["owner_before"]["pointer"] == frame["owner_after"]["pointer"],
                             "entire original refused Tensor owner")
                need(code == frame["actual_status"], "original real response status")
                count_entry(body, old, None, counts, birth["pid"], number)
                request_hash.update(request); response_hash.update(response)
            need(child["frames_completed"] == len(child["frames"])
                 and child["request_stream_sha256"] == request_hash.hexdigest()
                 and child["response_stream_sha256"] == response_hash.hexdigest(), "complete child byte streams")
            end = child["communications"][0]
            for side in ("stdout", "stderr"):
                raw = reads.read(directory / ("close-00." + side), end[side + "_sha256"])
                need(raw == b"" and end[side + "_bytes"] == 0, "actual trailing empty stream and EOF")
            sessions.append(dict(pid=birth["pid"], case=child["case"], frames=len(child["frames"]),
                                 image_sha256=birth["actual_proc_exe"]["sha256"]))
            if classify is not None:
                expected.append(expected_row(birth, counts)); source_counts.update(counts)
    for inventory in index["tools"]:
        for row in inventory["rows"]:
            need(row["started"] is True and row["stdout_EOF"] is True and row["stderr_EOF"] is True
                 and row["timed_out"] is False and row["error"] is None
                 and not row.get("outer_cleanup_required") and row["exit_code"] in (0, 2),
                 "all actual tool/probe attempts and terminals")
            birth = joined(row, row["binary_sha256"], row["exit_code"])
            need(row["proc_exe_sha256"] == row["binary_sha256"], "original complete tool/probe image")
            directory = Path(row["directory"])
            need(directory.resolve(strict=True).is_relative_to(root)
                 and json.loads(reads.read(directory / "process.json")) == row, "whole tool process record")
            streams = {}
            for side, filename in (("input", "input.bin"), ("stdout", "stdout.bin"), ("stderr", "stderr.bin")):
                streams[side] = reads.read(directory / filename, row[side + "_sha256"])
                need(len(streams[side]) == row[side + "_bytes"], "every complete original tool stream")
            need(not streams["stderr"] and (row["exit_code"] == 0 or not streams["stdout"]),
                 "original empty tool/probe refusal")
            if row["kind"] == "qualification-owned-step-probe":
                need(row["binary_sha256"] == PROBE and row["exit_code"] == 0, "fixed whole original probe")
                data = streams["input"]; need(len(data) >= 32, "complete probe length header")
                state_bytes, body_bytes, capacity, entropy_bytes = struct.unpack_from("<4Q", data)
                need(len(data) == 32 + state_bytes + body_bytes + entropy_bytes, "complete probe input")
                state = data[32:32 + state_bytes]; body = data[32 + state_bytes:32 + state_bytes + body_bytes]
                counts = Counter(); count_entry(body, state, capacity, counts, birth["pid"], 0)
                if classify is not None:
                    expected.append(expected_row(birth, counts)); source_counts.update(counts)
                probes.append(dict(pid=birth["pid"], image_sha256=PROBE))
            else:
                need(row["kind"] == "fixed-native-tool" and row["binary_sha256"] in index["tool_images"],
                     "original compiler/linker remains a tool")
                tools.append(dict(pid=birth["pid"], image_sha256=row["binary_sha256"], exit_code=row["exit_code"]))
    need(matched == set(by_pid), "no missing, duplicate or extra original native process")
    cardinality = {"all": (139, 37, 78, 24), "oracle24": (24, 24, 0, 0),
                   "native11": (5, 5, 0, 0), "entry59": (73, 2, 47, 24)}[group]
    need((len(births), len(sessions), len(probes), len(tools)) == cardinality,
         "complete original group-specific population")
    references = report["groups"].get("native11", {}).get("independent_reference_processes", [])
    need(references == index["reference_processes"], "all original independent reference attempts")
    for row in references:
        directory = Path(row["directory"])
        need(directory.resolve(strict=True).is_relative_to(root)
             and json.loads(reads.read(directory / "process.json")) == row
             and row["production_runtime"] is False and row["exit_code"] == 0
             and row["stdout_EOF"] is True and row["stderr_EOF"] is True and row["error"] is None,
             "entire original independent C++ reference result")
        for side in ("stdout", "stderr"):
            raw = reads.read(directory / (side + ".bin"), row[side + "_sha256"])
            need(len(raw) == row[side + "_bytes"] and (side != "stderr" or not raw),
                 "complete original independent reference stream")
    need(reads.unchanged(), "all original sources and raw records unchanged")
    return dict(schema="heptatorch.generator131.new-source-analysis-raw-readback.v1", status="PASS_NEW_ANALYSIS_RAW_REVALIDATION_CLASSIFICATION_PENDING",
        original_group=group, complete_original_group_join=original_groups,
        original_report=identity(report_raw), population_index=identity(raw_index),
        independent_births=len(births), applications=len(sessions) + len(probes),
        original_sessions=sessions, original_ABI_probes=probes, original_tool_processes=tools,
        independent_reference_processes=references, reference_processes_count=len(references),
        expected_population_classified=classify is not None,
        expected_native_processes=expected if classify is not None else None,
        source_derived_entry_calls=sum(source_counts.values()) if classify is not None else None,
        complete_source_classifications=classifications,
        hardware_observer_used_for_expected_population=False, all_raw_streams_and_owners_read=True,
        all_sources_and_records_unchanged=True, complete_input_reads=reads.rows,
        full35_qualification_transferred=False, full_pytorch_rewrite_complete=False)


def main(runner, argv=None):
    """Install capture around original main, retaining every failed attempt."""
    argv = list(sys.argv[1:] if argv is None else argv)
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--prepare-only", action="store_true")
    parser.add_argument("--group", default="all")
    args, _ = parser.parse_known_args(argv)
    if args.prepare_only: return runner.main(argv)
    root = args.output.resolve(); need(not root.exists(), "fresh original result directory")
    package = runner.HERE.resolve(strict=True)
    birth_raw = (package / "process_births.py").read_bytes()
    need(identity(birth_raw)["sha256"] == BIRTH_SHA, "whole unchanged original Births source")
    births = module(package / "process_births.py", birth_raw, "original_generator_births")
    admission, processes = sys.modules["admission"], sys.modules["processes"]
    capture = Capture(root / "independent-processes", births,
        {runner.IMAGE, PROBE, REORDER, admission.COMPILER, admission.LINKER,
         admission.RUNTIME_LINKER, admission.OLD_LINKER})
    audits, tools, exec_calls = [], [], []
    originals = dict(loaded_module=runner.loaded_module, Audit=runner.Audit, ToolAudit=runner.ToolAudit,
                     subprocess=processes.subprocess, controls=sys.modules.get("controls"))
    need("exec" not in runner.__dict__, "one original oracle definitions hook")
    original_oracle = (package / "pytorch_cpu_generator_oracle.py").read_bytes()
    need(identity(original_oracle)["sha256"] == runner.ORACLE, "whole original oracle definitions")
    controls = module(package / "controls.py", (package / "controls.py").read_bytes(), "controls")
    sys.modules["controls"] = controls
    def observed_audit(*values, **keywords):
        value = originals["Audit"](*values, **keywords); audits.append(value); return value
    def observed_tools(*values, **keywords):
        value = originals["ToolAudit"](*values, **keywords); tools.append(value); return value
    def observed_load(path, raw, name):
        value = originals["loaded_module"](path, raw, name)
        if Path(path).resolve(strict=True) == package / "client.py":
            need(identity(raw)["sha256"] == runner.ORIGINALS["client.py"]
                 and value.subprocess is subprocess, "whole original client subprocess authority")
            value.subprocess = capture
        return value
    def observed_exec(code, scope):
        expected = compile(original_oracle, scope["__file__"], "exec", dont_inherit=True, optimize=0)
        need(not exec_calls and isinstance(code, types.CodeType)
             and code.co_filename == expected.co_filename and code.co_code == expected.co_code
             and code.co_consts == expected.co_consts and code.co_names == expected.co_names
             and scope["__name__"] == "generator712_original24_definitions",
             "one exact complete original oracle definition program")
        exec_calls.append(dict(path=scope["__file__"], source=identity(original_oracle)))
        builtins.exec(code, scope)
        need(scope["PLAN"] == runner.PLAN and scope["subprocess"] is subprocess, "original oracle authorities")
        scope["subprocess"] = capture
    processes.subprocess = capture; controls.subprocess = capture; controls.Audit = observed_audit
    runner.Audit, runner.ToolAudit = observed_audit, observed_tools
    runner.loaded_module, runner.exec = observed_load, observed_exec
    exit_code, error, capture_error, population = 1, None, None, None
    try: exit_code = runner.main(argv)
    except BaseException: error = traceback.format_exc()
    finally:
        try:
            if exit_code != 0:
                for audit in audits: audit.cleanup()
            original_raw = (root / "report.json").read_bytes(); original = json.loads(original_raw)
            population = capture.finish(exit_code == 0)
            index = dict(schema=SCHEMA, package_directory=str(package), selected_group=args.group,
                original_exit_code=exit_code, original_report=identity(original_raw),
                capture_complete=exit_code == 0, births=population, attempts=capture.attempts,
                oracle_definition_calls=exec_calls,
                tool_images=sorted({admission.COMPILER, admission.LINKER,
                                    admission.RUNTIME_LINKER, admission.OLD_LINKER}),
                audits=[dict(relative_directory=str(a.output.relative_to(root)), rows=a.reports()) for a in audits],
                tools=[dict(relative_directory=str(t.directory.relative_to(root)), rows=list(t.rows)) for t in tools],
                reference_processes=original["groups"].get("native11", {}).get("independent_reference_processes", []),
                hardware_observer_used_for_expected_population=False)
            save(root / "independent-population.json", index)
            if exit_code == 0: save(root / "independent-population-readback.json", readback_population(root))
        except BaseException:
            capture_error = traceback.format_exc()
            if capture.births is not None:
                try: capture.finish(False)
                except BaseException: capture_error += "\n" + traceback.format_exc()
        processes.subprocess = originals["subprocess"]
        runner.Audit, runner.ToolAudit = originals["Audit"], originals["ToolAudit"]
        runner.loaded_module = originals["loaded_module"]; runner.__dict__.pop("exec", None)
        if originals["controls"] is None: sys.modules.pop("controls", None)
        else: sys.modules["controls"] = originals["controls"]
        success = exit_code == 0 and error is None and capture_error is None
        result = dict(schema=SCHEMA, status="PASS_COMPLETE_CAPTURE_CLASSIFICATION_PENDING" if success else "FAIL",
            original_exit_code=exit_code, error=error, capture_error=capture_error,
            original_attempts=len(capture.attempts), independent_births=0 if population is None else len(population),
            original_functions_and_comparisons_changed=False, hardware_observer_read=False, full35_qualified=False)
        if root.is_dir(): save(root / "independent-population-result.json", result)
        print(json.dumps(result, sort_keys=True))
    return 0 if success else 1
