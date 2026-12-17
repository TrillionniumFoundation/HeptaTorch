"""Source-bound Tensor-entry obligations for the fixed 2831 image.

No trace row is an input. A false result proves a no-entry source branch.
A true result REQUIRES an observed entry; it does not assert that an operating
system allocation succeeded. Failed allocations never silently reduce the
required observation. Original numerical/Owner readers remain mandatory.
"""
import base64
from collections import Counter
import hashlib
import json
import re
import stat
import struct
from pathlib import Path

BASIS_SHA = "cb1f451e4fbfabb5803abb638420119b4140b5d35d5afb8e0d2e53f1186b4c63"
AGGREGATE_SHA = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
OWNERS_SHA = "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"
IMAGE_SHA = "adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"
U64 = (1 << 64) - 1
SESSION_OUTPUT_CAPACITY = 1 << 20
FUNCTION = re.compile(rb"^fn (\w+)\([^\n]* entry\([^\n]*\n.*?^end\n", re.M | re.S)
READ_ROOTS = ("state_header", "frame_valid", "getr", "object_size", "so_rget")
NO_ENTRY_TAILS = ("generator_step", "mux_refuse_generator", "mux_refuse_tensor")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def same(left, right):
    return json.dumps(left, sort_keys=True, allow_nan=False, separators=(",", ":")) == json.dumps(
        right, sort_keys=True, allow_nan=False, separators=(",", ":"))


def strict_json(raw):
    def pairs(rows):
        result = {}
        for key, value in rows:
            need(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    def invalid(value):
        raise ValueError("non-finite JSON: " + value)
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=invalid)


def source_paths():
    here = Path(__file__).resolve()
    return [here, here.with_name("full35_entry_classifier_basis.json")]


def full_read(path):
    path = Path(path)
    need(path.is_absolute() and path.resolve() == path, "canonical source path")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "unique regular source")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(all(getattr(before, k) == getattr(after, k) for k in fields), "stable entire source")
    need(len(raw) == before.st_size, "source complete EOF")
    return raw


def functions(raw):
    need(type(raw) is bytes, "complete HIA source bytes")
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in matches}
    need(len(result) == len(matches), "unique defined HIA function names")
    return result


def _parse(raw):
    text = raw.decode("ascii")
    lines = text.splitlines()
    head = re.fullmatch(r"fn (\w+)\((.*?)\) -> \((.*?)\) effects\([^)]*\) entry\((\w+)\)", lines[0])
    need(head is not None and lines[-1] == "end", "complete HIA function")
    def parameters(value):
        if not value:
            return []
        answer = []
        for item in value.split(","):
            match = re.fullmatch(r"(\w+):(\w+)", item)
            need(match is not None, "typed HIA parameter")
            answer.append((match[1], match[2]))
        return answer
    args = parameters(head[2])
    blocks, current, defined = {}, None, set()
    for line in lines[1:-1]:
        block = re.fullmatch(r"block (\w+)\((.*?)\)", line)
        if block:
            name, params = block[1], parameters(block[2])
            need(name not in blocks, "unique HIA block")
            for key, kind in params:
                need(key not in defined, "unique static SSA definition")
                defined.add(key)
            current = (params, [])
            blocks[name] = current
        else:
            need(current is not None and line.startswith("  "), "complete HIA instruction")
            instruction = line[2:]
            assign = re.match(r"(.+?) = ", instruction)
            if assign and assign[1] != "_":
                for key, kind in parameters(assign[1]):
                    need(key not in defined, "unique static SSA instruction")
                    defined.add(key)
            current[1].append(instruction)
    need(head[4] in blocks and blocks[head[4]][0] == args, "complete original entry signature")
    for params, rows in blocks.values():
        need(rows and (rows[-1].startswith(("ret(", "jump ", "branch "))), "explicit final terminator")
        need(not any(x.startswith(("ret(", "jump ", "branch ")) for x in rows[:-1]),
             "nothing follows a block terminator")
    return head[1], head[4], blocks


