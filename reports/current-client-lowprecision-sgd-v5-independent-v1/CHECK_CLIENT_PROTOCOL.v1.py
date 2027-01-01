#!/usr/bin/env python3
"""Independent Python protocol-substitute review; never runs HIA or Torch."""
import ast
import gzip
import hashlib
import importlib
import itertools
import json
import math
import os
from pathlib import Path
import resource
import signal
import stat
import struct
import sys
import threading
import time
import traceback

BASE = Path("/workspace/library-files/heptatorch-execution-cp175")
ROOT = Path(__file__).resolve().parent
TARGET = BASE / "frontend-lowprecision-sgd-v5"
CLIENT = TARGET / "client/heptatorch"
PARENT = BASE / "frontend-rankn-sgd-v1/overlap-order-repair-v1/client/heptatorch"
OUT = ROOT / "actual-v1"
EXPECTED_OPTIM = (42118, "e46ee37ce07643ee25c7b2663d4a16a3a84821780847bd957407aa8b0418bd43")
CHECKS = 0
INPUTS = {}
ROWS = []
CPU0 = time.process_time()
WALL0 = time.monotonic()
DENIED = []

def need(value, message):
    global CHECKS
    CHECKS += 1
    if not value:
        raise AssertionError(message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            "git_blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()}

def encode(x):
    return (json.dumps(x, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def physical(p):
    s = p.lstat()
    need(stat.S_ISREG(s.st_mode) and not p.is_symlink(), "ordinary input file")
    return [s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns]

def read(p):
    before = physical(p)
    raw = p.read_bytes()
    need(before == physical(p) and len(raw) == before[3], "complete stable read")
    INPUTS[str(p)] = (before, raw)
    return raw

def write(p, raw):
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("xb") as stream:
        need(stream.write(raw) == len(raw), "whole output write")
    need(p.read_bytes() == raw, "whole output reread")

def forbid(event, args):
    denied = (event == "subprocess.Popen" or event.startswith("os.exec") or
              event.startswith("os.spawn") or event in ("os.fork", "os.forkpty") or
              event.startswith("socket.") or
              (event == "import" and args and (args[0] == "torch" or args[0].startswith("torch."))))
    if denied:
        DENIED.append(event)
        raise RuntimeError("forbidden model/native/network action: " + event)

def timeout(_sig, _frame):
    raise TimeoutError("independent Python protocol review 30-second wall bound")

def initialize():
    resource.setrlimit(resource.RLIMIT_CPU, (20, 20))
    resource.setrlimit(resource.RLIMIT_AS, (512 << 20, 512 << 20))
    signal.signal(signal.SIGALRM, timeout)
    signal.alarm(30)
    sys.dont_write_bytecode = True
    sys.addaudithook(forbid)
    need(not OUT.exists(), "new review output identity")
    OUT.mkdir()
    refs = json.loads(read(ROOT / "COMPLETE_GIT_REFERENCE_BODIES.json"))
    relation_raw = read(TARGET / "CLIENT_SOURCE_RELATION.json")
    relation = json.loads(relation_raw)
    read(TARGET / "BUILD_CLIENT.py")
    need(len(refs["candidate"]) == len(relation["client_files"]) == 14, "full client14 inventory")
    by_name = {r["name"]: r for r in relation["client_files"]}
    need(sorted(p.name for p in CLIENT.glob("*.py")) == sorted(by_name), "exact candidate files")
    need(sorted(p.name for p in PARENT.glob("*.py")) == sorted(by_name), "exact parent files")
    for r in refs["candidate"]:
        raw = read(CLIENT / r["name"])
        old = read(PARENT / r["name"])
        expected = {k: r[k] for k in ("bytes", "sha256", "git_blob_sha")}
        need(raw == r["utf8"].encode() and pin(raw) == expected, "independent Git/candidate complete body")
        need(pin(raw) == by_name[r["name"]]["candidate"], "candidate relation body")
        need(pin(old) == by_name[r["name"]]["parent"], "parent relation body")
        ast.parse(raw)
        ast.parse(old)
        if r["name"] != "optim.py":
            need(raw == old and by_name[r["name"]]["whole_body_unchanged"] is True,
                 "all thirteen support sources unchanged")
    before = read(PARENT / "optim.py")
    after = read(CLIENT / "optim.py")
    need((len(after), pin(after)["sha256"]) == EXPECTED_OPTIM, "fixed reviewed optimizer")
    need(before == refs["parent_optim"]["utf8"].encode(), "independent whole parent Git body")
    need(before == relation["before_utf8"].encode() and after == relation["after_utf8"].encode(),
         "full relation source bodies")
    need(len(relation["edits"]) == 9, "exact nine edits")
    forward = before.decode()
    for edit in relation["edits"]:
        need(edit["count"] == 1 and forward.count(edit["before"]) == 1, "one exact forward edit")
        forward = forward.replace(edit["before"], edit["after"])
    need(forward.encode() == after, "complete nine-edit forward relation")
    inverse = after.decode()
    for edit in reversed(relation["edits"]):
        need(inverse.count(edit["after"]) == 1, "one exact inverse edit")
        inverse = inverse.replace(edit["after"], edit["before"])
    need(inverse.encode() == before, "complete nine-edit reverse relation")
    old_ast, new_ast = ast.parse(before), ast.parse(after)
    old_classes = {n.name: n for n in old_ast.body if isinstance(n, ast.ClassDef)}
    new_classes = {n.name: n for n in new_ast.body if isinstance(n, ast.ClassDef)}
    need(set(old_classes) == set(new_classes), "all existing optimizer classes retained")
    for name in ("Adam", "AdamW"):
        need(ast.get_source_segment(before.decode(), old_classes[name]) ==
             ast.get_source_segment(after.decode(), new_classes[name]), "complete unchanged " + name)
    old_methods = {n.name: n for n in old_classes["SGD"].body if isinstance(n, ast.FunctionDef)}
    new_methods = {n.name: n for n in new_classes["SGD"].body if isinstance(n, ast.FunctionDef)}
    need(set(old_methods) == set(new_methods), "all SGD method names preserved")
    changed_methods = []
    for name, node in old_methods.items():
        if ast.get_source_segment(before.decode(), node) != ast.get_source_segment(after.decode(), new_methods[name]):
            changed_methods.append(name)
    need(set(changed_methods) == {"_validate_parameters", "_stateful_step", "step"}, "exact three modified SGD methods")
    need(not any(isinstance(n, ast.ExceptHandler) for n in ast.walk(new_methods["_stateful_step"])),
         "no atomic status reclassification handler in optimizer")
    sys.path.insert(0, str(CLIENT.parent))
    ht = importlib.import_module("heptatorch")
    native = importlib.import_module("heptatorch._native")
    tensor = importlib.import_module("heptatorch._tensor")
    optim = importlib.import_module("heptatorch.optim")
    for name, module in list(sys.modules.items()):
        if name == "heptatorch" or name.startswith("heptatorch."):
            if getattr(module, "__file__", None):
                p = Path(module.__file__)
                need(p.parent == CLIENT and p.suffix == ".py", "only fixed complete client imported")
                need(p.read_bytes() == INPUTS[str(p)][1], "import source joins complete read")
    write(OUT / "ORIGINAL_CLIENT_SOURCE_RELATION.json", relation_raw)
    return ht, native, tensor, optim, refs

HT = N = T = O = None

def handle(ordinal):
    return (1 << 32) | (1 << 24) | ordinal

def as_raw(rows, status=0):
    if status:
        return struct.pack("<8s3Q", b"HTORSP03", 3, 0, status)
    return (struct.pack("<8s3Q", b"HTORSP03", 3, len(rows), 0) +
            b"".join(struct.pack("<4Q", row.opcode, 0, row.value, len(row.payload)) + row.payload for row in rows))

class SubstituteNative:
    def __init__(self, session):
        self.session = session
        self.frames = []
        self.sgd = []
        self.outcomes = {}
        self.last_error = None
        self.closed = False

    def command(self, opcode, *fields):
        return self.request([(opcode, *fields)])[0]

    def request(self, commands):
        commands = tuple(tuple(c) for c in commands)
        encoded = N.encode_packet(commands)
        rows, status = [], 0
        try:
            for c in commands:
                response, status = self.answer(c)
                if status:
                    rows = []
                    break
                rows.extend(response)
            raw = as_raw(rows, status)
            event = {"request_hex": encoded.hex(), "response_hex": raw.hex(),
                     "opcodes": [c[0] for c in commands], "status": status}
            self.frames.append(event)
            try:
                return N._parse_response(raw)
            except N.NativeError as error:
                self.last_error = error
                raise
        except BaseException:
            raise

    def answer(self, c):
        s = self.session
        opcode = c[0]
        if opcode == 91:
            p = s.desc[c[1]]
            g = p["gradient"]
            if g:
                s.gradient_references[g] = s.gradient_references.get(g, 0) + 1
            return [N.Response(91, g, b"bad" if p.get("bad_gradient_payload") else b"")], 0
        if opcode in (41, 147) and (opcode == 41 or c[1:3] == (1, 5)):
            h = c[1] if opcode == 41 else c[3]
            if h in s.gradient_references and s.gradient_references[h]:
                s.gradient_references[h] -= 1
                s.gradient_releases.append(h)
            else:
                need(h in s.desc and not s.desc[h].get("released", False), "release an existing temporary buffer")
                s.desc[h]["released"] = True
                s.buffer_releases.append(h)
            return [N.Response(opcode, 1, b"")], 0
        if opcode == 13:
            h = c[1]
            d = s.desc[h]
            shape, strides = d["shape"], d["strides"]
            if len(shape) > 4:
                return [], 7
            words = [len(shape), math.prod(shape), int(d["requires"])] + list(shape) + [0] * (4-len(shape))
            words += list(strides) + [0] * (4-len(shape))
            words += [h + 10000, h + 20000, d["version"], 0, d["elements"] * d["dtype"].itemsize]
            need(len(words) == 16, "complete legacy metadata words")
            return [N.Response(opcode, h, struct.pack("<16Q", *words))], 0
        if opcode == 147 and c[1:3] == (1, 2):
            h = c[3]
            d = s.desc[h]
            shape = d["shape"]
            words = [1, d["dtype"].value, len(shape), math.prod(shape), 0, d["elements"],
                     h + 10000, h + 20000, d["version"], int(d["requires"]), 0, 0, 1, 16*len(shape)]
            words += list(shape) + list(d["strides"])
            return [N.Response(147, h, struct.pack("<" + str(len(words)) + "Q", *words))], 0
        if opcode == 96:
            h = c[1]
            d = s.desc[h]
            words = [d["dtype"].value, d["dtype"].itemsize, 1, int(d["leaf"])]
            if c[2] in (2, 6):
                words.append(0)
            return [N.Response(96, d["dtype"].value, struct.pack("<" + str(len(words)) + "Q", *words))], 0
        if opcode == 61130 and len(c) == 5 and c[1] in (4, 5):
            _, version, h, old_buffer, payload = c
            need(isinstance(payload, N.Payload) and len(payload.data) == 48 and payload.alignment == 8,
                 "full binary64 scalar payload and alignment")
            lr, momentum, dampening, decay, nesterov, maximize = struct.unpack("<4d2Q", payload.data)
            record = {"handle": h, "command_version": version, "old_buffer": old_buffer,
                      "payload_hex": payload.data.hex()}
            self.sgd.append(record)
            queue = self.outcomes.get(h, [])
            outcome = queue.pop(0) if queue else {}
            if "atomic_status" in outcome:
                record["atomic_status"] = outcome["atomic_status"]
                return [], outcome["atomic_status"]
            error = outcome.get("semantic_error", 0)
            actual_version = outcome.get("reply_version", version)
            if error:
                value = outcome.get("value", 0)
            elif old_buffer:
                value = outcome.get("value", old_buffer)
            elif momentum:
                if "value" in outcome:
                    value = outcome["value"]
                else:
                    value = s.make_descriptor(s.desc[h]["dtype"], s.desc[h]["shape"],
                                              requires=False, strides=s.desc[h]["strides"])
                    s.new_buffer_handles.append(value)
            else:
                value = outcome.get("value", 0)
            record["reply_value"] = value
            record["semantic_error"] = error
            data = outcome.get("payload", struct.pack("<2Q", actual_version, error))
            row = N.Response(outcome.get("opcode", 61130), value, data)
            count = outcome.get("count", 1)
            return [row] * count, 0
        if opcode in (8, 9, 92) or (opcode == 61130 and len(c) == 4 and c[1] == 1):
            s.legacy_mutations.append(list(c))
            return [N.Response(opcode, 1, b"")], 0
        raise AssertionError("unplanned synthetic protocol command: " + repr(c))

class SubstituteSession:
    def __init__(self):
        self._gate = threading.RLock()
        self.closed = False
        self._tensors = {}
        self.desc = {}
        self.ordinal = 1
        self.native = SubstituteNative(self)
        self.gradient_references = {}
        self.gradient_releases = []
        self.buffer_releases = []
        self.new_buffer_handles = []
        self.wrapped = []
        self.legacy_mutations = []

    def make_descriptor(self, dtype, shape, *, requires=True, strides=None, leaf=True):
        h = handle(self.ordinal)
        self.ordinal += 1
        shape = tuple(shape)
        if strides is None:
            n, strides = 1, []
            for x in reversed(shape):
                strides.append(n)
                n *= max(x, 1)
            strides = tuple(reversed(strides))
        strides = tuple(strides)
        count = math.prod(shape)
        elements = 1 + sum((x-1)*stride for x, stride in zip(shape, strides)) if count else 0
        self.desc[h] = {"dtype": dtype, "shape": shape, "strides": strides, "leaf": leaf,
                        "requires": requires, "gradient": 0, "version": 0, "elements": elements,
                        "released": False}
        return h

    def parameter(self, dtype, shape=(2,), *, gradient=True, strides=None, leaf=True, rankn=None):
        h = self.make_descriptor(dtype, shape, strides=strides, leaf=leaf)
        p = T.Tensor(self, h, _key=T._TOKEN)
        p._rankn = len(shape) > 4 if rankn is None else rankn
        self._tensors[h] = p
        if gradient:
            g = self.make_descriptor(dtype, shape, requires=False)
            self.desc[h]["gradient"] = g
        return p

    def existing_buffer(self, parameter):
        h = self.make_descriptor(parameter.dtype, parameter.shape, requires=False)
        return self._wrap(N.Response(61130, h, b""), rankn=parameter._rankn)

    def _handle(self, tensor):
        return T.TensorSession._handle(self, tensor)

    def _release_owned_public_reference(self, value, *, rankn=False):
        return T.TensorSession._release_owned_public_reference(self, value, rankn=rankn)

    def _wrap(self, row, *, rankn=False):
        return T.TensorSession._wrap(self, row, rankn=rankn)

    def _attach_native_tensor_finalizer(self, value):
        self.wrapped.append(value._handle)

    def public_state(self, optimizer):
        result = []
        for group in optimizer.param_groups:
            for p in group["params"]:
                values = optimizer.state.get(p, {})
                b = values.get("momentum_buffer")
                result.append({"parameter": p._handle, "state_keys": sorted(values),
                               "buffer": None if b is None else b._handle,
                               "buffer_released": None if b is None else b._released})
        return result

def expected_version(dtype):
    return 5 if dtype in (HT.float16, HT.bfloat16) else 4

def expect_error(fn, error_type, exact_message=None):
    try:
        fn()
    except BaseException as error:
        need(type(error) is error_type, "exact exception class " + repr((type(error).__name__, error_type.__name__)))
        if exact_message is not None:
            need(str(error) == exact_message, "exact exception text")
        return error
    raise AssertionError("expected exception was not raised: " + error_type.__name__)

def record(name, session, optimizer=None, **extra):
    need(all(value == 0 for value in session.gradient_references.values()), "all successful gradient query references balanced")
    row = {"name": name, "status": "PASS", "frames": session.native.frames,
           "SGD_requests": session.native.sgd,
           "gradient_releases": session.gradient_releases,
           "temporary_buffer_releases": session.buffer_releases,
           "new_buffer_handles": session.new_buffer_handles,
           "legacy_mutations": session.legacy_mutations}
    if optimizer is not None:
        row["final_state"] = session.public_state(optimizer)
    row.update(extra)
    ROWS.append(row)

def run_fixtures():
    dtypes = (HT.float32, HT.float64, HT.float16, HT.bfloat16)
    shapes = ((), (2,), (1, 1, 1, 2), (1, 1, 1, 1, 2), (1,) * 63 + (2,))
    for order in itertools.permutations(dtypes):
        s = SubstituteSession()
        ps = [s.parameter(dtype, shapes[(0, 2, 3, 4)[index]]) for index, dtype in enumerate(order)]
        opt = O.SGD(ps, lr=0.125, momentum=0.75, dampening=0.25, weight_decay=0.125, maximize=True)
        need(opt.step() is None, "ordinary step return")
        need([r["handle"] for r in s.native.sgd] == [p._handle for p in ps], "mixed dtype update parameter order")
        need([r["command_version"] for r in s.native.sgd] == [expected_version(d) for d in order],
             "each mixed parameter chooses its own version")
        expected_payload = struct.pack("<4d2Q", 0.125, 0.75, 0.25, 0.125, 0, 1).hex()
        need(all(r["payload_hex"] == expected_payload for r in s.native.sgd), "all six options remain exact binary64/flags")
        need(not s.buffer_releases, "successful group keeps all new momentum buffers")
        for p in ps:
            b = opt.state[p]["momentum_buffer"]
            need(b._handle in s.new_buffer_handles and not b._released and b._rankn == p._rankn,
                 "successful new buffer installed with correct wrapper path")
        record("mixed-permutation-" + "-".join(str(d.value) for d in order), s, opt)

    for dtype in dtypes:
        for shape in shapes:
            s = SubstituteSession()
            p = s.parameter(dtype, shape)
            opt = O.SGD([p], lr=0.125)
            need(opt.step() is None, "plain step return")
            if dtype in (HT.float16, HT.bfloat16) or len(shape) > 4:
                need(len(s.native.sgd) == 1 and s.native.sgd[0]["command_version"] == expected_version(dtype),
                     "lowprecision any rank or highrank stateful route")
                need(not s.legacy_mutations, "stateful route does not use legacy update")
            else:
                need(not s.native.sgd and len(s.legacy_mutations) == 1, "unchanged lowrank plain route")
                command = s.legacy_mutations[0]
                expected = ([61130, 1, p._handle, struct.unpack("<Q", struct.pack("<d", 0.125))[0]]
                            if dtype is HT.float64 else
                            [9, p._handle, struct.unpack("<I", struct.pack("<f", 0.125))[0]])
                need(command == expected, "original plain SGD wire bytes retained")
            need(not opt.state, "momentum-free step creates no Python state")
            record("plain-dtype-" + str(dtype.value) + "-rank-" + str(len(shape)), s, opt)

    boundary_shapes = ((0,), (1, 0, 1, 1, 2), (2, 2), (1, 1, 1, 2, 2))
    for dtype in dtypes:
        for shape in boundary_shapes:
            s = SubstituteSession()
            strides = None
            if shape == (2, 2):
                strides = (1, 2)
            elif shape == (1, 1, 1, 2, 2):
                strides = (4, 4, 4, 1, 2)
            p = s.parameter(dtype, shape, strides=strides)
            opt = O.SGD([p], momentum=0.5)
            opt.step()
            b = opt.state[p]["momentum_buffer"]
            need(b.metadata().shape == shape and b.dtype is dtype, "full synthetic shape/dtype preserved through wrapping")
            need(s.native.sgd[0]["command_version"] == expected_version(dtype), "empty/noncontiguous route version")
            record("metadata-boundary-" + str(dtype.value) + "-" + repr(shape), s, opt,
                   numerical_or_geometry_execution=False)

    for missing in range(4):
        s = SubstituteSession()
        ps = [s.parameter(d, (1, 1, 1, 1, 2), gradient=i != missing) for i, d in enumerate(dtypes)]
        opt = O.SGD(ps, momentum=0.9)
        opt.step()
        need([r["handle"] for r in s.native.sgd] == [p._handle for i, p in enumerate(ps) if i != missing],
             "absent gradient skipped in exact order")
        need(ps[missing] not in opt.state, "absent gradient makes no state")
        record("mixed-skip-absent-" + str(missing), s, opt)

    errors = {
        611302: "unsupported operation: some elements of the input tensor and the written-to tensor refer to a single memory location. Please clone() the tensor before performing the operation.",
        611304: "unsupported operation: more than one element of the written-to tensor refers to a single memory location. Please clone() the tensor before performing the operation.",
    }
    for dtype in dtypes:
        for semantic in (611302, 611303, 611304):
            s = SubstituteSession()
            p = s.parameter(dtype, (1, 1, 1, 1, 2))
            opt = O.SGD([p])
            s.native.outcomes[p._handle] = [{"semantic_error": semantic}]
            label = "c10::Half" if dtype is HT.float16 else "c10::BFloat16" if dtype is HT.bfloat16 else "float"
            expected = errors.get(semantic, "value cannot be converted to type " + label + " without overflow")
            e = expect_error(opt.step, RuntimeError, expected)
            need(not opt.state and len(s.native.sgd) == 1, "semantic error no retry/no momentum state")
            record("semantic-" + str(dtype.value) + "-" + str(semantic), s, opt,
                   exception={"type": type(e).__name__, "message": str(e)})

        for wrong in (0, 4 if expected_version(dtype) == 5 else 5, (1 << 64)-1):
            s = SubstituteSession()
            p = s.parameter(dtype, (1, 1, 1, 1, 2))
            opt = O.SGD([p])
            s.native.outcomes[p._handle] = [{"reply_version": wrong}]
            e = expect_error(opt.step, N.ProtocolError, "native SGD semantic reply has an invalid schema")
            need(len(s.native.sgd) == 1 and not opt.state, "wrong version rejected without retry or state")
            record("wrong-version-" + str(dtype.value) + "-" + str(wrong), s, opt,
                   exception={"type": type(e).__name__, "message": str(e)})

        for status in (7, 9):
            s = SubstituteSession()
            p = s.parameter(dtype, (1, 1, 1, 1, 2))
            opt = O.SGD([p])
            s.native.outcomes[p._handle] = [{"atomic_status": status}]
            e = expect_error(opt.step, N.NativeError)
            need(e is s.native.last_error and e.status == status, "ordinary atomic refusal retains exact original exception")
            need("without overflow" not in str(e) and "Please clone" not in str(e), "ordinary 7/9 not reclassified semantic error")
            record("atomic-status-" + str(dtype.value) + "-" + str(status), s, opt,
                   exception={"type": type(e).__name__, "status": e.status, "message": str(e)})

    malformed = [
        ("no-row", {"count": 0}), ("two-rows", {"count": 2}), ("wrong-opcode", {"opcode": 61131}),
        ("empty-payload", {"payload": b""}), ("short-payload", {"payload": b"\0"*8}),
        ("long-payload", {"payload": b"\0"*24}), ("atomic7-as-semantic", {"semantic_error": 7}),
        ("atomic9-as-semantic", {"semantic_error": 9}), ("unknown-semantic", {"semantic_error": 611305}),
        ("error-with-handle", {"semantic_error": 611303, "value": handle(999)}),
        ("no-momentum-unexpected-handle", {"value": handle(999)}),
    ]
    for name, outcome in malformed:
        for dtype in (HT.float16, HT.float64):
            s = SubstituteSession()
            p = s.parameter(dtype, (1, 1, 1, 1, 2))
            opt = O.SGD([p])
            s.native.outcomes[p._handle] = [dict(outcome)]
            e = expect_error(opt.step, N.ProtocolError)
            need(len(s.native.sgd) == 1 and not opt.state, "malformed semantic reply no retry/no state")
            record("malformed-" + str(dtype.value) + "-" + name, s, opt,
                   exception={"type": type(e).__name__, "message": str(e)})

    for bad in (0, 1, 0x01000001, 0x102000001, (1 << 64)-1):
        s = SubstituteSession()
        p = s.parameter(HT.bfloat16, (2,))
        opt = O.SGD([p], momentum=0.5)
        s.native.outcomes[p._handle] = [{"value": bad}]
        e = expect_error(opt.step, N.ProtocolError, "native SGD returned an invalid momentum handle")
        need(opt.state[p] == {} and not s.wrapped, "invalid returned handle not wrapped or installed")
        record("invalid-new-momentum-" + str(bad), s, opt,
               exception={"type": type(e).__name__, "message": str(e)})

    s = SubstituteSession()
    p = s.parameter(HT.float16, (1, 1, 1, 1, 2))
    opt = O.SGD([p], momentum=0.5)
    old_buffer = s.existing_buffer(p)
    opt.state[p] = {"momentum_buffer": old_buffer}
    s.native.outcomes[p._handle] = [{"value": handle(777)}]
    e = expect_error(opt.step, N.ProtocolError, "native SGD changed an existing momentum handle")
    need(opt.state[p]["momentum_buffer"] is old_buffer and not old_buffer._released and not s.buffer_releases,
         "existing buffer identity preserved on changed-handle rejection")
    record("existing-momentum-identity-refusal", s, opt,
           exception={"type": type(e).__name__, "message": str(e)})

    outcomes = [(str(code), {"semantic_error": code}, RuntimeError) for code in (611302, 611303, 611304)]
    outcomes += [("atomic-" + str(code), {"atomic_status": code}, N.NativeError) for code in (7, 9)]
    outcomes += [("wrong-version", {"reply_version": 4, "value": 0}, N.ProtocolError)]
    for existing in (False, True):
        for label, outcome, error_type in outcomes:
            s = SubstituteSession()
            prior = [s.parameter(HT.float32, (2,)), s.parameter(HT.bfloat16, (1, 1, 1, 1, 2))]
            current = [s.parameter(HT.float64, (2,)), s.parameter(HT.float16, (1, 1, 1, 1, 2)),
                       s.parameter(HT.bfloat16, (2,)), s.parameter(HT.float32, (2,))]
            later = [s.parameter(HT.float16, (2,))]
            opt = O.SGD([{"params": prior}, {"params": current}, {"params": later}], momentum=0.5)
            old_buffer = None
            if existing:
                old_buffer = s.existing_buffer(current[0])
                opt.state[current[0]] = {"momentum_buffer": old_buffer}
            s.native.outcomes[current[2]._handle] = [dict(outcome)]
            e = expect_error(opt.step, error_type)
            need([r["handle"] for r in s.native.sgd] == [p._handle for p in prior + current[:3]],
                 "failure stops current group and future groups without replay")
            for p in prior:
                b = opt.state[p]["momentum_buffer"]
                need(not b._released and b._handle not in s.buffer_releases, "previous completed group buffer retained")
            released_parameters = current[:2] if not existing else current[1:2]
            expected_release = [r["reply_value"] for r in s.native.sgd if r["handle"] in [p._handle for p in released_parameters]]
            need(s.buffer_releases == expected_release, "failed-group newly wrapped buffers released in creation order")
            for p in released_parameters:
                need(opt.state[p] == {}, "failed group new momentum never installed")
            if existing:
                need(opt.state[current[0]]["momentum_buffer"] is old_buffer and not old_buffer._released,
                     "failed group existing momentum object retained")
            need(current[2] in opt.state and opt.state[current[2]] == {}, "failing parameter no new buffer")
            need(later[0] not in opt.state, "later group untouched")
            if error_type is N.NativeError:
                need(e is s.native.last_error and e.status == outcome["atomic_status"], "failed-group atomic exception not replaced")
            record("group-failure-" + label + "-existing-" + str(existing), s, opt,
                   exception={"type": type(e).__name__, "message": str(e)},
                   preserved_existing_native_values_not_asserted=True)

    for dtype in dtypes:
        s = SubstituteSession()
        p = s.parameter(dtype, (1, 1, 1, 1, 2))
        opt = O.SGD([p], momentum=0.8)
        opt.step()
        first = opt.state[p]["momentum_buffer"]
        opt.step()
        need(opt.state[p]["momentum_buffer"] is first and not s.buffer_releases,
             "repeat success reuses identical existing momentum wrapper")
        need(s.native.sgd[-1]["old_buffer"] == first._handle and len(s.new_buffer_handles) == 1,
             "second step sends exact existing momentum handle")
        saved = opt.state_dict()
        opt2 = O.SGD([p], momentum=0.1)
        opt2.load_state_dict(saved)
        need(opt2.state[p]["momentum_buffer"] is first and opt2.param_groups[0]["momentum"] == 0.8,
             "checkpoint preserves dtype-matched buffer identity and options")
        record("repeat-and-state-dict-" + str(dtype.value), s, opt2)

    for dtype in dtypes:
        for set_none in (True, False):
            s = SubstituteSession()
            p = s.parameter(dtype, (1, 1, 1, 1, 2))
            opt = O.SGD([p])
            opt.zero_grad(set_to_none=set_none)
            expected = [92, p._handle, 0] if set_none else [8, p._handle]
            need(s.legacy_mutations == [expected] and not s.native.sgd, "unchanged zero_grad protocol")
            record("zero-grad-" + str(dtype.value) + "-" + str(set_none), s, opt)

    for dtype in (HT.bool, HT.int64, HT.complex64, HT.complex128):
        s = SubstituteSession()
        p = s.parameter(dtype, (2,), gradient=False)
        e = expect_error(lambda: O.SGD([p]), TypeError, "SGD requires native Half, BFloat16, F32 or F64 parameters")
        need(not s.native.sgd, "unsupported dtype refused before update")
        record("unsupported-dtype-" + str(dtype.value), s,
               exception={"type": type(e).__name__, "message": str(e)})

    s = SubstituteSession()
    p = s.parameter(HT.float16, (2,), leaf=False)
    e = expect_error(lambda: O.SGD([p]), ValueError, "SGD parameters must be native leaf Tensors")
    record("nonleaf-rejected", s, exception={"type": type(e).__name__, "message": str(e)})

    for defect in ("dtype", "shape", "session", "released", "unknown-field"):
        s = SubstituteSession()
        p = s.parameter(HT.float16, (1, 1, 1, 1, 2))
        opt = O.SGD([p], momentum=0.9)
        b = s.existing_buffer(p)
        opt.state[p] = {"momentum_buffer": b}
        error_type = ValueError
        if defect == "dtype":
            s.desc[b._handle]["dtype"] = HT.bfloat16
            error_type = TypeError
        elif defect == "shape":
            s.desc[b._handle]["shape"] = (1, 1, 1, 1, 1)
        elif defect == "session":
            b._session = SubstituteSession()
        elif defect == "released":
            b._released = True
            error_type = N.ProtocolError
        elif defect == "unknown-field":
            opt.state[p]["not_momentum"] = 1
        e = expect_error(opt.step, error_type)
        need(not s.native.sgd and not s.gradient_releases, "invalid state rejected before first gradient query/update")
        record("state-guard-" + defect, s, opt,
               exception={"type": type(e).__name__, "message": str(e)})

    s = SubstituteSession()
    ps = [s.parameter(HT.float32, (2,)), s.parameter(HT.float16, (), gradient=False)]
    opt = O.SGD(ps)
    marker = object()
    closure_calls = []
    def closure():
        closure_calls.append(True)
        need(HT.is_grad_enabled(), "closure sees enabled gradient mode")
        return marker
    with HT.no_grad():
        got = opt.step(closure)
        need(not HT.is_grad_enabled(), "caller gradient mode restored")
    need(got is marker and closure_calls == [True], "closure evaluated exactly once and value retained")
    need(len(s.native.sgd) == 1 and s.native.sgd[0]["command_version"] == 4,
         "absent lowprecision parameter still routes mixed step consistently")
    record("closure-once-mixed-absent", s, opt)

def main():
    global HT, N, T, O
    HT, N, T, O, refs = initialize()
    read(Path(__file__).resolve())
    run_fixtures()
    need(not DENIED, "no native/model/Torch/network attempt")
    need("torch" not in sys.modules, "Torch was never imported")
    for path, (identity, raw) in list(INPUTS.items()):
        p = Path(path)
        need(physical(p) == identity and p.read_bytes() == raw and physical(p) == identity,
             "all original source inputs unchanged after every fixture")
    raw_rows = b"".join((json.dumps(row, sort_keys=True, allow_nan=False) + "\n").encode() for row in ROWS)
    proof = gzip.compress(raw_rows, compresslevel=6, mtime=0)
    need(gzip.decompress(proof) == raw_rows, "complete fixture proof gzip inverse")
    write(OUT / "COMPLETE_PROTOCOL_FIXTURES.jsonl.gz", proof)
    census = [{"path": path, "physical_identity_excluding_atime": identity, **pin(raw)}
              for path, (identity, raw) in sorted(INPUTS.items())]
    write(OUT / "COMPLETE_INPUT_CENSUS.json", encode(census))
    summary = [{"name": row["name"], "frames": len(row["frames"]),
                "SGD_requests": len(row["SGD_requests"]), "exception": row.get("exception"),
                "temporary_buffer_releases": row["temporary_buffer_releases"],
                "final_state": row.get("final_state")} for row in ROWS]
    cpu, wall = time.process_time() - CPU0, time.monotonic() - WALL0
    need(cpu < 20 and wall < 30, "independent review observation within its own fixed budget")
    report = {
        "schema": "heptatorch.current-client.SGD-v5.independent-protocol-substitute-review.v1",
        "status": "PASS_PYTHON_PROTOCOL_SUBSTITUTE_ONLY",
        "source_candidate": pin(INPUTS[str(CLIENT / "optim.py")][1]),
        "source_parent": pin(INPUTS[str(PARENT / "optim.py")][1]),
        "source_complete_files": 14, "unchanged_other_files": 13,
        "complete_nine_edits_forward_and_inverse": True,
        "unchanged_Adam_and_AdamW_complete_bodies": True,
        "only_changed_SGD_methods": ["_validate_parameters", "_stateful_step", "step"],
        "fixtures": len(ROWS), "complete_synthetic_frames": sum(len(row["frames"]) for row in ROWS),
        "synthetic_SGD_requests": sum(len(row["SGD_requests"]) for row in ROWS),
        "assertions": CHECKS, "CPU_seconds": cpu, "wall_seconds": wall,
        "review_budget": {"CPU_seconds": 20, "wall_seconds": 30, "AS_bytes": 512 << 20},
        "limits_readback": {"CPU": list(resource.getrlimit(resource.RLIMIT_CPU)),
                            "AS": list(resource.getrlimit(resource.RLIMIT_AS))},
        "maximum_RSS_KiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "input_files": len(INPUTS), "input_bytes": sum(len(raw) for _, raw in INPUTS.values()),
        "full_protocol_proof": {"compressed": pin(proof), "decoded": pin(raw_rows)},
        "fixture_results": summary,
        "substituted_boundaries": [
            "All replies are synthetic public protocol bytes; native._parse_response and encode_packet are original.",
            "Original Tensor metadata/release and TensorSession handle/wrap/release methods are exercised against an in-memory descriptor table.",
            "The fake finalizer attachment records handles only. No native allocation, tensor arithmetic or Owner transition is simulated or qualified."
        ],
        "findings": {
            "per_parameter_dtype_versions": {"0": 4, "4": 4, "5": 5, "6": 5},
            "wrong_reply_version_rejected": True,
            "Half_611303_RuntimeError": "value cannot be converted to type c10::Half without overflow",
            "BFloat16_611303_RuntimeError": "value cannot be converted to type c10::BFloat16 without overflow",
            "ordinary_7_9_same_NativeError_instance": True,
            "failed_group_new_wrapped_momentum_released": True,
            "previous_completed_group_momentum_preserved": True,
            "existing_momentum_wrapper_preserved_on_later_failure": True,
            "original_plain_F32_F64_lowrank_commands_preserved": True
        },
        "new_native_execution": False, "new_VM_execution": False, "new_Torch_execution": False,
        "numerical_qualification": False, "Owner_qualification": False,
        "hard_resource_qualification": False,
        "original_client_files_modified": False,
        "original_native48_execution_not_repeated": True,
        "limitations": [
            "This proves Python source/protocol behavior only for the explicit synthetic fixtures.",
            "No tensor values, lowprecision rounding, HIA storage/version/alias transitions or native EOF/cgroup lifecycle are established.",
            "Malformed-current-reply ownership cannot be inferred; cleanup claims cover already validated and wrapped pending handles.",
            "The preserved F64 611303 error spelling is float, as in the exact parent; this review does not create a new numerical overflow oracle."
        ]
    }
    write(OUT / "REPORT.json", encode(report))
    need(time.process_time() - CPU0 < 20 and time.monotonic() - WALL0 < 30,
         "post-write review CPU/wall bound")
    signal.alarm(0)
    print(json.dumps({"status": report["status"], "fixtures": report["fixtures"],
                      "synthetic_frames": report["complete_synthetic_frames"],
                      "assertions": report["assertions"], "CPU_seconds": cpu, "wall_seconds": wall,
                      "report": pin((OUT / "REPORT.json").read_bytes())}, sort_keys=True), flush=True)

if __name__ == "__main__":
    try:
        main()
    except BaseException as error:
        signal.alarm(0)
        failure = {"status": "FAIL", "exception": type(error).__name__, "message": str(error),
                   "traceback": traceback.format_exc(), "completed_fixtures": len(ROWS),
                   "assertions": CHECKS, "CPU_seconds": time.process_time()-CPU0,
                   "wall_seconds": time.monotonic()-WALL0, "no_native_or_model_run": True}
        if OUT.exists():
            for name, raw in (("FAILURE.json", encode(failure)),
                              ("COMPLETED_FIXTURES.jsonl.gz", gzip.compress(b"".join(
                                  (json.dumps(row, sort_keys=True, allow_nan=False)+"\n").encode()
                                  for row in ROWS), compresslevel=6, mtime=0))):
                p = OUT / name
                if not p.exists():
                    write(p, raw)
        print(json.dumps(failure, sort_keys=True), flush=True)
        raise
