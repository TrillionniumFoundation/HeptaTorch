"""Independent identities for the unchanged cat4 and base270 packet launchers.

Only the selected transport module's subprocess global is temporarily proxied.
Its functions, class methods, arguments, pipes, Popen object, timeout, numerical
and Owner assertions remain original.  The proxy records the original live
child immediately after the real Popen returns.  It never derives an identity
from a hardware trace.  Original wire and transport records are read in full.
"""
import collections
import hashlib
import importlib.util
import json
import marshal
import math
import os
from pathlib import Path
import struct
import subprocess
import sys
import traceback
import types

SCHEMA = "heptatorch.original35.packet-process-identities.v1"
BASIS_SHA = "e7bcf597971aed6fb788a210c21acbc016ea07815ecd649a9fe0bb39a747a81b"
PINS = {
    "cat4": {
        "transport": (7023, "1619952a094057ebd4b837b03e65c287b90bd0283b44482d32585f2bdfbaed0f"),
        "wire": (11974, "874c40452fdfe9b1827ef3352b79b0d49f4842b7ee608aa2290582509e2a3e36"),
        "imports": ("MIB", "require", "response", "sha"),
        "wire_anchor": "response",
    },
    "base270": {
        "transport": (10153, "65d71b5f1382fbd3033df86e5d1c76d470a8c0ce321c6ab5afa72cc41ff1fe53"),
        "wire": (9514, "f5b7b0fd2445bffc13167e234a663ff22c4f4690bb4ed701cda6f5e3c61a7fa7"),
        "imports": ("MIB", "accept_bindings", "encode_frame", "parse_response", "require", "sha"),
        "wire_anchor": "parse_response",
    },
}
MIB = 1 << 20


def need(value, message):
    if not value:
        raise ValueError("full35 packet process identity: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def same(left, right):
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return left.keys() == right.keys() and all(same(left[k], right[k]) for k in left)
    if type(left) in (list, tuple):
        return len(left) == len(right) and all(same(a, b) for a, b in zip(left, right))
    if type(left) in (set, frozenset):
        return left == right
    if type(left) is float:
        return math.isfinite(left) and math.isfinite(right) and struct.pack(">d", left) == struct.pack(">d", right)
    return type(left) in (str, int, bool, type(None)) and left == right


def integer(value, minimum=0):
    return type(value) is int and value >= minimum


def canonical_path(path, *, directory=False):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and not path.is_symlink(),
         "canonical actual path without symlink: " + str(path))
    need(path.is_dir() if directory else path.is_file(), "actual path kind: " + str(path))
    return path


def load_basis():
    path = Path(__file__).absolute().with_name("resource_process_identity.py")
    raw = path.read_bytes()
    need(len(raw) == 20616 and sha(raw) == BASIS_SHA, "complete unchanged independent birth/frame reader")
    result = types.ModuleType("_full35_packet_original_identity_basis")
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    need(path.read_bytes() == raw, "original identity reader unchanged while loading")
    return result


BASIS = load_basis()


def source_paths():
    return [Path(__file__).absolute(), Path(BASIS.__file__).absolute()]


def whole(path, bind=None, pin=None):
    return BASIS.whole(canonical_path(path), bind, pin)


def dump(path, value):
    BASIS.dump(path, value)


def tagged(value):
    if type(value) is dict:
        return ["dict", [[tagged(k), tagged(v)] for k, v in value.items()]]
    if type(value) in (tuple, list):
        return [type(value).__name__, [tagged(v) for v in value]]
    if type(value) in (set, frozenset):
        parts = [tagged(v) for v in value]
        parts.sort(key=lambda v: json.dumps(v, sort_keys=True, allow_nan=False))
        return [type(value).__name__, parts]
    need(type(value) in (str, int, bool, type(None)), "known literal original source global")
    return [type(value).__name__, value]


def pure_namespace(raw, path):
    result = {"__name__": "_full35_packet_fixed_wire", "__file__": str(path)}
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result)
    return result


def codes(raw, path):
    declared = BASIS.declared_codes(raw, str(path))
    result = {}
    for name, code in declared.items():
        result[name] = sha(marshal.dumps(BASIS.code_identity(code)))
    return result


def pin_functions(namespace, raw, path):
    declared = BASIS.declared_codes(raw, str(path))
    result = {}
    for name, code in declared.items():
        value = namespace[name]
        if isinstance(value, types.FunctionType):
            need(value.__globals__ is namespace and
                 marshal.dumps(BASIS.code_identity(value.__code__)) == marshal.dumps(BASIS.code_identity(code)),
                 "complete original loaded function: " + name)
            result[name] = sha(marshal.dumps(BASIS.code_identity(value.__code__)))
        else:
            need(isinstance(value, type), "original top-level function/class population")
            result[name] = BASIS.pin_loaded_class(value, code, namespace)
    return result