def _load_basis():
    raw = full_read(source_paths()[1])
    need(sha(raw) == BASIS_SHA, "complete fixed classifier basis")
    basis = strict_json(raw)
    need(basis["schema"] == "heptatorch.full35.entry-classifier.fixed-basis.v1", "fixed basis schema")
    need(basis["aggregate"] == dict(bytes=9255978, sha256=AGGREGATE_SHA, functions=2831),
         "complete fixed aggregate identity")
    owners = basis["owners_source"].encode()
    need(sha(owners) == OWNERS_SHA and len(owners) == 19708, "entire actual owners module")
    bodies = {n: b.encode() for n, b in basis["bodies"].items()}
    for name, raw_body in bodies.items():
        need(basis["body_pins"][name] == dict(bytes=len(raw_body), sha256=sha(raw_body)),
             "whole original definition: " + name)
    for name, body in functions(owners).items():
        need(name not in bodies, "no implicit owner/runtime definition collision")
        bodies[name] = body
    graph = basis["no_entry"]
    for root in graph["roots"]:
        pending, found = [root], set()
        while pending:
            name = pending.pop()
            if name in found:
                continue
            need(name != "entry" and name in graph["bodies"], "complete no-entry call closure")
            found.add(name)
            for row in graph["bodies"][name]:
                pending.extend(row["calls"])
        need(sorted(found) == graph["closures"][root], "all conservative callee alternatives included")
    prefix = base64.b64decode(basis["startup"]["constant_prefix_base64"], validate=True)
    actual = base64.b64decode(basis["startup"]["actual_prefix_base64"], validate=True)
    p = basis["startup"]["proof"]
    need(len(prefix) == 1485 and len(actual) == 4096 and sha(actual) == p["page_sha256"],
         "entire source-derived and actual startup page")
    holes = ((96, 8), (104, 8), (372, 8), (875, 4), (1357, 4))
    need(all(a == b or any(at <= i < at + size for at, size in holes)
             for i, (a, b) in enumerate(zip(prefix, actual))), "only original whole linker patch sites")
    need(actual[1485:] == bytes(4096 - 1485), "complete startup-to-object page padding")
    need(actual[764:773] == bytes.fromhex("49c744247800001000"),
         "actual instruction stores full output capacity to ABI slot")
    need(p["session_output_capacity"] == SESSION_OUTPUT_CAPACITY and
         p["native_sha256"] == IMAGE_SHA and p["native_bytes"] == 10674176,
         "None binds only the fixed Session startup capacity")
    parsed = {name: _parse(raw_body) for name, raw_body in bodies.items()}
    need(all(name == value[0] for name, value in parsed.items()), "function names match all files")
    return basis, bodies, parsed


_BASIS, _BODIES, _PARSED = _load_basis()


class View:
    __slots__ = ("size", "data", "role", "written")
    def __init__(self, data=None, *, size=None, role="readonly"):
        need(data is None or type(data) is bytes, "exact immutable bytes")
        self.size = len(data) if data is not None else size
        need(type(self.size) is int and 0 <= self.size <= U64, "unsigned buffer length")
        self.data, self.role, self.written = data, role, {}


class Reached(Exception):
    pass


class NoEntry(Exception):
    def __init__(self, route):
        self.route = route


