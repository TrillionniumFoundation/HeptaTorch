"""Real complete-client imports for the existing rank-N I64 comparison route.

Fake native responses are restricted to SOURCE interface tests. No numeric/native
qualification is obtained here; the existing HIA153 implementation is unchanged.
"""
import operator
import struct
import threading
import types
import weakref

OPERATIONS = (("eq", 1, operator.eq, "eq", 1), ("ne", 2, operator.ne, "ne", 2),
              ("lt", 3, operator.lt, "gt", 5), ("le", 4, operator.le, "ge", 6),
              ("gt", 5, operator.gt, "lt", 3), ("ge", 6, operator.ge, "le", 4))
TARGET = "heptatorch/_tensor.py"
FUNCTIONS = "heptatorch/_functional_binary.py"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def session(package):
    class Native:
        closed = False
        def __init__(self):
            self.commands = []
            self.next_handle = (1 << 32) | (1 << 24) | 100
            self.failure = None
            self.bool_handles = set()
            self.bool_payload = b"\0\1"
        def command(self, opcode, *fields):
            self.commands.append((opcode, *fields))
            if self.failure is not None:
                error, self.failure = self.failure, None
                raise error
            if opcode == 153:
                self.next_handle += 1
                self.bool_handles.add(self.next_handle)
                return package.Response(opcode, self.next_handle, b"")
            if opcode == 147 and fields[0:2] == (1, 2) and fields[2] in self.bool_handles:
                handle = fields[2]
                # Actual rank-N metadata parser consumes this synthetic Bool descriptor.
                words = (1, 1, 1, 2, 0, 2, 17, 19, 0, 0, 0, 0, 0, 0, 2, 1)
                return package.Response(opcode, handle, struct.pack("<16Q", *words))
            if opcode == 96 and fields[0] in self.bool_handles and fields[1] in (2, 6):
                return package.Response(opcode, 1, struct.pack("<5Q", 1, 1, 1, 1, 0))
            if opcode == 147 and fields[0:2] == (1, 3) and fields[2] in self.bool_handles:
                return package.Response(opcode, fields[2], self.bool_payload)
            raise ValueError("unexpected SOURCE native command")
    value = package.TensorSession.__new__(package.TensorSession)
    value.native = Native()
    value._gate = threading.RLock()
    value._tensors = weakref.WeakValueDictionary()
    value._grad_nodes = weakref.WeakValueDictionary()
    value._requires_partial_backward = False
    return value


def original_boundary(parent, raw14):
    records = []
    with parent.import_client(raw14, "/source-only-comparison-client14", "hia_comparison_before") as package:
        first = session(package)
        left = first._wrap(package.Response(0, (1 << 32) | (1 << 24) | 1, b""))
        right = first._wrap(package.Response(0, (1 << 32) | (1 << 24) | 2, b""))
        for name, action, operation, reflected, reflected_action in OPERATIONS:
            need(name not in package.__dict__ and name not in package.Tensor.__dict__
                 and "__" + name + "__" not in package.Tensor.__dict__,
                 "actual original comparison entry absent " + name)
            records.append(dict(case=name + "-absent", status="PASS"))
        need(package.Tensor.__hash__ is object.__hash__
             and hash(left) == object.__hash__(left), "actual original identity hash")
        need((left == right) is False and (left != right) is True
             and (left == left) is True and (left != left) is False,
             "actual original Python object equality fallback")
        for name, operation in (("lt", operator.lt), ("le", operator.le),
                                ("gt", operator.gt), ("ge", operator.ge)):
            try:
                operation(left, right)
            except TypeError:
                records.append(dict(case=name + "-original-ordering-unsupported", status="PASS"))
            else:
                raise ValueError("original ordering unexpectedly supported")
        need(first.native.commands == [], "original identity/hash comparison makes no native call")
    return dict(status="PASS_ORIGINAL_COMPARISON_GAP_AND_HASH_SOURCE_ONLY",
                controls=records, controls_count=len(records),
                native_HIA_executed=False, actual_Torch=False)