def source_manifest(transport_raw, wire_raw, transport_path, wire_path, kind):
    tcode = BASIS.declared_codes(transport_raw, str(transport_path))
    wcode = BASIS.declared_codes(wire_raw, str(wire_path))
    transport_codes = {}
    for name, code in tcode.items():
        if name == "NativeTransport":
            transport_codes[name] = {
                c.co_name: sha(marshal.dumps(BASIS.code_identity(c)))
                for c in code.co_consts if isinstance(c, types.CodeType)}
        else:
            transport_codes[name] = sha(marshal.dumps(BASIS.code_identity(code)))
    expected_wire = pure_namespace(wire_raw, wire_path)
    constants = {name: tagged(value) for name, value in expected_wire.items() if name.isupper()}
    return dict(transport_codes=transport_codes,
                wire_codes={name: sha(marshal.dumps(BASIS.code_identity(code))) for name, code in wcode.items()},
                wire_constants=constants, kind=kind)


def pin_transport(module, kind, bind, expected_subprocess):
    need(not sys.flags.optimize and kind in PINS, "fixed packet kind with original assertions enabled")
    need(module.subprocess is expected_subprocess, "only the selected subprocess binding is installed")
    tpin = PINS[kind]["transport"]
    traw, tfile = whole(module.__file__, bind, tpin[1])
    need(len(traw) == tpin[0], "entire fixed original transport extent")
    anchor = getattr(module, PINS[kind]["wire_anchor"])
    need(isinstance(anchor, types.FunctionType), "original imported wire function")
    wire = anchor.__globals__
    wpin = PINS[kind]["wire"]
    wraw, wfile = whole(wire["__file__"], bind, wpin[1])
    need(len(wraw) == wpin[0], "entire fixed original wire extent")
    for name in PINS[kind]["imports"]:
        need(getattr(module, name) is wire[name], "same complete imported original wire helper: " + name)
    need(module.MIB == wire["MIB"] == MIB, "original complete frame ceiling")
    tmethods = pin_functions(module.__dict__, traw, tfile["path"])
    wmethods = pin_functions(wire, wraw, wfile["path"])
    manifest = source_manifest(traw, wraw, tfile["path"], wfile["path"], kind)
    need(same(tmethods, manifest["transport_codes"]) and same(wmethods, manifest["wire_codes"]),
         "every original loaded transport and wire body")
    actual_constants = {name: tagged(value) for name, value in wire.items() if name.isupper()}
    need(same(actual_constants, manifest["wire_constants"]), "all original mutable wire constants remain exact")
    if kind == "cat4":
        need(module.execute.__defaults__ is None and module.execute.__kwdefaults__ is None,
             "original cat4 execute argument defaults")
        execute = module.execute
    else:
        need(module.NativeTransport.__init__.__defaults__ is None and
             module.NativeTransport.execute.__defaults__ == (0,) and
             type(module.NativeTransport.execute.__defaults__[0]) is int and
             module.NativeTransport.execute.__kwdefaults__ is None, "original base270 complete method defaults")
        execute = module.NativeTransport.execute
    return dict(transport=tfile, wire=wfile, **manifest), execute