class VM:
    """Read-only pre-entry evaluation of the complete fixed SSA bodies.

    Only two allocations are abstracted as successful. This is a strict
    observation requirement, not an assertion about the host allocator.
    The failed-allocation edges in both fixed bodies return without entry.
    No actual Owner byte is ever written by this evaluator.
    """
    def __init__(self, parsed=None):
        self.parsed = _PARSED if parsed is None else parsed
        self.steps = 0
        self.calls = Counter()
        self.allocations = []
        self.released_scratch = set()
        self.path = hashlib.sha256()
        self.last_error = None
        self.depth = 0

    def event(self, name, block):
        self.path.update((name + ":" + block + "\n").encode())

    def integer(self, value):
        need(type(value) is int and 0 <= value <= U64, "unsigned original integer")
        return value

    def evaluate(self, name, args):
        self.calls[name] += 1
        need(name in self.parsed, "unknown HIA callee")
        self.depth += 1
        need(self.depth <= 64, "bounded original call stack")
        try:
            return self._evaluate(name, args)
        finally:
            self.depth -= 1

    def _evaluate(self, name, args):
        unused, current, blocks = self.parsed[name]
        values = tuple(args)
        while True:
            self.event(name, current)
            params, rows = blocks[current]
            need(len(params) == len(values), "all HIA block arguments")
            env = dict(zip((p[0] for p in params), values))
            def arguments(text):
                if not text:
                    return ()
                keys = text.split(",")
                need(all(k in env for k in keys), "no undefined SSA value")
                return tuple(env[k] for k in keys)
            transfer = None
            for index, line in enumerate(rows):
                self.steps += 1
                need(self.steps <= 200000, "complete evaluation budget; never partial PASS")
                ret = re.fullmatch(r"ret\((.*?)\)", line)
                if ret:
                    return arguments(ret[1])
                jump = re.fullmatch(r"jump (\w+)\((.*?)\)", line)
                if jump:
                    transfer = (jump[1], arguments(jump[2]))
                    break
                branch = re.fullmatch(r"branch (\w+) (\w+)\((.*?)\) (\w+)\((.*?)\)", line)
                if branch:
                    need(branch[1] in env and type(env[branch[1]]) is bool, "exact boolean branch")
                    transfer = ((branch[2], arguments(branch[3])) if env[branch[1]]
                                else (branch[4], arguments(branch[5])))
                    break
                m = re.fullmatch(r"(.+?) = ([\w.]+)\((.*?)\)(?: (\{.*\}))?", line)
                need(m is not None, "unknown complete HIA instruction")
                lhs, op, raw_args, raw_attr = m.groups()
                arg = arguments(raw_args)
                attr = strict_json(raw_attr) if raw_attr else {}
                if op == "call":
                    need(set(attr) == {"function"}, "exact call attribute")
                    callee = attr["function"]
                    if callee in NO_ENTRY_TAILS:
                        expected = [x.split(":")[0] for x in lhs.split(",")]
                        need(index + 1 == len(rows) - 1 and rows[index + 1] ==
                             "ret(" + ",".join(expected) + ")", "no-entry delegation is an exact return")
                        raise NoEntry(callee)
                    if callee == "entry":
                        need(name == "step_impl" and current == "execute" and len(arg) == 4,
                             "only the original actual Tensor entry call")
                        raise Reached()
                    if callee == "make_trial":
                        need(name == "step_impl" and current == "attempt" and len(arg) == 3,
                             "only original transactional allocation")
                        state, slots, pool = arg
                        amount, = self.evaluate("object_size", (slots, pool))
                        need(type(state) is View and state.role == "actual-owner", "actual owner before trial")
                        if state.size:
                            old_slots, = self.evaluate("so_rget", (state, 16))
                            old_pool, = self.evaluate("so_rget", (state, 24))
                            need((slots, pool) == (old_slots, old_pool) and amount == state.size,
                                 "first trial takes the exact equal-geometry whole-copy clone branch")
                        else:
                            need((slots, pool) == (64, 131072), "fixed first-owner initialization")
                        self.allocations.append(dict(kind="make_trial", bytes=amount,
                            success_is_required_observation_condition=True))
                        result = (state, View(size=amount, role="conditional-trial"), 0)
                    else:
                        result = self.evaluate(callee, arg)
                elif op == "const":
                    need(set(attr) == {"value"} and not arg, "exact constant")
                    result = (attr["value"],)
                elif op == "int.cast":
                    need(attr == {"mode": "wrap"} and len(arg) == 1, "only original integer wrap cast")
                    need(type(arg[0]) in (int, bool), "integer cast operand")
                    result = (int(arg[0]),)
                elif op == "buffer.len":
                    need(not attr and len(arg) == 1 and type(arg[0]) is View, "buffer length")
                    result = (arg[0].size,)
                elif op == "buffer.load":
                    need(not attr and len(arg) == 2 and type(arg[0]) is View, "byte load")
                    view, at = arg
                    self.integer(at)
                    need(view.data is not None and at < view.size, "full original read is within actual bytes")
                    result = (view.data[at],)
                elif op == "buffer.store":
                    need(not attr and len(arg) == 3, "byte store shape")
                    view, at, value = arg
                    need(type(view) is View and view.role == "output" and type(at) is int
                         and 0 <= at < view.size and type(value) is int and 0 <= value <= 255,
                         "no Owner or arbitrary-memory writes")
                    view.written[at] = value
                    result = ()
                elif op in ("borrow.read", "borrow.mut"):
                    need(not attr and len(arg) == 1 and type(arg[0]) is View, "whole original borrow")
                    result = arg
                elif op == "loan.end":
                    need(not attr and len(arg) == 1 and type(arg[0]) is View, "whole original loan end")
                    result = ()
                elif op == "owner.drop":
                    need(not attr and name == "tensor_step" and current == "execute" and len(arg) == 1,
                         "only original pre-entry scratch release")
                    scratch, = arg
                    need(type(scratch) is View and scratch.role == "conditional-scratch" and
                         scratch.size == 5056 and id(scratch) not in self.released_scratch,
                         "release only the unique conditional scratch; never actual Owner")
                    self.released_scratch.add(id(scratch))
                    result = ()
                elif op == "buffer.try_new":
                    need(not attr and name == "tensor_step" and current == "allocate" and arg == (5056,),
                         "only complete fixed pre-entry scratch allocation")
                    self.allocations.append(dict(kind="scratch", bytes=5056,
                        success_is_required_observation_condition=True))
                    result = (View(size=5056, role="conditional-scratch"), True)
                elif op.startswith("compare."):
                    need(not attr and len(arg) == 2 and all(type(x) is int for x in arg), "integer comparison")
                    a, b = map(self.integer, arg)
                    forms = {"eq": a == b, "ne": a != b, "lt": a < b, "le": a <= b,
                             "gt": a > b, "ge": a >= b}
                    need(op[8:] in forms, "known unsigned comparison")
                    result = (forms[op[8:]],)
                elif op.startswith("bool."):
                    need(not attr and len(arg) == 2 and all(type(x) is bool for x in arg),
                         "boolean operands")
                    need(op in ("bool.or", "bool.and"), "only explicit boolean operations")
                    result = ((arg[0] or arg[1]) if op == "bool.or" else (arg[0] and arg[1]),)
                elif op == "select":
                    need(not attr and len(arg) == 3 and type(arg[0]) is bool, "complete select")
                    result = (arg[1] if arg[0] else arg[2],)
                elif op in ("int.add.wrap", "int.sub.wrap", "int.mul.wrap", "int.div.checked",
                            "int.rem.checked", "int.shl.checked", "int.shr.checked", "bit.and", "bit.or"):
                    need(not attr and len(arg) == 2, "two integer operands")
                    a, b = map(self.integer, arg)
                    if op == "int.add.wrap": value = (a + b) & U64
                    elif op == "int.sub.wrap": value = (a - b) & U64
                    elif op == "int.mul.wrap": value = (a * b) & U64
                    elif op == "int.div.checked":
                        need(b != 0, "checked nonzero divisor"); value = a // b
                    elif op == "int.rem.checked":
                        need(b != 0, "checked nonzero divisor"); value = a % b
                    elif op == "int.shl.checked":
                        need(b < 64, "checked shift"); value = (a << b) & U64
                    elif op == "int.shr.checked":
                        need(b < 64, "checked shift"); value = a >> b
                    elif op == "bit.and": value = a & b
                    else: value = a | b
                    result = (value,)
                else:
                    raise ValueError("unknown operation; not a classification: " + op)
                if lhs == "_":
                    need(result == (), "discard only void result")
                else:
                    destinations = [x.split(":") for x in lhs.split(",")]
                    need(len(destinations) == len(result), "complete result arity")
                    for (variable, kind), value in zip(destinations, result):
                        if kind in ("u8", "u32", "u64", "usize"):
                            need(type(value) is int, "exact scalar result")
                            value &= (1 << {"u8": 8, "u32": 32, "u64": 64, "usize": 64}[kind]) - 1
                        elif kind == "bool":
                            need(type(value) is bool, "exact boolean result")
                        else:
                            need(kind in ("readbuf", "mutbuf", "buffer") and type(value) is View,
                                 "known whole buffer result")
                        env[variable] = value
            need(transfer is not None and transfer[0] in blocks, "complete explicit block transfer")
            current, values = transfer

    def evidence(self):
        return dict(instructions=self.steps, full_function_call_counts=dict(sorted(self.calls.items())),
                    evaluated_block_path_sha256=self.path.hexdigest(),
                    conditional_allocations=self.allocations,
                    released_conditional_scratch=len(self.released_scratch), actual_owner_mutated=False)