def exercise(parent, raw14, tag):
    records = []
    with parent.import_client(raw14, "/source-only-comparison-client14", tag) as package:
        for name, action, operation, reflected, reflected_action in OPERATIONS:
            need(name in package.__all__ and callable(getattr(package, name, None))
                 and callable(getattr(package.Tensor, name, None))
                 and callable(getattr(package.Tensor, "__" + name + "__", None)),
                 "all current comparison functions/methods/operators " + name)
        first, second = session(package), session(package)
        metadata = {}
        original_metadata = package.Tensor.metadata
        def operand(owner, slot):
            value = owner._wrap(package.Response(0, (1 << 32) | (1 << 24) | slot, b""))
            metadata[(id(owner), value._handle)] = types.SimpleNamespace(
                dtype=package.int64, requires_grad=False, shape=(2, 3))
            return value
        left, right, foreign = operand(first, 1), operand(first, 2), operand(second, 1)
        def meta(value):
            return metadata[(id(value._session), value._handle)]
        def source_metadata(value):
            key = (id(value._session), value._handle)
            return metadata[key] if key in metadata else original_metadata(value)
        package.Tensor.metadata = source_metadata
        def success(label, call, command):
            first.native.commands.clear()
            result = call()
            need(first.native.commands == [command], "one exact comparison command " + label)
            need(isinstance(result, package.Tensor) and result._session is first
                 and result._rankn is True
                 and result._handle not in (left._handle, right._handle),
                 "fresh rank-N Bool result handle " + label)
            records.append(dict(case=label, kind="route", commands=[list(command)]))
            return result
        def rejection(label, call, error_type, commands=(), exact=None):
            first.native.commands.clear()
            try:
                call()
            except BaseException as error:
                need(type(error) is error_type and (exact is None or error is exact),
                     "exact comparison refusal type and original error identity " + label)
            else:
                raise ValueError("missing comparison refusal " + label)
            need(first.native.commands == list(commands), "refusal command extent " + label)
            records.append(dict(case=label, kind="refusal", error_type=error_type.__name__,
                                commands=[list(command) for command in commands]))
        def observation(label, call, expected):
            first.native.commands.clear()
            result = call()
            need(result is expected and first.native.commands == [],
                 "Python comparison fallback without a native call " + label)
            records.append(dict(case=label, kind="python-fallback", commands=[]))
        for lflag, rflag in ((False, False), (False, True), (True, False), (True, True)):
            left._rankn, right._rankn = lflag, rflag
            meta(left).shape = (1,) * 64 if lflag else ()
            meta(right).shape = (1,) * 5 if rflag else (2, 1, 1, 3)
            label = str(int(lflag)) + str(int(rflag))
            for name, action, operation, reflected, reflected_action in OPERATIONS:
                expected = (153, 1, action, left._handle, right._handle)
                success(name + "-" + label + "-function",
                        lambda name=name: getattr(package, name)(left, right), expected)
                success(name + "-" + label + "-method",
                        lambda name=name: getattr(left, name)(right), expected)
                success(name + "-" + label + "-operator",
                        lambda operation=operation: operation(left, right), expected)
                success(name + "-" + label + "-reflected-order",
                        lambda reflected=reflected: getattr(operator, reflected)(right, left),
                        (153, 1, reflected_action, right._handle, left._handle))
        left._rankn = right._rankn = True
        for name, action, operation, reflected, reflected_action in OPERATIONS:
            function = getattr(package, name)
            expected = (153, 1, action, left._handle, right._handle)
            success(name + "-same-handle", lambda: function(left, left),
                    (153, 1, action, left._handle, left._handle))
            rejection(name + "-foreign-session", lambda: function(left, foreign), ValueError)
            for side, value in (("left", left), ("right", right)):
                for dtype in (package.float32, package.float64, package.bool,
                              package.complex64, package.complex128):
                    meta(value).dtype = dtype
                    rejection(name + "-" + side + "-dtype-" + dtype.name,
                              lambda: function(left, right), NotImplementedError)
                meta(value).dtype = package.int64
                meta(value).requires_grad = True
                rejection(name + "-" + side + "-tracked", lambda: function(left, right),
                          NotImplementedError)
                meta(value).requires_grad = False
                value._released = True
                rejection(name + "-" + side + "-released", lambda: function(left, right),
                          package.ProtocolError)
                value._released = False
            first.native.closed = True
            rejection(name + "-closed-session", lambda: function(left, right), package.ProtocolError)
            first.native.closed = False
            rejection(name + "-non-tensor-input", lambda: function(1, right), TypeError)
            rejection(name + "-out-not-exposed", lambda: function(left, right, out=left), TypeError)
            for number, scalar in enumerate((0, -1, True, 1.5, complex(1, 2), None)):
                rejection(name + "-function-scalar-" + str(number),
                          lambda: function(left, scalar), TypeError)
                rejection(name + "-method-scalar-" + str(number),
                          lambda: getattr(left, name)(scalar), TypeError)
                observation(name + "-dunder-not-implemented-" + str(number),
                            lambda: getattr(left, "__" + name + "__")(scalar), NotImplemented)
                if name in ("eq", "ne"):
                    observation(name + "-Python-scalar-" + str(number),
                                lambda: operation(left, scalar), name == "ne")
                    observation(name + "-Python-reverse-scalar-" + str(number),
                                lambda: operation(scalar, left), name == "ne")
                else:
                    rejection(name + "-Python-scalar-" + str(number),
                              lambda: operation(left, scalar), TypeError)
                    rejection(name + "-Python-reverse-scalar-" + str(number),
                              lambda: operation(scalar, left), TypeError)
            for status in (1, 2, 3, 7, 9):
                error = package.NativeError(status)
                first.native.failure = error
                rejection(name + "-native-error-" + str(status),
                          lambda: function(left, right), package.NativeError, (expected,), error)
                success(name + "-after-native-error-" + str(status),
                        lambda: function(left, right), expected)
            sentinel = object()
            other_class = type("OtherComparisonOperand", (), {
                "__" + reflected + "__": lambda self, value: sentinel})
            observation(name + "-actual-reflected-NotImplemented-dispatch",
                        lambda: operation(left, other_class()), sentinel)

        # Exercise hash(), dictionaries, sets and weak references with real Tensor
        # objects. Do this before the class-attribute check so a deleted hash
        # declaration fails through Python's actual unhashable-type behavior.
        first.native.commands.clear()
        original_hash = object.__hash__(left)
        actual_hash = hash(left)
        need(actual_hash == original_hash and package.Tensor.__hash__ is object.__hash__,
             "existing actual object identity hash retained")
        lookup = {left: "same-object"}
        need(lookup[left] == "same-object" and left in {left}
             and weakref.ref(left)() is left and first._tensors[left._handle] is left,
             "same-object hash containers and integer-keyed weak registry")
        left._released = True
        need(hash(left) == original_hash, "released Tensor retains original identity hash")
        left._released = False
        first.native.closed = True
        need(hash(left) == original_hash, "closed session does not change identity hash")
        first.native.closed = False
        need(first.native.commands == [], "identity hashing makes no native or metadata call")
        records.append(dict(case="existing-object-hash-and-same-object-containers",
                            kind="identity-hash", commands=[],
                            general_value_container_equivalence_claimed=False))

        # The output still uses the unchanged actual Bool metadata and values
        # readers. Values here are synthetic native replies, never a numeric oracle.
        for name, action, operation, reflected, reflected_action in OPERATIONS:
            value = success(name + "-Bool-readback-route",
                            lambda name=name: getattr(package, name)(left, right),
                            (153, 1, action, left._handle, right._handle))
            first.native.commands.clear()
            parsed = value.metadata()
            need(parsed.dtype is package.bool and parsed.dtype.itemsize == 1
                 and parsed.shape == (2,) and parsed.strides == (1,)
                 and parsed.numel == 2 and parsed.storage_offset_bytes == 0
                 and parsed.storage_bytes == 2 and parsed.requires_grad is False,
                 "unchanged actual rank-N Bool metadata parser")
            need(value.to_bytes() == b"\0\1" and value.tolist() == [False, True],
                 "unchanged actual Bool logical bytes and public list reader")
            allowed = {(147, 1, 2, value._handle), (96, value._handle, 6),
                       (147, 1, 3, value._handle)}
            need(set(first.native.commands) <= allowed and len(first.native.commands) == 8,
                 "complete Bool metadata/bytes/list native read sequence")
            records.append(dict(case=name + "-Bool-complete-readback", kind="Bool-readback",
                                commands=[list(command) for command in first.native.commands],
                                logical_hex="0001", synthetic_SOURCE_reply=True))
        need(len({row["case"] for row in records}) == len(records), "unique complete comparison controls")
    return dict(status="PASS_I64_COMPARISON_PUBLIC_ROUTE_SOURCE_CONTROLS",
                controls=records, all_controls=len(records),
                successful_routes=sum(row["kind"] == "route" for row in records),
                refusals=sum(row["kind"] == "refusal" for row in records),
                Python_fallbacks=sum(row["kind"] == "python-fallback" for row in records),
                Bool_readbacks=sum(row["kind"] == "Bool-readback" for row in records),
                identity_hash_controls=sum(row["kind"] == "identity-hash" for row in records),
                fake_transport_used_only_for_SOURCE=True,
                actual_HIA_execution=False, actual_Torch=False,
                current_comparison_numeric_qualification=False)


