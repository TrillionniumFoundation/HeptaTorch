#!/usr/bin/env python3
"""Bounded actual nested backward allocation/rollback control using the original Owner probe."""
import argparse
import base64
import hashlib
import json
import math
import os
from pathlib import Path
import resource
import signal
import stat
import struct
import subprocess
import sys
import time
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NATIVE = ROOT / "tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1"
_common = (NATIVE / "common.py").read_bytes()
if len(_common) != 5155 or hashlib.sha256(_common).hexdigest() != "3f5c43d2c271a51059d29fd159d96da68ab0730be966a6c5efd3e0b68b560605":
    raise ValueError("whole original native custody module")
C = types.ModuleType("nested_allocation_original_custody")
C.__file__ = str(NATIVE / "common.py")
exec(compile(_common, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)

BASE = 139264
MAX_OWNER = 16777216
MAX_RAW_ITEM = 67108864
HIGH_AS = 536870912
PAGE = 4096
MAX_FILLERS = 48
MAX_PROCESSES = 48
PROCESS_SECONDS = 120
TOTAL_SECONDS = 600
RAW_PART = 32768
RAW_MARKER = "HEPTATORCH_ALLOCATION_RAW_V1 "
REPORT_MARKER = "HEPTATORCH_ALLOCATION_REPORT_V1 "
EMPTY_SHA256 = hashlib.sha256(b"").hexdigest()


def whole(raw):
    C.need(type(raw) is bytes, "whole raw bytes")
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


class NativeDeadline(TimeoutError):
    pass


class Budget:
    def __init__(self):
        self.started = time.monotonic()
        self.processes = 0
        self.old_handler = None
        self.armed = False

    def alarm(self, unused_signum, unused_frame):
        raise NativeDeadline("complete actual native setup/search exceeded 600 seconds")

    def arm(self):
        C.need(not self.armed and signal.getitimer(signal.ITIMER_REAL) == (0.0, 0.0),
               "one explicit native deadline, no overwritten timer")
        self.old_handler = signal.signal(signal.SIGALRM, self.alarm)
        signal.setitimer(signal.ITIMER_REAL, TOTAL_SECONDS)
        self.started = time.monotonic()
        self.armed = True

    def disarm(self):
        if self.armed:
            signal.setitimer(signal.ITIMER_REAL, 0.0)
            signal.signal(signal.SIGALRM, self.old_handler)
            self.armed = False

    def remaining(self):
        left = TOTAL_SECONDS - (time.monotonic() - self.started)
        if left <= 0:
            raise NativeDeadline("complete actual native setup/search deadline")
        return left

    def next_process(self):
        self.remaining()
        C.need(self.processes < MAX_PROCESSES, "at most48 complete private processes")
        self.processes += 1
        return self.processes


class RawEvidence:
    def __init__(self, output):
        self.output = output
        self.directory = output / "raw-cas"
        self.directory.mkdir(parents=True, exist_ok=False)
        self.rows = {}

    def capture(self, label, raw):
        C.need(type(label) is str and label and type(raw) is bytes and len(raw) <= MAX_RAW_ITEM,
               "complete bounded raw evidence item")
        identity = whole(raw)
        name = identity["sha256"] + ".bin"
        target = self.directory / name
        key = identity["sha256"]
        if key not in self.rows:
            C.write_bytes(target, raw)
            self.rows[key] = dict(path=target.relative_to(self.output).as_posix(),
                                  identity=identity, labels=[])
        row = self.rows[key]
        C.need(row["identity"] == identity and C.regular(target, identity)[0] == raw,
               "complete deduplicated evidence readback")
        if label not in row["labels"]:
            row["labels"].append(label)
        return dict(path=row["path"], identity=dict(identity))

    def collect_setup(self, setup):
        if not setup.exists():
            return
        for path in sorted(setup.rglob("*")):
            C.need(not path.is_symlink(), "no linked setup evidence")
            if path.is_dir():
                continue
            C.need(path.is_file(), "one regular complete setup evidence file")
            raw, unused = C.regular(path)
            self.capture("setup-file:" + path.relative_to(self.output).as_posix(), raw)

    def transport(self, stream=None):
        stream = sys.stdout if stream is None else stream
        for key in sorted(self.rows):
            row = self.rows[key]
            raw, unused = C.regular(self.output / row["path"], row["identity"])
            C.need(whole(raw) == row["identity"], "whole original bytes before console transport")
            count = (len(raw) + RAW_PART - 1) // RAW_PART
            begin = dict(kind="begin", path=row["path"], complete_identity=row["identity"],
                         labels=row["labels"], part_count=count, part_bytes_bound=RAW_PART)
            stream.write(RAW_MARKER + json.dumps(begin, sort_keys=True) + "\n")
            for ordinal in range(count):
                offset = ordinal * RAW_PART
                part = raw[offset:offset + RAW_PART]
                item = dict(kind="part", path=row["path"], ordinal=ordinal, offset_bytes=offset,
                            bytes=len(part), sha256=hashlib.sha256(part).hexdigest(),
                            base64=base64.b64encode(part).decode("ascii"))
                stream.write(RAW_MARKER + json.dumps(item, sort_keys=True) + "\n")
            end = dict(kind="end", path=row["path"], complete_identity=row["identity"],
                       part_count=count, complete_bytes=len(raw))
            stream.write(RAW_MARKER + json.dumps(end, sort_keys=True) + "\n")
        stream.flush()


def clean_native_result(row):
    return (row.get("started") is True
            and type(row.get("exit_code")) is int and row["exit_code"] == 0
            and row.get("stdout_EOF") is True and row.get("stderr_EOF") is True
            and row.get("limit_applied_before_exec") is True
            and row.get("timed_out") is False and row.get("forced_cleanup") is False
            and row.get("protocol_valid") is True and row.get("error") is None
            and row.get("stderr") == dict(bytes=0, sha256=EMPTY_SHA256))


def classify(row, returned_owner, original_owner, expected_owner):
    """Classify only a complete actual native response, never a process failure."""
    if not clean_native_result(row):
        return "NONQUALIFYING_PROCESS_OR_PROTOCOL"
    if not (type(returned_owner) is bytes and type(original_owner) is bytes
            and type(expected_owner) is bytes and original_owner and expected_owner):
        return "UNEXPECTED_CLEAN_NATIVE_RESPONSE"
    if type(row.get("returned_bytes")) is not int:
        return "UNEXPECTED_CLEAN_NATIVE_RESPONSE"
    status = row.get("actual_status")
    if type(status) is not int:
        return "UNEXPECTED_CLEAN_NATIVE_RESPONSE"
    records = row.get("complete_records")
    if not (type(records) is list and all(type(r) is dict
            and set(r) == {"opcode", "value", "payload_hex"}
            and type(r["opcode"]) is int and type(r["value"]) is int
            and type(r["payload_hex"]) is str for r in records)):
        return "UNEXPECTED_CLEAN_NATIVE_RESPONSE"
    if (row.get("returned_bytes") == 64 and status == 0
            and records == [dict(opcode=57, value=1, payload_hex="")]
            and returned_owner == expected_owner):
        return "BACKWARD_SUCCESS_EXACT_OWNER"
    if (row.get("returned_bytes") == 64 and status == 0
            and records == [dict(opcode=98, value=0, payload_hex="")]
            and returned_owner == original_owner):
        return "EMPTY_READ_SUCCESS_EXACT_OWNER"
    if (row.get("returned_bytes") == 32 and status == 3
            and records == [] and returned_owner == original_owner):
        return "ALLOCATION3_EXACT_OWNER_ROLLBACK"
    return "UNEXPECTED_CLEAN_NATIVE_RESPONSE"


def free_extents(raw, observer):
    memory = observer.Memory(raw)
    slots, pool, start = memory.slots, memory.original.pool, memory.start
    C.need(type(raw) is bytes and 0 < len(raw) <= MAX_OWNER
           and BASE == observer.base.BASE and start + pool == len(raw),
           "complete real bounded original Owner geometry")
    count = memory.q(BASE + 32)
    table = BASE + 128 + 512 * slots
    C.need(0 <= count <= slots + 1 and table + 16 * (slots + 1) <= start,
           "original slots-plus-one free extent table")
    rows, previous_end = [], 0
    for ordinal in range(count):
        offset, length = struct.unpack_from("<2Q", raw, table + ordinal * 16)
        C.need(length > 0 and offset % 16 == length % 16 == 0
               and previous_end <= offset <= pool and length <= pool - offset,
               "sorted complete aligned free extent inside original pool")
        rows.append(dict(ordinal=ordinal, offset=offset, bytes=length))
        previous_end = offset + length
    return dict(owner=whole(raw), slots=slots, pool_bytes=pool, pool_start=start,
                table_offset=table, count=count, rows=rows,
                maximum_free_bytes=max((r["bytes"] for r in rows), default=0))


def original_limits(limit):
    # Same limits/empty environment as the original native Owner transport.
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    resource.setrlimit(resource.RLIMIT_AS, (limit, limit))


class Probe:
    def __init__(self, executable, identity, output, wire, evidence, budget):
        self.executable = executable
        self.identity = identity
        self.output = output
        self.wire = wire
        self.evidence = evidence
        self.budget = budget
        self.rows = []

    def run(self, state, command, limit, label):
        ordinal = self.budget.next_process()
        C.need(type(limit) is int and PAGE <= limit <= HIGH_AS and limit % PAGE == 0,
               "finite whole-page actual RLIMIT_AS")
        C.need(type(state) is bytes and 0 < len(state) <= MAX_OWNER,
               "complete genuine bounded Owner input")
        C.need(len(command) == 4 and command[0] in (57, 98),
               "one fixed public backward57 or empty-read98 request")
        request = self.wire.packet([command])
        C.need(len(request) == 96, "identical complete one-record request allocation")
        capacity = 64
        raw = struct.pack("<4Q", len(state), len(request), capacity, 0) + state + request
        C.need(len(raw) <= 33554432, "original complete private probe input bound")
        tool_before, tool_fact = C.regular(self.executable, self.identity)
        C.need(whole(tool_before) == self.identity, "whole actual original Owner probe before exec")
        row = dict(ordinal=ordinal, label=label, argv=[str(self.executable)],
                   limit_bytes=limit, capacity=capacity, entropy_bytes=0,
                   complete_tool=self.identity, complete_tool_fact=tool_fact,
                   input=self.evidence.capture(label + "/input", raw),
                   request=self.evidence.capture(label + "/request", request),
                   owner_before=self.evidence.capture(label + "/owner-before", state),
                   deadline_seconds=min(PROCESS_SECONDS, self.budget.remaining()),
                   started=False, exit_code=None, stdout_EOF=False, stderr_EOF=False,
                   limit_applied_before_exec=False, timed_out=False,
                   forced_cleanup=False, protocol_valid=False, error=None)
        started, child, stdout, stderr, returned_owner, deadline = time.monotonic(), None, b"", b"", None, None
        self.rows.append(row)
        try:
            child = subprocess.Popen([str(self.executable)], stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=self.output,
                env={"PATH": ""}, preexec_fn=lambda: original_limits(limit))
            row.update(started=True, limit_applied_before_exec=True, pid=child.pid)
            stdout, stderr = child.communicate(raw, timeout=row["deadline_seconds"])
            row.update(exit_code=child.returncode, stdout_EOF=True, stderr_EOF=True)
            C.need(type(child.returncode) is int and child.returncode == 0 and stderr == b"",
                   "clean actual native exit and empty complete stderr")
            C.need(len(stdout) >= 24, "complete original private response header")
            returned, size, actual_capacity = struct.unpack_from("<3Q", stdout)
            C.need(actual_capacity == capacity and returned <= capacity and size <= MAX_OWNER
                   and len(stdout) == 24 + capacity + size,
                   "complete actual private response and Owner extent")
            status, records = self.wire.parse(stdout[24:24 + returned])
            returned_owner = stdout[24 + capacity:]
            row.update(protocol_valid=True, returned_bytes=returned, actual_status=status,
                complete_records=[dict(opcode=r["opcode"], value=r["value"],
                                       payload_hex=r["payload"].hex()) for r in records],
                owner_after=self.evidence.capture(label + "/owner-after", returned_owner))
        except BaseException as error:
            row["error"] = traceback.format_exc()
            if isinstance(error, (subprocess.TimeoutExpired, NativeDeadline)):
                row["timed_out"] = True
            if isinstance(error, NativeDeadline):
                deadline = error
            if child is not None and child.poll() is None:
                row["forced_cleanup"] = True
                child.kill()
            if child is not None:
                try:
                    stdout, stderr = child.communicate(timeout=5)
                    row.update(exit_code=child.returncode, stdout_EOF=True, stderr_EOF=True)
                except BaseException:
                    row["cleanup_error"] = traceback.format_exc()
        finally:
            row.update(stdout=C.identity(stdout), stderr=C.identity(stderr),
                       stdout_raw=self.evidence.capture(label + "/stdout", stdout),
                       stderr_raw=self.evidence.capture(label + "/stderr", stderr),
                       elapsed_seconds=time.monotonic() - started)
            tool_after, after_fact = C.regular(self.executable, self.identity)
            C.need(tool_after == tool_before and after_fact == tool_fact,
                   "whole actual probe unchanged across each real private process")
            row["complete_tool_fact_after"] = after_fact
            C.write(self.output / "private-processes" / ("%02d.json" % ordinal), row)
        if deadline is not None:
            raise deadline
        self.budget.remaining()
        return row, returned_owner


def setup_owner(binary, output, wire, observer, native_run, fixture_run, evidence, budget, report):
    active = native_run.Run(binary, output / "setup", wire, observer, HIGH_AS)
    report["actual_native_started"] = True
    report["active_pid"] = active.session.pid
    try:
        state = fixture_run.graph(active, [2], "shared-leaf-diamond", "allocation-setup")
        for name, handle in state["leaves"].items():
            row = active.call([(91, handle)], "allocation-setup/" + name + "/grad-unallocated",
                              readonly=True)[0]
            C.need(row["value"] == 0 and row["payload"] == b"",
                   "no existing gradient allocation before capacity exhaustion")
        active.audit("allocation-setup/native-audit-before-capacity-fill")
        handles = dict(state["leaves"], p=state["p"], q=state["q"],
                       root=state["root"], seed=state["seed"])
        before_facts = {name:active.memory("allocation-setup/before/" + name).tensor(handle)
                        for name, handle in handles.items()}
        root_id = before_facts["root"]["node"]
        C.need(0 < root_id <= 65535, "actual admitted bounded nested root descriptor")
        queue_bytes = 56 + 40 * (root_id + 1)
        aligned_queue = (queue_bytes + 15) & ~15
        fillers = []
        for ordinal in range(MAX_FILLERS + 1):
            budget.remaining()
            snapshot = active.owner("allocation-capacity/%02d/before" % ordinal)
            inventory = free_extents(snapshot["bytes"], observer)
            if inventory["maximum_free_bytes"] < aligned_queue:
                break
            C.need(ordinal < MAX_FILLERS, "at most48 genuine noAD filler Tensors")
            amount = min(inventory["maximum_free_bytes"] - 256, (1048576 - 4096) & ~15) & ~15
            C.need(amount >= 16, "genuine filler makes finite original pool progress")
            row = fixture_run.tensor_row([amount // 8], [0.0] * (amount // 8), False)
            handle = active.create(row, "allocation-capacity/%02d/filler" % ordinal)
            after = active.owner("allocation-capacity/%02d/after" % ordinal)
            fillers.append(dict(ordinal=ordinal, public_handle=handle,
                                requested_data_bytes=amount, before=inventory,
                                after=free_extents(after["bytes"], observer)))
        frozen = active.owner("allocation-input/frozen")
        inventory = free_extents(frozen["bytes"], observer)
        C.need(inventory["maximum_free_bytes"] < aligned_queue,
               "actual unchanged queue allocation cannot fit any current real free extent")
        memory = observer.Memory(frozen["bytes"])
        after_facts = {name:memory.tensor(handle) for name, handle in handles.items()}
        C.need(after_facts == before_facts,
               "all real nested graph descriptors Storage Version and data unchanged by fillers")
        command = (57, state["root"], state["seed"], 1)
        empty = (98, state["root"], 0, 0)
        C.need(len(wire.packet([command])) == len(wire.packet([empty])) == 96,
               "matched input lengths for only public opcode57 versus empty98")
        fixture_run.backward(active, state["root"], state["seed"], 1,
                             "allocation-high-session/first-backward")
        expected = active.owner("allocation-high-session/complete-before-grad-publication")
        expected_inventory = free_extents(expected["bytes"], observer)
        C.need(expected_inventory["pool_bytes"] > inventory["pool_bytes"],
               "actual successful nested backward expanded the original pool")
        unused, gradients = fixture_run.gradients(active, state, "allocation-high-session/gradients")
        active.audit("allocation-high-session/native-audit")
        report["setup"] = dict(graph="shared-leaf-diamond", shape=[2],
            complete_state=state, complete_before_filler_graph=before_facts,
            complete_after_filler_graph=after_facts, root_descriptor=root_id,
            exact_original_queue_bytes=queue_bytes, aligned_queue_bytes=aligned_queue,
            complete_fillers=fillers, frozen_inventory=inventory,
            successful_inventory=expected_inventory, no_private_state_mutation=True,
            graph_data_and_Versions_preserved=True,
            before_owner=evidence.capture("frozen-genuine-owner", frozen["bytes"]),
            successful_owner=evidence.capture("successful-genuine-owner", expected["bytes"]),
            complete_actual_gradients=gradients,
            graph_claim="Sub(Mul(x,y),Mul(x,z)); same x parent accumulates after both incoming edges")
        report["setup_session"] = active.finish()
        budget.remaining()
        return frozen["bytes"], expected["bytes"], command, empty
    except BaseException:
        try:
            active.failure()
        finally:
            for name in ("requests", "responses"):
                handle = getattr(active.session, name, None)
                if handle is not None and not handle.closed:
                    handle.flush()
                    handle.close()
        raise


def find_window(probe, frozen, expected, backward_command, empty_command):
    attempts = []
    def observe(command, limit, label):
        row, after = probe.run(frozen, command, limit, label)
        classification = classify(row, after, frozen, expected)
        observation = dict(ordinal=row["ordinal"], limit_bytes=limit,
                           command=list(command), classification=classification)
        attempts.append(observation)
        C.need(classification != "UNEXPECTED_CLEAN_NATIVE_RESPONSE",
               "a clean unrelated status or changed Owner is never an allocation result")
        return classification, observation

    outcome, high = observe(backward_command, HIGH_AS, "initial-high57")
    C.need(outcome == "BACKWARD_SUCCESS_EXACT_OWNER",
           "private high-limit57 exactly reproduces genuine session whole Owner")
    outcome, high_empty = observe(empty_command, HIGH_AS, "initial-high98")
    C.need(outcome == "EMPTY_READ_SUCCESS_EXACT_OWNER",
           "private empty98 starts from and returns exact same Owner")
    lo, hi = 1, HIGH_AS // PAGE
    selected = None
    for ordinal in range(18):
        if lo > hi:
            break
        middle = (lo + hi) // 2
        limit = middle * PAGE
        outcome, row = observe(backward_command, limit, "search-%02d-57" % ordinal)
        if outcome == "ALLOCATION3_EXACT_OWNER_ROLLBACK":
            empty_outcome, empty_row = observe(empty_command, limit, "search-%02d-98" % ordinal)
            if empty_outcome == "EMPTY_READ_SUCCESS_EXACT_OWNER":
                selected = dict(limit_bytes=limit, backward=row, empty=empty_row)
                break
            lo = middle + 1
        elif outcome == "BACKWARD_SUCCESS_EXACT_OWNER":
            hi = middle - 1
        else:
            lo = middle + 1
    if selected is None:
        # At most two adjacent page controls; no unbounded platform-dependent search.
        for ordinal, pages in enumerate(sorted({max(1, hi), max(1, lo - 1)})):
            if pages > HIGH_AS // PAGE:
                continue
            limit = pages * PAGE
            outcome, row = observe(backward_command, limit, "adjacent-%02d-57" % ordinal)
            if outcome != "ALLOCATION3_EXACT_OWNER_ROLLBACK":
                continue
            empty_outcome, empty_row = observe(empty_command, limit, "adjacent-%02d-98" % ordinal)
            if empty_outcome == "EMPTY_READ_SUCCESS_EXACT_OWNER":
                selected = dict(limit_bytes=limit, backward=row, empty=empty_row)
                break
    C.need(selected is not None,
           "no clean same-limit empty98 / allocation3 window found: actual allocator qualification remains unclosed")
    triples = []
    for ordinal in range(2):
        high_outcome, high = observe(backward_command, HIGH_AS, "confirm-%d-high57" % ordinal)
        empty_outcome, empty = observe(empty_command, selected["limit_bytes"], "confirm-%d-low98" % ordinal)
        low_outcome, low = observe(backward_command, selected["limit_bytes"], "confirm-%d-low57" % ordinal)
        C.need(high_outcome == "BACKWARD_SUCCESS_EXACT_OWNER"
               and empty_outcome == "EMPTY_READ_SUCCESS_EXACT_OWNER"
               and low_outcome == "ALLOCATION3_EXACT_OWNER_ROLLBACK",
               "complete repeated high57 / same-low98 / low57 native triple")
        triples.append(dict(ordinal=ordinal, high57=high, low98=empty, low57=low))
    return dict(complete_search_attempts=attempts, selected=selected, complete_repeated_triples=triples,
                signals_timeouts_and_startup_failures_count_as_success=False,
                direct_allocator_hard_limit_used=False, exact_failure_instruction_instrumented=False)


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--input-sha256", required=True)
    ap.add_argument("--build", type=Path, required=True)
    ap.add_argument("--private-probe-build", type=Path)
    ap.add_argument("--side", choices=("a", "b"), required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    C.need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
           and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
           and os.sysconf("SC_PAGE_SIZE") == PAGE, "isolated CPython3.12 -I -S -B and fixed4096-byte page")
    output = args.output.absolute()
    C.need(output.resolve() == output and not output.exists(), "fresh canonical allocation output")
    output.mkdir(parents=True)
    evidence, budget, inputs = RawEvidence(output), Budget(), C.Inputs()
    report = dict(schema="heptatorch.f64.nested-sub.actual-allocation-control.v1",
        status="FAIL_ALLOCATION_QUALIFICATION_UNCLOSED", side=args.side,
        actual_native_started=False, actual_Torch=False, full_PyTorch_compatibility=False,
        production_runtime_changed=False, main27_fixture_changed=False,
        native_limits=dict(high_address_bytes=HIGH_AS, max_private_processes=MAX_PROCESSES,
                           process_seconds=PROCESS_SECONDS, total_native_seconds=TOTAL_SECONDS,
                           max_owner_bytes=MAX_OWNER, response_capacity=64, entropy_bytes=0),
        direct_one_GiB_allocator_hard_limit_used=False, error=None)
    primary, gate, build, main_identity, probe = None, None, None, None, None
    try:
        raw = inputs.bind(HERE / "allocation-input.json", args.input_sha256)
        I = C.decode(raw)
        report["allocation_input"] = whole(raw)
        C.need(I["schema"] == "heptatorch.f64.nested-sub.allocation-followup-input.v1"
               and I["status"] == "PENDING_ACTUAL_ALLOCATION_CONTROL"
               and I["limits"] == report["native_limits"],
               "fixed independent follow-up input and finite unchanged limits")
        def bind(pin):
            body = inputs.bind(C.relative(ROOT, pin["path"]), pin)
            C.need(whole(body) == {k:pin[k] for k in ("blob_sha","bytes","sha256")},
                   "complete follow-up fixed dependency")
            return body
        def module(pin, name):
            bind(pin)
            return inputs.module(C.relative(ROOT, pin["path"]), pin, name)
        C.need(bind(I["program"]) == Path(__file__).read_bytes(), "entire actually executed follow-up source")
        main_raw = bind(I["main_fixture"])
        main_identity = whole(main_raw)
        F = C.decode(main_raw)
        C.need(F["schema"] == "heptatorch.f64.nested-sub.native-fixture-input.v1"
               and F["status"] == "PENDING_ACTUAL_SOURCE_AND_NATIVE"
               and F["native_address_limit"] == HIGH_AS and len(F["case_plan"]) == 27,
               "unchanged published27 fixture, independent follow-up")
        for pin in I["layout_sources"].values():
            bind(pin)
        bind(F["dependencies"]["common"])
        bind(F["dependencies"]["owner_client"])
        fixture_run = module(F["programs"]["run"], "allocation_unchanged_fixture")
        C.need(fixture_run.plan() == F["case_plan"], "entire original27 fixed plan retained")
        gate = module(F["programs"]["gate"], "allocation_unchanged_build_gate")
        build = args.build.resolve(strict=True)
        built = gate.validate_build_directory(build, main_identity, report)
        built_raw = inputs.bind(build / "result.json")
        C.need(C.decode(built_raw) == built, "complete original actual build admission")
        expected = C.decode(bind(F["source_construction"]))
        C.need(built["candidate_source"] == expected["candidate_source"]
               and built["private_probe"]["actual_relocations"] == 31789,
               "exact candidate source and original Owner probe relocation population")
        binary = (build / "cold" / args.side / "heptatorch").resolve(strict=True)
        executable = (build / "entry-probe").resolve(strict=True)
        binary_raw = inputs.bind(binary, built["image"])
        probe_raw = inputs.bind(executable, built["private_probe"]["image"])
        if args.private_probe_build is not None:
            private_spec = I["private_output_capacity"]
            private_admitter = module(private_spec["programs"]["admission"],
                                      "allocation_explicit_private_probe_admission")
            executable, probe_raw, private_fact = private_admitter.admit(
                C, ROOT, private_spec, args.private_probe_build, build, built_raw, inputs)
            report["private_output_capacity"] = private_fact
        C.need(binary_raw[:6] == probe_raw[:6] == b"\x7fELF\x02\x01",
               "complete actual cold and private ELF identities")
        report.update(actual_cold_image=whole(binary_raw), actual_private_probe=whole(probe_raw),
                      candidate_source=expected["candidate_source"])
        wire = module(F["dependencies"]["wire"], "allocation_original_wire")
        R = module(F["dependencies"]["original_native_run"], "allocation_original_Run")
        O = module(F["dependencies"]["observer"], "allocation_original_observer")
        O.initialize(inputs, {"dependencies": {"memory_observer": F["dependencies"]["memory_observer"]}})
        budget.arm()
        frozen, successful, backward_command, empty_command = setup_owner(
            binary, output, wire, O, R, fixture_run, evidence, budget, report)
        probe = Probe(executable, whole(probe_raw), output, wire, evidence, budget)
        report["search"] = find_window(probe, frozen, successful, backward_command, empty_command)
        budget.remaining()
        report.update(status="PASS_ACTUAL_NESTED_BACKWARD_ALLOCATION3_WHOLE_OWNER_ROLLBACK_ONLY",
                      actual_native_allocation3_observed=True,
                      two_complete_confirmed_triples=True,
                      no_live_state_word_modified=True)
    except BaseException as error:
        primary = error
        report["error"] = traceback.format_exc()
    finally:
        budget.disarm()
        report["native_elapsed_seconds"] = time.monotonic() - budget.started
        report["actual_private_process_count"] = budget.processes
        report["complete_private_processes"] = [] if probe is None else probe.rows
        try:
            report["complete_inputs"] = inputs.rows
            report["complete_inputs_after"] = inputs.recheck()
            if gate is not None and build is not None and main_identity is not None:
                gate.validate_build_directory(build, main_identity, report)
            evidence.collect_setup(output / "setup")
        except BaseException as error:
            report["status"] = "FAIL_ALLOCATION_QUALIFICATION_UNCLOSED"
            report["final_retention_or_identity_error"] = traceback.format_exc()
            if primary is None:
                primary = error
        report["all_distinct_raw_evidence"] = [evidence.rows[k] for k in sorted(evidence.rows)]
        report["raw_transport"] = dict(marker=RAW_MARKER.strip(), complete_bytes=True,
                                       part_bytes=RAW_PART, full_final_report_also_transported=True)
        C.write(output / "report.json", report)
        report_raw, unused = C.regular(output / "report.json")
        full_report = evidence.capture("complete-final-report-json", report_raw)
        evidence.transport()
        print(REPORT_MARKER + json.dumps(dict(status=report["status"],
            complete_report=full_report, unique_raw_files=len(evidence.rows),
            actual_private_processes=budget.processes, actual_Torch=False), sort_keys=True), flush=True)
    if primary is not None:
        raise primary


if __name__ == "__main__":
    main()