def _capacity(value):
    if value is None:
        return SESSION_OUTPUT_CAPACITY, "complete-fixed-Session-startup"
    need(type(value) is int and 0 <= value <= U64, "exact actual ABI output capacity")
    return value, "original-ABI-request"


def _result(body, state, capacity, source, reached, route, vm, actual_owner):
    answer = dict(schema="heptatorch.full35.source-bound-entry-classification.v1",
        reached_entry=bool(reached), obligation=("REQUIRE_OBSERVED_ENTRY" if reached else "SOURCE_PROVED_NO_ENTRY"),
        minimum_entry_calls=1 if reached else 0, route=route,
        request=dict(bytes=len(body), sha256=sha(body)), output_capacity=capacity,
        capacity_source=source, basis_sha256=BASIS_SHA, aggregate_sha256=AGGREGATE_SHA,
        owners_source_sha256=OWNERS_SHA, original_wire_multiplicity_preserved_by_caller=True,
        actual_entry_inferred_without_hardware=False, actual_owner_bytes_supplied=actual_owner,
        numerical_or_owner_qualification_transferred=False,
        source_evaluation=vm.evidence())
    if actual_owner:
        answer["owner_before"] = dict(bytes=len(state), sha256=sha(state))
    if reached:
        answer["positive_semantics"] = ("An actual entry is REQUIRED. This does not prove host allocation success; "
            "a pre-entry allocation failure causes the complete observation gate to fail, never to skip this frame.")
        answer["internal_retry_count_inferred"] = False
    return answer


