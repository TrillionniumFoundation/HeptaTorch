"""Real native opcode158 shift qualification; Torch runs in a separate fixed collector."""
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import select
import signal
import struct
import sys
import time
import traceback

META_KEYS = {"dtype", "width", "shape", "strides", "offset", "storage_bytes",
             "numel", "logical_hex", "physical_hex"}
UPSTREAM = "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
OBSERVED_ORACLE_BUILD = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"


def check_meta(A, value):
    A.need(type(value) is dict and set(value) == META_KEYS, "entire exact reference tensor metadata schema")
    A.need(value["dtype"] == 2 and type(value["dtype"]) is int
           and value["width"] == 8 and type(value["width"]) is int, "exact I64 reference dtype")
    A.need(type(value["shape"]) is list and type(value["strides"]) is list
           and len(value["shape"]) == len(value["strides"]) <= 64
           and all(type(x) is int and 0 <= x < (1 << 63) for x in value["shape"] + value["strides"]),
           "entire exact reference geometry")
    A.need(type(value["numel"]) is int and value["numel"] == math.prod(value["shape"])
           and type(value["offset"]) is int and value["offset"] >= 0
           and type(value["storage_bytes"]) is int and value["storage_bytes"] >= 0,
           "exact reference extent")
    for key in ("logical_hex", "physical_hex"):
        A.need(type(value[key]) is str and bytes.fromhex(value[key]).hex() == value[key],
               "canonical complete reference bytes")
    A.need(len(bytes.fromhex(value["logical_hex"])) == value["numel"] * 8
           and len(bytes.fromhex(value["physical_hex"])) == value["storage_bytes"], "complete reference byte extents")


def bind_reference(A, I, cases, raw):
    reference = A.decode(raw)
    A.need(reference["schema"] == "heptatorch.i64-shift.actual-torch-reference.v1"
           and reference["status"] == "PASS_FIXED_TORCH_I64_SHIFT_REFERENCE"
           and reference["upstream_commit"] == reference["source_semantics_commit"] == UPSTREAM
           and type(reference["actual_oracle_build_commit"]) is str
           and reference["actual_oracle_build_commit"] == OBSERVED_ORACLE_BUILD
           and reference["Torch_executed"] is True and reference["native_HIA_executed"] is False,
           "complete actual fixed Torch reference contract")
    A.need(A.same(reference["cases_source"], I["programs"]["cases"]), "exact fixed reference input program")
    rows, observations = cases.cases(), reference["cases"]
    A.need(type(observations) is list and len(observations) == len(rows) == 27, "all27 original Torch input pairs")
    success, failures = 0, 0
    for row, observation in zip(rows, observations):
        A.need(type(observation) is dict and set(observation) == {"input", "left", "right", "results"}
               and A.same(observation["input"], row), "complete ordered reference case and original input")
        for side in ("left", "right"):
            meta, desc = observation[side], row[side]
            check_meta(A, meta)
            logical = b"".join(word.to_bytes(8, "little") for word in cases.logical_words(desc)).hex()
            wanted = dict(dtype=2, width=8, shape=desc["shape"], strides=desc["strides"],
                          offset=desc["offset"], storage_bytes=desc["storage_elements"] * 8,
                          numel=math.prod(desc["shape"]), logical_hex=logical, physical_hex=desc["physical_hex"])
            A.need(A.same(meta, wanted), "entire actual Torch input Storage, values and layout")
        A.need(type(observation["results"]) is list and len(observation["results"]) == 5,
               "all five actual Torch operations")
        for action, result in zip(row["actions"], observation["results"]):
            A.need(type(result) is dict and type(result["action"]) is int and result["action"] == action
                   and result["name"] == cases.ACTIONS[action], "exact ordered operation identity")
            expected = cases.expected_logical(row, action)
            if row["expected_error"] == 2:
                A.need(set(result) == {"action", "name", "status", "error_type", "error_message"}
                       and result["status"] == "error" and result["error_type"] == "RuntimeError"
                       and type(result["error_message"]) is str
                       and result["error_message"] and expected is None, "complete genuine Torch broadcast refusal")
                failures += 1
            else:
                A.need(set(result) == {"action", "name", "status", "default"} and result["status"] == "success",
                       "complete genuine successful Torch operation")
                check_meta(A, result["default"])
                out = result["default"]
                A.need(out["offset"] == 0 and out["shape"] == expected["shape"]
                       and out["logical_hex"] == expected["logical_hex"],
                       "actual Torch and independent full-width integer oracle agree")
                success += 1
    A.need(success == 130 and failures == 5, "all135 fixed actual Torch outcomes")
    return reference