def verify(parent, arithmetic, before14, after14, delta):
    need(type(before14) is dict and type(after14) is dict
         and set(before14) == set(after14) == set(parent.AFTER) and len(before14) == 14,
         "complete fixed parent and current fourteen-file client")
    need(set(delta["before"]) == set(delta["after"]) == set(before14),
         "complete delta identity domains")
    for name in before14:
        need(parent.identity(before14[name]) == delta["before"][name]
             and parent.identity(after14[name]) == delta["after"][name],
             "whole original/current client identity " + name)
        compile(before14[name], name, "exec", dont_inherit=True, optimize=0)
        compile(after14[name], name, "exec", dont_inherit=True, optimize=0)
    before_bodies, after_bodies = parent.existing_bodies(before14), parent.existing_bodies(after14)
    need(all(after_bodies.get(key) == value for key, value in before_bodies.items()),
         "every original complete callable and property accessor remains unchanged")
    expected_added = {(FUNCTIONS, name) for name, *_ in OPERATIONS}
    expected_added.update((TARGET, "Tensor", name, ()) for name, *_ in OPERATIONS)
    expected_added.update((TARGET, "Tensor", "__" + name + "__", ()) for name, *_ in OPERATIONS)
    need(set(after_bodies) - set(before_bodies) == expected_added and len(expected_added) == 18,
         "exactly eighteen added comparison callables")
    legacy_before = parent.exercise_routes(before14, "hia_comparison_old_eight")
    legacy_after = parent.exercise_routes(after14, "hia_comparison_new_eight")
    need(legacy_before == legacy_after and legacy_after["all_controls"] == 396
         and legacy_after["successful_route_controls"] == 70,
         "all396 existing eight-operation controls unchanged")
    arithmetic_before = arithmetic.exercise(parent, before14, "hia_comparison_old_arithmetic", repaired=True)
    arithmetic_after = arithmetic.exercise(parent, after14, "hia_comparison_new_arithmetic", repaired=True)
    need(arithmetic_before == arithmetic_after and arithmetic_after["controls"] == 101,
         "all101 published rank-N arithmetic controls unchanged")
    original = original_boundary(parent, before14)
    candidate = exercise(parent, after14, "hia_comparison_candidate")
    need(candidate["all_controls"] == 469 and candidate["successful_routes"] == 138
         and candidate["refusals"] == 258 and candidate["Python_fallbacks"] == 66
         and candidate["Bool_readbacks"] == 6 and candidate["identity_hash_controls"] == 1,
         "complete deterministic comparison SOURCE populations")
    mutations = (
        ("wrong-public-opcode", FUNCTIONS,
         "return input._i64_binary(153, 1, other)",
         "return input._i64_binary(150, 1, other)", ValueError),
        ("wrong-ne-action", FUNCTIONS,
         "return input._i64_binary(153, 2, other)",
         "return input._i64_binary(153, 1, other)", ValueError),
        ("wrong-ordering-orientation", TARGET,
         "return self._i64_binary(153, 3, other)",
         "return self._i64_binary(153, 3, other, True)", ValueError),
        ("comparison-collapsed-to-Python-bool", TARGET,
         "return self._i64_binary(153, 1, other)",
         "return bool(self._i64_binary(153, 1, other))", ValueError),
        ("left-dtype-guard-removed", TARGET,
         "if (left_meta.dtype is not int64 or right_meta.dtype is not int64",
         "if (False or right_meta.dtype is not int64", ValueError),
        ("left-grad-guard-removed", TARGET,
         "or left_meta.requires_grad or right_meta.requires_grad",
         "or False or right_meta.requires_grad", ValueError),
        ("wrong-protocol-version", TARGET,
         "row = self._session.native.command(opcode, 1, operation, left, right)",
         "row = self._session.native.command(opcode, 0, operation, left, right)", ValueError),
        ("wrong-result-rank-domain", TARGET,
         "row = self._session.native.command(opcode, 1, operation, left, right)\n            return self._session._wrap(row, rankn=True)",
         "row = self._session.native.command(opcode, 1, operation, left, right)\n            return self._session._wrap(row, rankn=False)", ValueError),
        ("implicit-unhashable-equality", TARGET,
         "    __hash__ = object.__hash__\n",
         "", TypeError),
        ("missing-ge-export", "heptatorch/__init__.py",
         '__all__ += ["eq", "ne", "lt", "le", "gt", "ge"]',
         '__all__ += ["eq", "ne", "lt", "le", "gt"]', ValueError),
    )
    rejected = []
    for number, (label, path, old, new, error_type) in enumerate(mutations):
        old, new = old.encode(), new.encode()
        need(after14[path].count(old) == 1, "one exact comparison mutation site " + label)
        mutant = dict(after14)
        mutant[path] = mutant[path].replace(old, new, 1)
        compile(mutant[path], path, "exec", dont_inherit=True, optimize=0)
        try:
            exercise(parent, mutant, "hia_comparison_mutation_" + str(number))
        except BaseException as error:
            need(type(error) is error_type and str(error), "exact actual mutation rejection " + label)
            if label == "implicit-unhashable-equality":
                need("unhashable type: 'Tensor'" in str(error),
                     "hash mutation actually reached Python hash(Tensor), not only AST inspection")
            rejected.append(dict(case=label, error_type=type(error).__name__, message=str(error)))
        else:
            raise ValueError("comparison source mutation escaped: " + label)
    return dict(schema="heptatorch.i64-rankn-comparison-client.source-controls.v1",
                status="PASS_COMPLETE_I64_COMPARISON_CLIENT_SOURCE_ONLY",
                complete_original_callable_count=len(before_bodies),
                all_original_callables_unchanged=True, added_complete_callables=18,
                six_functions_six_methods_six_operators=True,
                explicit_original_object_identity_hash_preserved=True,
                existing_Tensor_bool_complete_body_unchanged=True,
                complete_original_eight_operation_SOURCE=legacy_after,
                complete_original_rankn_arithmetic_SOURCE=arithmetic_after,
                actual_original_comparison_boundary=original,
                current_comparison_SOURCE=candidate,
                rejected_mutations=rejected, all10_mutations_rejected=len(rejected) == 10,
                all14_original_and_candidate_modules_compiled=True,
                current_native_comparison_qualification=False,
                actual_HIA_execution=False, actual_Torch=False,
                exact_Torch_error_text_qualified=False,
                scalar_mixed_dtype_autograd_out_qualified=False,
                full_PyTorch_qualification=False)