def classify(body, owner_bytes, output_capacity=None):
    """Actual body + whole original pre-frame Owner + actual/Session capacity.

    reached_entry is the strict REQUIRED observation predicate, not a report of
    measured execution. False is backed by a complete no-entry source branch.
    """
    need(type(body) is bytes and type(owner_bytes) is bytes, "exact complete original body and Owner bytes")
    capacity, origin = _capacity(output_capacity)
    vm = VM()
    reached, route = False, "pre-entry-source-return"
    try:
        vm.evaluate("step", (View(body), View(size=capacity, role="output"),
                             View(owner_bytes, role="actual-owner"), View(b"")))
    except Reached:
        reached, route = True, "step/tensor_step/step_impl/entry"
    except NoEntry as skipped:
        route = skipped.route
    return _result(body, owner_bytes, capacity, origin, reached, route, vm, True)


def classify_session_body(body, output_capacity=None):
    """Stricter body-only gate for an original Session without per-frame Owner.

    No fake Owner is supplied. Only frame_valid rejection or short output can
    remove an entry requirement. Every valid envelope requires observed entry,
    including any malformed command or payload within that valid envelope.
    """
    need(type(body) is bytes, "complete original Session body")
    capacity, origin = _capacity(output_capacity)
    vm = VM()
    if capacity < 32:
        reached, route = False, "tensor_step/no_output"
    else:
        status, = vm.evaluate("frame_valid", (View(body),))
        need(status in (0, 100), "entire original frame_valid result")
        reached, route = (status == 0), ("REQUIRE_OBSERVED_ENTRY" if status == 0 else "SKIP_BY_FRAME_VALID")
    return _result(body, None, capacity, origin, reached, route, vm, False)


def prove_source(aggregate, owners, native=None):
    """Bind complete actual inputs to this fixed model; no native is launched."""
    need(type(aggregate) is bytes and len(aggregate) == 9255978 and sha(aggregate) == AGGREGATE_SHA,
         "complete actual 2831 source")
    need(type(owners) is bytes and owners == _BASIS["owners_source"].encode(),
         "complete actual linked dispatcher")
    rows = functions(aggregate)
    matches = list(FUNCTION.finditer(aggregate))
    need(len(rows) == 2831 and aggregate[:matches[0].start()] + b"".join(m[0] for m in matches) == aggregate,
         "entire actual function partition including all untouched functions")
    for name, body in _BASIS["bodies"].items():
        need(rows[name] == body.encode(), "every complete actual evaluated body")
    result = dict(status="PASS_FIXED_SOURCE_ENTRY_DOMAIN_ONLY", aggregate_sha256=AGGREGATE_SHA,
        owners_sha256=OWNERS_SHA, aggregate_functions=2831, evaluated_source_functions=len(_BASIS["bodies"]),
        whole_source_inverse_or_numeric_qualification_transferred=False,
        actual_source_bytes_bound=True, positive_result_requires_actual_hardware_entry=True,
        inferred_host_allocation_success=False, default_session_capacity=SESSION_OUTPUT_CAPACITY,
        basis_sha256=BASIS_SHA)
    if native is not None:
        need(type(native) is bytes and len(native) == 10674176 and sha(native) == IMAGE_SHA,
             "complete fixed actual Session image")
        need(native[:4096] == base64.b64decode(_BASIS["startup"]["actual_prefix_base64"], validate=True),
             "complete actual Session startup page")
        result["complete_native_startup_bytes_bound"] = True
    else:
        result["complete_native_startup_bytes_bound"] = False
    return result