def metadata_from_memory(value):
    return {key: value[key] for key in META_KEYS}


def input_witness(memory, handle):
    """All input-owned bytes, excluding unrelated global allocator metadata."""
    public = memory.row(1, handle)
    node = memory.node(public[6])
    data_row, data = memory.storage(node[27])
    result = dict(public=list(public), descriptor=list(node), data_row=list(data_row),
                  data_hex=data.hex(), version_row=list(memory.row(3, node[28])))
    if node[0] > 4:
        hold = memory.row(6, node[13])
        row, geometry = memory.storage(hold[2])
        result.update(geometry_hold=list(hold), geometry_storage=list(row), geometry_hex=geometry.hex())
    return result



class Run:
    def __init__(self, A, custody, wire, observe, cases, binary, output):
        self.A, self.custody, self.wire, self.observe, self.cases = A, custody, wire, observe, cases
        self.output = output
        class RecordingSession(wire.Session):
            def send(self, raw):
                assert self.input is not None
                at = 0
                while at < len(raw):
                    _, ready, _ = select.select([], [self.input], [], 10)
                    assert ready and self.poll() is None
                    count = os.write(self.input, raw[at:])
                    assert count > 0
                    self.stdin_capture.write(raw[at:at + count])
                    self.stdin_capture.flush()
                    at += count
                if self.directory:
                    self.requests.write(raw)
                    self.requests.flush()

            def read_exact(self, fd, n, timeout=120):
                result = bytearray()
                until = time.monotonic() + timeout
                while len(result) < n:
                    ready, _, _ = select.select([fd], [], [], max(0, until - time.monotonic()))
                    assert ready, ("read deadline", n, len(result), self.poll())
                    part = os.read(fd, n - len(result))
                    if part:
                        self.stdout_capture.write(part)
                        self.stdout_capture.flush()
                    assert part, ("early EOF", n, len(result), self.poll())
                    result.extend(part)
                return bytes(result)

        self.session = RecordingSession(binary, directory=output / "transport")
        self.session.stdin_capture = (output / "native.stdin.raw").open("xb")
        self.session.stdout_capture = (output / "native.stdout.raw").open("xb")
        self.frames, self.snapshots = [], []
        self.rollback_bytes = 0
        self.closed = False

    def owner(self, label, retain=False):
        value = self.session.owner()
        if retain:
            raw = value["bytes"]
            pin = self.A.identity(raw)
            zipped = gzip.compress(raw, compresslevel=6, mtime=0)
            path = self.output / "owners" / (pin["sha256"] + ".bin.gz")
            if path.exists():
                self.A.need(self.custody.read(path, self.A.identity(zipped)) == zipped, "whole repeated Owner snapshot")
            else:
                self.A.put(path, zipped)
            self.snapshots.append(dict(label=label, frame=self.session.frames,
                pointer=value["pointer"], length=value["length"], uncompressed=pin,
                gzip=dict(path=str(path), **self.A.identity(zipped))))
        return value

    def call(self, commands, label, expected_status=0):
        before = self.owner(label + "-before", True) if expected_status else None
        request = self.wire.packet(commands)
        response = self.session.exchange(request)
        status, result = self.wire.parse(response)
        self.frames.append(dict(frame=self.session.frames, label=label, commands=len(commands),
            expected_status=expected_status, observed_status=status,
            operation158_count=sum(c[0] == 158 for c in commands),
            request=self.A.identity(request), response=self.A.identity(response)))
        self.A.need(type(status) is int and status == expected_status, "exact native frame status: " + label)
        if expected_status:
            after = self.owner(label + "-after", True)
            self.A.need(before == after and not result, "whole exact committed Owner rollback: " + label)
            self.rollback_bytes += before["length"]
        else:
            self.A.need(len(result) == len(commands)
                        and [r["opcode"] for r in result] == [c[0] for c in commands],
                        "complete native result count and opcode order")
        return result

    def create(self, desc):
        geometry = self.cases.geometry(desc)
        raw = bytes.fromhex(desc["physical_hex"])
        return (147, 1, 1, self.wire.Payload(geometry), len(geometry), self.wire.Payload(raw), len(raw), 0)

    def alias(self, handle, desc):
        geometry = self.cases.geometry(desc)
        return (147, 1, 6, handle, self.wire.Payload(geometry), len(geometry), 0, 0)

    def metadata(self, query, read, handle, expected):
        raw = query["payload"]
        self.A.need(len(raw) % 8 == 0, "whole native metadata words")
        q = struct.unpack("<" + "Q" * (len(raw) // 8), raw)
        rank = len(expected["shape"])
        self.A.need(query["opcode"] == read["opcode"] == 147
            and query["value"] == read["value"] == handle, "query and read bind real native handle")
        self.A.need(len(q) == 14 + 2 * rank
            and q[:6] == (1, 2, rank, expected["numel"], expected["offset"], expected["storage_bytes"] // 8)
            and q[8:12] == (0, 0, 0, 0)
            and list(q[14:14 + rank]) == expected["shape"]
            and list(q[14 + rank:]) == expected["strides"]
            and read["payload"].hex() == expected["logical_hex"], "whole native metadata and exact logical values")
        self.A.need((handle >> 24 & 255) == 1 and (q[6] >> 24 & 255) == 2 and (q[7] >> 24 & 255) == 3,
                    "real Tensor, Storage and Version handle kinds")
        self.A.need((q[12] == q[13] == 0) if rank <= 4 else
                    ((q[12] >> 24 & 255) == 6 and q[13] == 64 + 16 * rank),
                    "exact dynamic geometry ownership")
        return q

    def memory(self, label, retain=False):
        return self.observe.Memory(self.owner(label, retain)["bytes"])

    def close(self, expected_success):
        if self.closed:
            return self.close_report
        self.session.close_input()
        until = time.monotonic() + 5
        while self.session.poll() is None and time.monotonic() < until:
            time.sleep(.001)
        forced = self.session.poll() is None
        if forced:
            try:
                os.kill(self.session.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            until = time.monotonic() + 5
            while self.session.poll() is None and time.monotonic() < until:
                time.sleep(.001)
        streams = {}
        for role in ("stderr", "output"):
            fd = getattr(self.session, role)
            raw, eof, cap_hit = bytearray(), False, False
            until = time.monotonic() + 5
            while len(raw) <= 65536:
                remaining = until - time.monotonic()
                if remaining <= 0:
                    break
                ready, _, _ = select.select([fd], [], [], remaining)
                if not ready:
                    break
                part = os.read(fd, min(65536, 65537 - len(raw)))
                if not part:
                    eof = True
                    break
                raw.extend(part)
                if role == "output":
                    self.session.stdout_capture.write(part)
                    self.session.stdout_capture.flush()
                if len(raw) > 65536:
                    cap_hit = True
                    break
            name = "native.stderr" if role == "stderr" else "native.stdout-tail"
            pin = self.A.put(self.output / name, bytes(raw))
            streams[role] = dict(file=pin, EOF=eof, prefix_only=not eof, cap_hit=cap_hit,
                                 retention_cap_bytes=65536)
        for field in ("output", "stderr", "marker", "ack", "read_control"):
            fd = getattr(self.session, field)
            if fd is not None:
                os.close(fd)
                setattr(self.session, field, None)
        self.session.requests.close()
        self.session.responses.close()
        self.session.stdin_capture.close()
        self.session.stdout_capture.close()
        report = dict(pid=self.session.pid, frames=self.session.frames,
                      executable_sha256=self.session.binary_sha256, rows=self.session.rows,
                      exit_code=self.session.poll(), responses_before_stdin_eof=True,
                      forced_cleanup=forced, streams=streams)
        self.A.put(self.output / "transport" / "transport.json", self.A.encode(report))
        self.closed, self.close_report = True, report
        if expected_success:
            self.A.need(not forced and report["exit_code"] == 0
                and all(s["EOF"] and not s["cap_hit"] and s["file"]["bytes"] == 0 for s in streams.values()),
                "native exit0, complete empty stderr and no extra response bytes")
        return report

    def replay_transport(self):
        pairs = [("requests.frames.bin", b"HTOWNR01", "request"),
                 ("responses.frames.bin", b"HTOWNS01", "response")]
        pins = {}
        for name, magic, role in pairs:
            path = self.output / "transport" / name
            raw = self.custody.read(path, limit=32 << 20)
            at, count = 0, 0
            while at < len(raw):
                self.A.need(at + 16 <= len(raw), "complete retained transport header")
                observed_magic, length = struct.unpack_from("<8sQ", raw, at)
                self.A.need(observed_magic == magic and 32 <= length <= 1 << 20,
                            "exact retained transport framing")
                at += 16
                self.A.need(at + length <= len(raw) and count < len(self.frames), "complete retained frame body")
                body = raw[at:at + length]
                self.A.need(self.A.identity(body) == self.frames[count][role], "entire retained original frame bytes")
                if role == "response":
                    status, records = self.wire.parse(body)
                    self.A.need(status == self.frames[count]["observed_status"], "complete replayed response status")
                at += length
                count += 1
            self.A.need(at == len(raw) and count == len(self.frames) == self.session.frames,
                        "all original requests and responses retained once")
            pins[role] = dict(path=str(path), **self.A.identity(raw))
            wire_path = self.output / ("native.stdin.raw" if role == "request" else "native.stdout.raw")
            wire_raw = self.custody.read(wire_path, limit=32 << 20)
            self.A.need(wire_raw == raw, "all actual pipe bytes equal the complete framed stream")
            pins[role + "_actual_pipe_bytes"] = dict(path=str(wire_path), **self.A.identity(wire_raw))
        return pins


def execute_case(run, observation):
    A, wire, row = run.A, run.wire, observation["input"]
    commands = [run.create(row["left"])]
    if row["relation"] == "independent":
        commands.append(run.create(row["right"]))
    elif row["relation"] == "shared-storage":
        commands.append(run.alias(wire.reference(1), row["right"]))
    else:
        A.need(row["relation"] == "same-handle", "known original Tensor relation")
    right_index = len(commands)
    commands += [(147, 1, 2, wire.reference(1)), (147, 1, 3, wire.reference(1)),
                 (147, 1, 2, wire.reference(right_index)), (147, 1, 3, wire.reference(right_index))]
    records = run.call(commands, row["id"] + "-create")
    handles = [records[0]["value"], records[right_index - 1]["value"]]
    queries = [run.metadata(records[-4], records[-3], handles[0], observation["left"]),
               run.metadata(records[-2], records[-1], handles[1], observation["right"])]
    shared = row["relation"] != "independent"
    A.need((queries[0][6] == queries[1][6]) == shared
           and (queries[0][7] == queries[1][7]) == shared
           and (handles[0] == handles[1]) == (row["relation"] == "same-handle"),
           "complete actual Tensor, Storage and Version input relation")
    before = run.memory(row["id"] + "-before", True)
    before_witness = [input_witness(before, h) for h in handles]
    for side, handle in zip(("left", "right"), handles):
        A.need(A.same(metadata_from_memory(before.tensor(handle)), observation[side]),
               "entire live native input matches actual independent Torch")
    outputs, results = [], []
    if row["expected_error"] is not None:
        for result in observation["results"]:
            run.call([(158, 1, result["action"], *handles)],
                     row["id"] + "-" + result["name"], expected_status=2)
            results.append(dict(action=result["action"], name=result["name"], native_status=2))
    else:
        commands = []
        for result in observation["results"]:
            ordinal = len(commands) + 1
            commands += [(158, 1, result["action"], *handles),
                         (147, 1, 2, wire.reference(ordinal)),
                         (147, 1, 3, wire.reference(ordinal))]
        records = run.call(commands, row["id"] + "-all-five-operations")
        after = run.memory(row["id"] + "-results", True)
        for index, expected in enumerate(observation["results"]):
            value, query, read = records[index * 3:index * 3 + 3]
            A.need(value["opcode"] == 158 and value["payload"] == b"", "exact shift result schema")
            q = run.metadata(query, read, value["value"], expected["default"])
            actual = after.tensor(value["value"])
            A.need(A.same(metadata_from_memory(actual), expected["default"]),
                   "entire native output shape, strides, logical bytes and physical Storage equal actual Torch")
            A.need(actual["offset"] == actual["version"] == 0, "fresh output at zero offset and version")
            outputs.append(dict(handle=value["value"], storage=q[6], version=q[7]))
            results.append(dict(action=expected["action"], name=expected["name"],
                                native_status=0, actual=metadata_from_memory(actual)))
        for field, originals in (("handle", handles), ("storage", [q[6] for q in queries]),
                                 ("version", [q[7] for q in queries])):
            values = [x[field] for x in outputs]
            A.need(len(set(values)) == len(values) and not set(values).intersection(originals),
                   "each output owns independent " + field)
    after = run.memory(row["id"] + "-after", True)
    A.need(before_witness == [input_witness(after, h) for h in handles],
           "every complete input-owned region unchanged by all operations")
    run.call([(147, 1, 5, h) for h in [x["handle"] for x in outputs] + list(dict.fromkeys(handles))],
             row["id"] + "-release")
    released = run.memory(row["id"] + "-released", True)
    A.need(released.live_tensor_count() == 0 and released.geometry_holds() == {},
           "all finite case Tensor and dynamic geometry owners released")
    return dict(id=row["id"], relation=row["relation"], pid=run.session.pid,
                results=results, complete_input_regions_unchanged=True,
                independent_outputs=True, all_public_and_geometry_owners_released=True)


def protocol_controls(run, reference):
    wire, A = run.wire, run.A
    row = reference["cases"][0]["input"]
    records = run.call([run.create(row["left"]), run.create(row["right"])], "protocol-inputs")
    left, right = [r["value"] for r in records]
    refuses = [
        ("version", (158, 0, 4, left, right), 7),
        ("action-zero", (158, 1, 0, left, right), 7),
        ("action-six", (158, 1, 6, left, right), 7),
        ("action-max", (158, 1, (1 << 64) - 1, left, right), 7),
        ("reserved40", (158, 1, 4, left, right, 1, 0, 0), 7),
        ("reserved48", (158, 1, 5, left, right, 0, 1, 0), 7),
        ("reserved56", (158, 1, 4, left, right, 0, 0, 1), 7),
        ("missing-left", (158, 1, 4, 0, right), 1),
        ("missing-right", (158, 1, 5, left, 0), 1),
    ]
    labels = []
    for label, command, code in refuses:
        run.call([command], "protocol-" + label, expected_status=code)
        labels.append(label)
    floating = dict(dtype=0, width=4, shape=[], strides=[], offset=0,
                    storage_elements=1, physical_hex=struct.pack("<f", 1.0).hex())
    float_handle = run.call([run.create(floating)], "unsupported-f32-create")[0]["value"]
    run.call([(158, 1, 4, float_handle, right)], "unsupported-f32", expected_status=7)
    labels.append("unsupported-f32")
    run.call([(147, 1, 5, float_handle)], "unsupported-f32-release")
    run.call([(158, 1, 5, float_handle, right)], "stale-handle", expected_status=1)
    labels.append("stale-handle")
    run.call([(158, 1, 4, left, right), (158, 1, 6, left, right)],
             "late-failure-rolls-back-new-shift-output", expected_status=7)
    labels.append("late-transaction-rollback")
    expected = reference["cases"][0]["results"][4]["default"]
    records = run.call([(158, 1, 5, left, right),
                        (147, 1, 2, wire.reference(1)), (147, 1, 3, wire.reference(1))],
                       "same-process-recovery-after-twelve-refusals")
    output = records[0]["value"]
    run.metadata(records[1], records[2], output, expected)
    A.need(A.same(metadata_from_memory(run.memory("recovered-output", True).tensor(output)), expected),
           "same-process recovered output matches full actual Torch")
    run.call([(147, 1, 5, output), (147, 1, 5, left), (147, 1, 5, right)], "protocol-release")
    current = run.memory("protocol-final-release", True)
    A.need(current.live_tensor_count() == 0 and current.geometry_holds() == {}, "all protocol-case owners released")
    A.need(len(labels) == 12, "exact twelve malformed/dtype/stale/late-refusal transactions")
    return dict(refusals=labels, whole_owner_rollback=True, same_process_recovered_full_output=True,
                recovery_pid=run.session.pid, recovery_output=expected)


def same_frame_controls(run, reference):
    wire, A = run.wire, run.A
    observation = reference["cases"][6]
    row = observation["input"]
    commands = [run.create(row["left"]), run.create(row["right"]),
                (158, 1, 4, wire.reference(1), wire.reference(2)),
                (158, 1, 5, wire.reference(1), wire.reference(2)),
                (147, 1, 2, wire.reference(3)), (147, 1, 3, wire.reference(3)),
                (147, 1, 2, wire.reference(4)), (147, 1, 3, wire.reference(4)),
                (147, 1, 5, wire.reference(3)), (147, 1, 5, wire.reference(4)),
                (147, 1, 5, wire.reference(1)), (147, 1, 5, wire.reference(2))]
    records = run.call(commands, "same-frame-create-shift-query-read-release")
    run.metadata(records[4], records[5], records[2]["value"], observation["results"][3]["default"])
    run.metadata(records[6], records[7], records[3]["value"], observation["results"][4]["default"])
    current = run.memory("same-frame-final", True)
    A.need(current.live_tensor_count() == 0 and current.geometry_holds() == {}, "same-frame complete lifecycle release")
    return dict(operations=2, request_local_operand_references=True, request_local_output_references=True,
                actual_logical_bytes_compared=True, complete_lifecycle_in_one_frame=True)


def run_native(A, custody, I, repository, binary, expected_binary_pin,
               reference_path, reference_pin, output):
    """Called only by the fixed joint bridge after complete source and two-cold validation."""
    A.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "actual isolated -I -S -B native bridge")
    A.need(os.uname().sysname == "Linux" and os.uname().machine == "x86_64",
           "real x86-64 Linux native process")
    repository, binary = Path(repository).absolute(), Path(binary).absolute()
    own_path = Path(__file__).absolute()
    A.need(own_path == A.relative(repository, "continuation/i64_bitwise_shift_v1/native_worker.py")
           and str(own_path) in custody.files, "joint bridge bound this complete worker before import")
    own_source = custody.read(own_path, custody.files[str(own_path)]["identity"], 1 << 20)
    reference_path, output = Path(reference_path).absolute(), Path(output).absolute()
    image = custody.read(binary, expected_binary_pin, 1 << 24)
    A.need(len(image) >= 64 and image[:6] == b"\x7fELF\x02\x01"
           and struct.unpack_from("<H", image, 16)[0] == 2
           and struct.unpack_from("<H", image, 18)[0] == 62, "complete actual x86-64 executable")
    case_pin = I["programs"]["cases"]
    case_raw = custody.read(A.relative(repository, case_pin["path"]), case_pin, 1 << 20)
    cases = A.load_module(case_raw, A.relative(repository, case_pin["path"]), "fixed_i64_shift_native_inputs")
    raw = custody.read(reference_path, reference_pin, 32 << 20)
    reference = bind_reference(A, I, cases, raw)
    helpers = {}
    for role in ("owner_client", "wire", "observer"):
        pin = I["native_helpers"][role]
        path = A.relative(repository, pin["path"])
        helpers[role] = (path, custody.read(path, pin, 1 << 20))
    A.need(helpers["wire"][0].with_name("owner_client.py") == helpers["owner_client"][0],
           "fixed relative transport helper path")
    wire = A.load_module(helpers["wire"][1], helpers["wire"][0], "fixed_i64_shift_native_wire")
    observe = A.load_module(helpers["observer"][1], helpers["observer"][0], "fixed_i64_shift_owner_observer")
    A.no_links(output.parent)
    A.need(not output.exists() and not output.is_symlink(), "fresh native output directory")
    for protected in (repository, binary, reference_path):
        A.need(output != protected and output not in protected.parents and protected not in output.parents,
               "native outputs separate from every input")
    custody.stable()
    output.mkdir(mode=0o700, parents=True)
    report = dict(schema="heptatorch.i64-shift.actual-native.v1", status="RUNNING",
        actual_HIA_application_executed=False, actual_Torch_executed_in_this_process=False,
        source_semantics_commit=UPSTREAM, actual_oracle_build_commit=OBSERVED_ORACLE_BUILD,
        executed_binary=dict(path=str(binary), **A.identity(image)),
        complete_actual_reference=dict(path=str(reference_path), **A.identity(raw)),
        cases_source=case_pin, native_helpers=I["native_helpers"],
        worker_source=dict(path=str(own_path), **A.identity(own_source)),
        source_only_results_not_transferred=True, full_pytorch_rewrite_complete=False)
    active, current, completed = None, "start", []
    try:
        active = Run(A, custody, wire, observe, cases, binary, output)
        report["native_pid"] = active.session.pid
        report["native_started"] = True
        A.put(output / "native-start.json", A.encode(dict(pid=active.session.pid,
            binary=report["executed_binary"], complete_reference=report["complete_actual_reference"])))
        with (output / "cases.jsonl").open("x", encoding="utf-8") as stream:
            for observation in reference["cases"]:
                current = observation["input"]["id"]
                result = execute_case(active, observation)
                stream.write(json.dumps(result, sort_keys=True, allow_nan=False) + "\n")
                stream.flush()
                completed.append(result)
                print(json.dumps(dict(stage="actual-native-i64-shift", case=current,
                                      completed=len(completed), total=27), sort_keys=True), flush=True)
        current = "protocol-refusals-and-recovery"
        protocol = protocol_controls(active, reference)
        current = "same-frame-local-references"
        same_frame = same_frame_controls(active, reference)
        current = "native-stopped-original-streams"
        close = active.close(True)
        transport = active.replay_transport()
        A.need(len(completed) == 27 and len(active.frames) == active.session.frames == 103,
               "complete fixed27 cases and103 native frames")
        A.need(sum(f["operation158_count"] for f in active.frames) == 151,
               "all151 primary, malformed, late-rollback and same-frame operation records")
        error_counts = {code: sum(f["observed_status"] == code for f in active.frames) for code in (1, 2, 7)}
        A.need(error_counts == {1: 3, 2: 5, 7: 9}, "exact native refusal counts")
        A.need(sum(len(row["results"]) for row in completed) == 135
               and sum(result["native_status"] == 0 for row in completed for result in row["results"]) == 130,
               "all135 actual Torch outcomes compared")
        A.need(all(row["pid"] == active.session.pid for row in completed)
               and protocol["recovery_pid"] == active.session.pid, "one original process and observed recovery")
        custody.read(binary, expected_binary_pin, 1 << 24)
        custody.read(reference_path, reference_pin, 32 << 20)
        custody.stable()
        report.update(status="PASS_CURRENT_I64_SHIFT_ACTUAL_NATIVE_TORCH_FINITE",
            actual_HIA_application_executed=True, native_processes=1, cases=27,
            reference_operation_attempts=135, reference_successes=130, reference_broadcast_refusals=5,
            native_operation_records=151, native_frames=103, refusal_counts=error_counts,
            protocol=protocol, same_frame=same_frame, native_close=close, complete_transport=transport,
            all_reference_shapes_strides_logical_and_physical_bytes_equal=True,
            all_complete_input_owned_regions_unchanged=True, all17_error_frames_whole_owner_rollback=True,
            rollback_bytes=active.rollback_bytes, all_owner_snapshots=active.snapshots,
            all_original_request_response_frames_replayed=True, source_target_matches_wheel_commit=False,
            finite_CPU_I64_tensor_tensor_no_gradient_only=True)
    except BaseException as exc:
        report.update(status="FAIL_CURRENT_I64_SHIFT_ACTUAL_NATIVE",
            failed_stage=current, completed_cases=len(completed),
            error=dict(type=type(exc).__name__, message=str(exc), traceback=traceback.format_exc()),
            actual_HIA_application_executed=bool(active is not None and active.frames),
            native_numeric_qualification=False)
        if active is not None:
            try:
                report["native_close"] = active.close(False)
            except BaseException as cleanup:
                report["native_close_error"] = dict(type=type(cleanup).__name__, message=str(cleanup),
                                                    traceback=traceback.format_exc())
            report["original_frame_observations"] = active.frames
            report["all_owner_snapshots"] = active.snapshots
        retained = {}
        for name in ("native.stdin.raw", "native.stdout.raw", "native.stderr", "native.stdout-tail",
                     "transport/requests.frames.bin", "transport/responses.frames.bin", "cases.jsonl"):
            path = output / name
            if path.exists():
                try:
                    data = custody.read(path, limit=32 << 20)
                    retained[name] = dict(path=str(path), **A.identity(data))
                except BaseException as retention:
                    retained[name] = dict(error_type=type(retention).__name__, error=str(retention))
        report["retained_failure_files"] = retained
        report["full_framed_stream_completeness_not_inferred_from_failure_prefixes"] = True
        A.put(output / "REPORT.json", A.encode(report))
        raise
    report["complete_input_custody"] = custody.files
    report["all_bound_input_bytes_unchanged"] = True
    A.put(output / "frame-observations.json", A.encode(active.frames))
    report_pin = A.put(output / "REPORT.json", A.encode(report))
    print(json.dumps(dict(status=report["status"], report=report_pin, native_processes=1,
                          native_frames=103, finite_reference_attempts=135,
                          full_pytorch_rewrite_complete=False), sort_keys=True), flush=True)
    return dict(report=report_pin, result=report)


if __name__ == "__main__":
    raise SystemExit("Import run_native from the fixed joint I64 native bridge after complete source and two-cold validation.")