def request_body(raw):
    need(32 <= len(raw) <= MIB, "whole original actual request body")
    magic, count, extent, reserved = struct.unpack_from("<8sQQQ", raw)
    need(magic == b"HTORCH03" and extent == len(raw) and reserved == 0 and
         count <= (len(raw) - 32) // 64, "complete original actual request envelope")
    commands = [list(struct.unpack_from("<8Q", raw, 32 + 64*i)) for i in range(count)]
    return commands


def frame_bytes(raw, row):
    start = row["stream_offset"]
    return raw[start:start + row["framed_bytes"]], raw[start + 16:start + row["framed_bytes"]]


def inverse_range(body, row):
    need(type(row["identity_patches"]) is list, "complete original identity patch population")
    inverse = bytearray(body)
    inverse[:8] = b"HTORCH01"
    for patch in reversed(row["identity_patches"]):
        need(type(patch) is list and len(patch) == 3 and
             all(integer(value) and value < 1 << 64 for value in patch), "strict original inverse patch words")
        address, old, new = patch
        need(address % 8 == 0 and 32 <= address <= len(inverse) - 8 and
             struct.unpack_from("<Q", inverse, address)[0] == new, "original whole identity-patch bounds and value")
        struct.pack_into("<Q", inverse, address, old)
    need(sha(inverse) == row["legacy_range_sha256"], "complete original legacy-range inverse")
    return bytes(inverse)


def read_process(directory, installation, *, bind=None):
    directory = canonical_path(directory, directory=True)
    need({p.name for p in directory.iterdir()} ==
         {"context.json", "birth.proc-stat.bin", "launch.json", "terminal.json", "proof.json"}
         or {p.name for p in directory.iterdir()} ==
         {"context.json", "birth.proc-stat.bin", "launch.json", "terminal.json"},
         "complete successful actual Popen attempt; no failure marker omitted")
    context = BASIS.strict_json(whole(directory / "context.json", bind)[0])
    launch = BASIS.strict_json(whole(directory / "launch.json", bind)[0])
    terminal = BASIS.strict_json(whole(directory / "terminal.json", bind)[0])
    need(set(context) == {"schema", "kind", "index", "transport_directory", "binary", "expected_image_sha256",
                          "case", "original_commands", "original_opcodes", "expected_status",
                          "whole_original_request_sha256", "actual_body_sha256", "actual_body_bytes"},
         "whole original call-context schema")
    need(set(launch) == {"schema", "index", "pid", "parent_pid", "birth", "birth_file", "popen_argv",
                         "caller_code_sha256", "real_popen_calls", "original_object_returned"},
         "whole independently captured launch schema")
    need(set(terminal) == {"schema", "status", "index", "returncode", "original_streams_closed"},
         "whole independent terminal schema")
    need(context["schema"] == launch["schema"] == terminal["schema"] == SCHEMA and
         context["kind"] == installation["kind"] and
         all(integer(row["index"]) for row in (context, launch, terminal)) and
         context["index"] == launch["index"] == terminal["index"] and
         launch["original_object_returned"] is True and type(launch["real_popen_calls"]) is int and
         launch["real_popen_calls"] == 1 and terminal["status"] == "ORIGINAL_CHILD_EXITED_AND_PIPES_CLOSED" and
         type(terminal["returncode"]) is int and terminal["returncode"] == 0 and
         terminal["original_streams_closed"] == [True, True, True] and
         all(type(v) is bool for v in terminal["original_streams_closed"]), "one actual original successful child")
    raw_birth, birth_file = whole(directory / "birth.proc-stat.bin", bind)
    identity = BASIS.birth(raw_birth, launch["pid"], launch["parent_pid"])
    need(same(identity, launch["birth"]) and same(birth_file, launch["birth_file"]),
         "whole independent live proc-stat and exact identity")
    need(context["binary"] == installation["image"]["path"] and
         context["expected_image_sha256"] == installation["expected_image_sha256"] and
         launch["popen_argv"] == [context["binary"]] and
         launch["caller_code_sha256"] == installation["caller_code_sha256"],
         "same selected original image and original actual callsite")
    transport_root = canonical_path(context["transport_directory"], directory=True)
    raw, transport_file = whole(transport_root / "transport.json", bind)
    record = BASIS.strict_json(raw)
    need(record["status"] == "PASS_ACTUAL_TRANSPORT" and record["native_started"] is True and
         record["error"] is None and record["stdout_EOF"] is True and record["stderr_EOF"] is True and
         type(record["unexpected_stdout_bytes"]) is int and record["unexpected_stdout_bytes"] == 0 and
         type(record["stderr_bytes"]) is int and record["stderr_bytes"] == 0 and
         record["executed_image_sha256"] == installation["expected_image_sha256"],
         "complete unchanged original successful transport and EOF ledger")
    request_raw, request_file = whole(transport_root / "actual.stdin", bind)
    response_raw, response_file = whole(transport_root / "actual.stdout", bind)
    requests = BASIS.frames(request_raw, b"HTOWNR01")
    responses = BASIS.frames(response_raw, b"HTOWNS01", response=True)
    need(requests and len(requests) == len(responses), "all actual request/response bytes through EOF")
    tail, tail_file = whole(transport_root / "unexpected.stdout", bind)
    stderr, stderr_file = whole(transport_root / "native.stderr", bind)
    need(tail == stderr == b"", "complete original empty final streams")
    wire_row = installation["sources"]["wire"]
    wire_raw, actual_wire_file = whole(wire_row["path"], bind, PINS[context["kind"]]["wire"][1])
    need(same(actual_wire_file, wire_row), "same entire original pure wire reader")
    wire = pure_namespace(wire_raw, actual_wire_file["path"])
    checks = []
    if context["kind"] == "cat4":
        base_keys = {"status", "native_started", "native_executed", "process_id", "exit_code",
                     "stdout_EOF", "stderr_EOF", "unexpected_stdout_bytes", "stderr_bytes", "forced_cleanup",
                     "request_sha256", "frames", "owner_observations", "error", "executed_image_sha256",
                     "actual_status", "actual_records", "response_sha256", "response_before_stdin_EOF",
                     "wall_seconds", "stdin_file", "stdout_file"}
        need(set(record) == base_keys | ({"complete_owner_rollback"} if record["actual_status"] else set()),
             "entire unchanged cat4 transport schema")
        need(all(type(record[k]) is int for k in ("process_id", "exit_code", "frames", "actual_status", "actual_records")) and
             record["process_id"] == identity["pid"] and record["exit_code"] == terminal["returncode"] and
             record["native_executed"] is True and record["forced_cleanup"] is False and
             record["frames"] == len(requests) == 1 and record["response_before_stdin_EOF"] is True,
             "complete original cat4 child and single actual packet")
        framed, body = frame_bytes(request_raw, requests[0])
        commands = request_body(body)
        need(len(body) == context["actual_body_bytes"] and sha(body) ==
             context["actual_body_sha256"] == record["request_sha256"] and
             len(commands) == context["original_commands"] and
             [r[0] for r in commands] == context["original_opcodes"], "actual cat4 argument and whole sent body")
        _, body_response = frame_bytes(response_raw, responses[0])
        status, rows = wire["response"](body_response, 3)
        need(status == record["actual_status"] and len(rows) == record["actual_records"] and
             sha(body_response) == record["response_sha256"], "complete original cat4 response parser")
        original_body, original_body_file = whole(transport_root / "actual-response-body.bin", bind)
        need(original_body == body_response, "whole saved cat4 response body")
        need(same(record["stdin_file"], dict(bytes=len(request_raw), sha256=sha(request_raw))) and
             same(record["stdout_file"], dict(bytes=len(response_raw), sha256=sha(response_raw))),
             "original whole actual stream size and digest")
        if status:
            need(record["complete_owner_rollback"] is True, "original cat4 rollback assertion retained")
        checks.append(dict(frame=0, request_body_sha256=sha(body), response_body_sha256=sha(body_response),
                           actual_status=status, actual_records=len(rows), response_body_file=original_body_file))
    else:
        required = {"case", "status", "native_started", "whole_original_request_sha256", "original_commands",
                    "expected_status", "requests", "native_exit", "stdout_EOF", "stderr_EOF",
                    "unexpected_stdout_bytes", "stderr_bytes", "owner_snapshots", "error",
                    "same_process_success_prefix_and_refusal", "synthetic_native_response_records",
                    "full_private_allocation_transition_ledger_claimed", "executed_image_sha256", "wall_seconds"}
        need(set(record) == required and
             all(type(record[k]) is int for k in ("original_commands", "expected_status", "native_exit")) and
             record["native_exit"] == terminal["returncode"] and record["case"] == context["case"] and
             record["expected_status"] == context["expected_status"] and
             record["original_commands"] == context["original_commands"] and
             record["whole_original_request_sha256"] == context["whole_original_request_sha256"] and
             record["synthetic_native_response_records"] is False and
             record["full_private_allocation_transition_ledger_claimed"] is False and
             record["same_process_success_prefix_and_refusal"] is bool(context["expected_status"]),
             "entire unchanged base270 transport and original case context")
        status = context["expected_status"]
        count = context["original_commands"]
        need(integer(count, 1) and type(status) is int and status in (0, 2, 5, 7), "original base270 declared domain")
        ranges = [(0, count, 0)] if status == 0 else [(0, count - 1, 0), (count - 1, count, status)]
        need(len(requests) == len(record["requests"]) == len(ranges), "all success-prefix and refusal packets")
        request_names = {"%02d-request.bin" % n for n in range(len(ranges))}
        response_names = {"%02d-response.bin" % n for n in range(len(ranges))}
        need({p.name for p in transport_root.glob("*-request.bin")} == request_names and
             {p.name for p in transport_root.glob("*-response.bin")} == response_names,
             "exact original per-frame file population")
        row_keys = {"frame", "start", "stop", "command_count", "legacy_range_sha256", "native_frame_sha256",
                    "bytes", "identity_patches", "complete_inverse_to_legacy_range", "whole_original_request",
                    "numeric_or_index_payload_bytes_changed", "request_sha256", "response_sha256",
                    "response_body_bytes", "actual_status", "actual_records", "response_before_stdin_EOF",
                    "complete_owner_rollback"}
        for number, (start, stop, expected_status) in enumerate(ranges):
            row = record["requests"][number]
            need(type(row) is dict and set(row) == row_keys and
                 all(type(row[k]) is int for k in ("frame", "start", "stop", "command_count", "bytes",
                                                  "response_body_bytes", "actual_status", "actual_records")) and
                 (row["frame"], row["start"], row["stop"], row["command_count"]) ==
                 (number, start, stop, stop - start) and row["complete_inverse_to_legacy_range"] is True and
                 row["whole_original_request"] is (start == 0 and stop == count) and
                 row["numeric_or_index_payload_bytes_changed"] is False and
                 row["response_before_stdin_EOF"] is True, "entire original range and inverse proof")
            framed, body = frame_bytes(request_raw, requests[number])
            response_frame, body_response = frame_bytes(response_raw, responses[number])
            commands = request_body(body)
            need(len(commands) == stop - start and [r[0] for r in commands] ==
                 context["original_opcodes"][start:stop], "actual original opcode range and order")
            records = wire["parse_response"](body_response, commands, expected_status)
            need(row["request_sha256"] == sha(framed) and row["response_sha256"] == sha(response_frame) and
                 row["native_frame_sha256"] == sha(body) and row["bytes"] == len(body) and
                 row["response_body_bytes"] == len(body_response) and row["actual_status"] == expected_status and
                 row["actual_records"] == len(records) and
                 same(row["complete_owner_rollback"], True if expected_status else None),
                 "complete original per-frame transport record")
            saved_request, request_saved = whole(transport_root / ("%02d-request.bin" % number), bind)
            saved_response, response_saved = whole(transport_root / ("%02d-response.bin" % number), bind)
            need(saved_request == framed and saved_response == response_frame, "every original saved packet equals complete stream")
            legacy = inverse_range(body, row)
            if start == 0 and stop == count:
                need(sha(legacy) == context["whole_original_request_sha256"], "whole original single-frame request inverse")
            checks.append(dict(frame=number, request=request_saved, response=response_saved,
                               actual_status=expected_status, actual_records=len(records),
                               complete_legacy_range_sha256=sha(legacy)))
    need(type(record["wall_seconds"]) in (int, float) and not isinstance(record["wall_seconds"], bool) and
         math.isfinite(record["wall_seconds"]) and record["wall_seconds"] >= 0, "actual original finite wall time")
    counts = dict(sorted(collections.Counter(row["body_sha256"] for row in requests).items()))
    expected = dict(pid=identity["pid"], start_ticks=identity["start_ticks"],
                    image_sha256=installation["expected_image_sha256"], exit_code=0,
                    minimum_entry_calls=len(requests), wire_sha256_counts=counts)
    return dict(context=context, launch=launch, terminal=terminal, identity=identity,
                original_transport=record, expected_native_process=expected,
                files=dict(birth=birth_file, transport=transport_file, requests=request_file,
                           responses=response_file, unexpected_stdout=tail_file, stderr=stderr_file),
                complete_request_frames=requests, complete_response_frames=responses,
                complete_packet_checks=checks, original_execute_and_numeric_owner_assertions_unchanged=True,
                numerical_or_owner_qualification_replayed_here=False,
                expected_identity_obtained_from_hardware_trace=False)


class Binding:
    def __init__(self, module, *, kind, capture_directory, binary, expected_image_sha256, bind):
        need(kind in PINS and type(expected_image_sha256) is str and len(expected_image_sha256) == 64 and
             all(c in "0123456789abcdef" for c in expected_image_sha256), "explicit packet kind and complete image SHA")
        self.module, self.kind, self.bind = module, kind, bind
        self.real_subprocess = module.subprocess
        need(self.real_subprocess is subprocess, "original standard subprocess module")
        self.sources, self.execute = pin_transport(module, kind, bind, self.real_subprocess)
        self.real_popen = self.real_subprocess.Popen
        _, self.image = whole(binary, bind, expected_image_sha256)
        self.target = Path(capture_directory).absolute()
        need(not self.target.exists() and not self.target.is_symlink(), "fresh independent capture")
        self.target.mkdir(parents=True, exist_ok=False)
        canonical_path(self.target, directory=True)
        (self.target / "processes").mkdir()
        self.children = []
        self.closed = False
        self.call_code_sha = sha(marshal.dumps(BASIS.code_identity(self.execute.__code__)))
        _, producer = whole(__file__, bind)
        _, basis = whole(BASIS.__file__, bind, BASIS_SHA)
        self.installation = dict(schema=SCHEMA, kind=kind, producer=producer, basis=basis,
                                 sources=self.sources, image=self.image, expected_image_sha256=expected_image_sha256,
                                 caller_code_sha256=self.call_code_sha, original_execute_body_replaced=False,
                                 original_class_methods_replaced=False, original_Popen_object_replaced=False,
                                 only_selected_module_subprocess_global_proxied=True,
                                 identity_from_hardware_trace=False)
        dump(self.target / "installation.json", self.installation)
        self.proxy = types.SimpleNamespace(**vars(self.real_subprocess))

        def observed_popen(*args, **kwargs):
            caller = sys._getframe(1)
            try:
                return self.spawn(caller, args, kwargs)
            finally:
                del caller

        self.proxy.Popen = observed_popen
        self.module.subprocess = self.proxy

    def context(self, caller, args, kwargs, index):
        need(caller.f_code is self.execute.__code__ and caller.f_globals is self.module.__dict__,
             "only the whole pinned original execute invokes this Popen")
        expected_kwargs = dict(stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               bufsize=0, env={"PATH": ""})
        need(type(args) is tuple and len(args) == 1 and type(args[0]) is list and len(args[0]) == 1 and
             type(args[0][0]) is str and same(kwargs, expected_kwargs), "original exact Popen arguments and pipes")
        binary = canonical_path(args[0][0])
        need(str(binary) == self.image["path"], "original Popen selects the admitted actual image")
        local = caller.f_locals
        directory = canonical_path(local["directory"], directory=True)
        if self.kind == "cat4":
            body = local["body"]
            need(type(body) is bytes and local["image_sha"] == self.installation["expected_image_sha256"],
                 "original complete cat4 body and expected image")
            commands = request_body(body)
            case, status, old_sha = None, None, None
            body_sha, body_bytes = sha(body), len(body)
        else:
            owner = local["self"]
            need(str(owner.executable) == self.image["path"] and
                 owner.expected_image_sha256 == self.installation["expected_image_sha256"],
                 "original NativeTransport selected image")
            commands = local["program"].commands
            need(type(commands) is list and all(type(c) in (list, tuple) and len(c) == 8 and
                 all(integer(v) and v < 1 << 64 for v in c) for c in commands),
                 "complete original base270 command words at actual launch")
            case, status = local["name"], local["expected_status"]
            need(type(case) is str and type(status) is int, "original base270 case and status types")
            old_sha = local["record"]["whole_original_request_sha256"]
            body_sha, body_bytes = None, None
        return dict(schema=SCHEMA, kind=self.kind, index=index, transport_directory=str(directory),
                    binary=str(binary), expected_image_sha256=self.installation["expected_image_sha256"],
                    case=case, original_commands=len(commands), original_opcodes=[c[0] for c in commands],
                    expected_status=status, whole_original_request_sha256=old_sha,
                    actual_body_sha256=body_sha, actual_body_bytes=body_bytes)

    def spawn(self, caller, args, kwargs):
        need(not self.closed and self.module.subprocess is self.proxy, "active single-module capture")
        index = len(self.children)
        directory = self.target / "processes" / ("%06d" % index)
        directory.mkdir(exist_ok=False)
        self.children.append(dict(directory=directory, child=None))
        try:
            context = self.context(caller, args, kwargs, index)
            dump(directory / "context.json", context)
            child = self.real_popen(*args, **kwargs)
            self.children[index]["child"] = child
        except BaseException as error:
            dump(directory / "spawn-failure.json", dict(schema=SCHEMA, status="FAIL", index=index,
                 error=repr(error), traceback=traceback.format_exc()))
            raise
        # Never raise after Popen has returned and before the original execute
        # receives its child: its original finally must retain cleanup ownership.
        try:
            pid, parent = child.pid, os.getpid()
            raw = Path("/proc/%d/stat" % pid).read_bytes()
            identity = BASIS.birth(raw, pid, parent)
            BASIS.write(directory / "birth.proc-stat.bin", raw)
            _, birth_file = whole(directory / "birth.proc-stat.bin")
            launch = dict(schema=SCHEMA, index=index, pid=pid, parent_pid=parent, birth=identity,
                          birth_file=birth_file, popen_argv=[self.image["path"]],
                          caller_code_sha256=self.call_code_sha, real_popen_calls=1,
                          original_object_returned=True)
            dump(directory / "launch.json", launch)
        except BaseException as error:
            # The in-memory failure also prevents qualification if writing the
            # failure record itself fails.  Cleanup ownership stays original.
            self.children[index]["identity_error"] = repr(error)
            try:
                dump(directory / "identity-failure.json", dict(schema=SCHEMA, status="FAIL", index=index,
                     pid=child.pid, original_child_returned_for_original_cleanup=True,
                     error=repr(error), traceback=traceback.format_exc()))
            except BaseException as recording_error:
                self.children[index]["identity_recording_error"] = repr(recording_error)
        return child

    def restore(self):
        need(not self.closed and self.module.subprocess is self.proxy, "one exact proxy restoration")
        self.module.subprocess = self.real_subprocess
        self.closed = True

    def abort(self, error):
        if not self.closed:
            self.restore()
        dump(self.target / "aborted.json", dict(schema=SCHEMA, status="FAIL",
             error=repr(error), all_actual_attempts_retained=True,
             no_new_child_cleanup_or_numeric_qualification_performed=True))

    def finish(self, transport_paths):
        try:
            self.restore()
            after, execute = pin_transport(self.module, self.kind, self.bind, self.real_subprocess)
            need(execute is self.execute and same(after, self.sources), "all original loaded source bodies and wire globals unchanged")
            _, image = whole(self.image["path"], self.bind, self.installation["expected_image_sha256"])
            need(same(image, self.image), "whole actual image unchanged after original execution")
            need(self.children, "nonempty actual original Popen population")
            for index, entry in enumerate(self.children):
                child, directory = entry["child"], entry["directory"]
                need("identity_error" not in entry and "identity_recording_error" not in entry,
                     "independent birth capture must have completed without observation or recording failure")
                need(child is not None and child.poll() == 0 and child.returncode == 0,
                     "original own child has completed its original successful exit")
                closed = [stream.closed for stream in (child.stdin, child.stdout, child.stderr)]
                need(closed == [True, True, True], "all original pipes closed by the unchanged original finally")
                terminal = dict(schema=SCHEMA, status="ORIGINAL_CHILD_EXITED_AND_PIPES_CLOSED",
                                index=index, returncode=child.returncode, original_streams_closed=closed)
                dump(directory / "terminal.json", terminal)
                proof = read_process(directory, self.installation, bind=self.bind)
                dump(directory / "proof.json", proof)
            dump(self.target / "completion.json", dict(schema=SCHEMA,
                 status="PASS_ALL_ORIGINAL_POPEN_IDENTITIES_AND_COMPLETE_WIRES",
                 actual_Popen_calls=len(self.children), original_module_binding_restored=True,
                 all_original_source_bodies_unchanged=True, all_original_image_bytes_unchanged=True))
            return readback_population(self.target, transport_paths, bind=self.bind)
        except BaseException as error:
            if not self.closed and self.module.subprocess is self.proxy:
                self.restore()
            dump(self.target / "finish-failure.json", dict(schema=SCHEMA, status="FAIL",
                 error=repr(error), traceback=traceback.format_exc()))
            raise


def bind_transport(module, *, kind, capture_directory, binary, expected_image_sha256, bind):
    """Install once on the actual loaded original transport, before any launch."""
    return Binding(module, kind=kind, capture_directory=capture_directory, binary=binary,
                   expected_image_sha256=expected_image_sha256, bind=bind)


def readback_population(capture_directory, transport_paths, bind=None):
    """Join with the caller's complete independent original transport-file list."""
    target = canonical_path(capture_directory, directory=True)
    need({p.name for p in target.iterdir()} == {"installation.json", "processes", "completion.json"},
         "complete finished capture; every failure remains a refusal")
    installation = BASIS.strict_json(whole(target / "installation.json", bind)[0])
    completion = BASIS.strict_json(whole(target / "completion.json", bind)[0])
    expected_keys = {"schema", "kind", "producer", "basis", "sources", "image", "expected_image_sha256",
                     "caller_code_sha256", "original_execute_body_replaced", "original_class_methods_replaced",
                     "original_Popen_object_replaced", "only_selected_module_subprocess_global_proxied",
                     "identity_from_hardware_trace"}
    need(set(installation) == expected_keys and installation["schema"] == SCHEMA and installation["kind"] in PINS and
         installation["original_execute_body_replaced"] is False and
         installation["original_class_methods_replaced"] is False and
         installation["original_Popen_object_replaced"] is False and
         installation["only_selected_module_subprocess_global_proxied"] is True and
         installation["identity_from_hardware_trace"] is False, "exact independent observation scope")
    for name, path, pin in (("producer", __file__, None), ("basis", BASIS.__file__, BASIS_SHA)):
        _, observed = whole(path, bind, pin)
        need(same(observed, installation[name]), "entire actual identity producer unchanged")
    _, image = whole(installation["image"]["path"], bind, installation["expected_image_sha256"])
    need(same(image, installation["image"]), "complete actual image readback")
    kind = installation["kind"]
    source_raw = {}
    for name in ("transport", "wire"):
        row = installation["sources"][name]
        source_raw[name], observed = whole(row["path"], bind, PINS[kind][name][1])
        need(len(source_raw[name]) == PINS[kind][name][0] and same(observed, row), "entire original packet source readback")
    manifest = source_manifest(source_raw["transport"], source_raw["wire"],
        installation["sources"]["transport"]["path"], installation["sources"]["wire"]["path"], kind)
    need(same({k:installation["sources"][k] for k in manifest}, manifest) and
         set(installation["sources"]) == {"transport", "wire", *manifest},
         "every original complete method and literal source-global fingerprint")
    declared = BASIS.declared_codes(source_raw["transport"], installation["sources"]["transport"]["path"])
    caller = declared["execute"] if kind == "cat4" else next(
        c for c in declared["NativeTransport"].co_consts if isinstance(c, types.CodeType) and c.co_name == "execute")
    need(sha(marshal.dumps(BASIS.code_identity(caller))) == installation["caller_code_sha256"],
         "independent original exact Popen callsite code")
    need(set(completion) == {"schema", "status", "actual_Popen_calls", "original_module_binding_restored",
                             "all_original_source_bodies_unchanged", "all_original_image_bytes_unchanged"} and
         completion["schema"] == SCHEMA and completion["status"] == "PASS_ALL_ORIGINAL_POPEN_IDENTITIES_AND_COMPLETE_WIRES" and
         integer(completion["actual_Popen_calls"], 1) and
         all(completion[k] is True for k in ("original_module_binding_restored",
                                           "all_original_source_bodies_unchanged", "all_original_image_bytes_unchanged")),
         "complete original finish population and source reread")
    roots = sorted((target / "processes").iterdir())
    need([p.name for p in roots] == ["%06d" % i for i in range(completion["actual_Popen_calls"])],
         "all actual launch attempts, with no missing or additional process")
    need(type(transport_paths) in (list, tuple) and transport_paths, "caller supplies the full original transport population")
    external = [str(canonical_path(p)) for p in transport_paths]
    need(len(external) == len(set(external)) and all(Path(p).name == "transport.json" for p in external),
         "independent original transport paths are unique complete files")
    proofs, expected, seen, used = [], [], set(), []
    for index, directory in enumerate(roots):
        need(directory.is_dir() and not directory.is_symlink(), "ordinary actual process capture")
        need({p.name for p in directory.iterdir()} ==
             {"context.json", "birth.proc-stat.bin", "launch.json", "terminal.json", "proof.json"},
             "exact complete successful capture files")
        proof = read_process(directory, installation, bind=bind)
        need(proof["context"]["index"] == index and type(proof["context"]["index"]) is int and
             same(proof, BASIS.strict_json(whole(directory / "proof.json", bind)[0])),
             "every original full process proof independently recomputed with strict JSON types")
        row = proof["expected_native_process"]
        pair = (row["pid"], row["start_ticks"])
        need(pair not in seen, "no duplicated actual live-child identity")
        seen.add(pair)
        path = proof["files"]["transport"]["path"]
        need(path not in used, "no duplicated original transport case")
        used.append(path)
        expected.append(row)
        proofs.append(proof)
    need(set(used) == set(external) and len(used) == len(external), "bidirectional complete original transport population")
    totals = dict(sorted(collections.Counter(
        body for row in expected for body, count in row["wire_sha256_counts"].items() for _ in range(count)).items()))
    return dict(schema=SCHEMA, status="PASS_COMPLETE_INDEPENDENT_ORIGINAL_PACKET_PROCESS_IDENTITIES",
                installation=installation, completion=completion, processes=proofs,
                expected_native_processes=expected, complete_native_processes=len(expected),
                complete_original_wire_occurrences=sum(r["minimum_entry_calls"] for r in expected),
                complete_wire_sha256_counts=totals, original_transport_paths=sorted(used),
                wire_multiplicity_preserved=True, request_and_response_bytes_complete=True,
                identity_from_original_live_Popen=True, identity_from_hardware_trace=False,
                numerical_or_owner_qualification_transferred=False, original35_qualified=False,
                full_pytorch_rewrite_complete=False)
