"""Complete public scalar-to-HIA packet routing controls; no numerical substitute."""
import operator
import struct
import threading
import types
import weakref

TARGET = "heptatorch/_tensor.py"
OPERATIONS = (("add", 1, operator.add), ("sub", 2, operator.sub), ("mul", 3, operator.mul))
VALUES = (-(1 << 63), -17, -1, 0, 1, 17, (1 << 63) - 1)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def expected_packet(action, scalar, reverse, rankn, handle):
    """Independent full three-record wire construction; contains no output math."""
    ref = 0xFE000001
    left, right = (ref, handle) if reverse else (handle, ref)
    arithmetic = (150, 1, action, left, right, 0, 0, 0) if rankn else (
        103, action, left, right, 0, 0, 0, 0)
    return (b"HTORCH03" + struct.pack("<3Q", 3, 296, 0)
            + struct.pack("<8Q", 97, 2, 224, 0, 0, 0, 0, 0)
            + struct.pack("<8Q", *arithmetic)
            + struct.pack("<8Q", 41, ref, 0, 0, 0, 0, 0, 0)
            + struct.pack("<8Q", 0, 0, 0, 0, 0, 0, 288, 8)
            + struct.pack("<q", scalar))


def exercise(parent, raw14, tag, *, enabled):
    records = []
    with parent.import_client(raw14, "/source-only-i64-scalar-client14", tag) as package:
        metadata = {}
        class Native:
            closed = False
            def __init__(self):
                self.packets = []
                self.failure = None
                self.next_handle = (1 << 32) | (1 << 24) | 100
            def request(self, commands):
                packet = package.encode_packet(commands)
                self.packets.append(packet)
                if self.failure is not None:
                    error, self.failure = self.failure, None
                    raise error
                self.next_handle += 2
                return [package.Response(97, self.next_handle - 1, b""),
                        package.Response(commands[1][0], self.next_handle, b""),
                        package.Response(41, 0, b"")]
        owner = package.TensorSession.__new__(package.TensorSession)
        owner.native = Native()
        owner._gate = threading.RLock()
        owner._tensors = weakref.WeakValueDictionary()
        owner._grad_nodes = weakref.WeakValueDictionary()
        owner._requires_partial_backward = False
        handle = (1 << 32) | (1 << 24) | 1
        left = owner._wrap(package.Response(0, handle, b""))
        metadata[handle] = types.SimpleNamespace(dtype=package.int64, requires_grad=False, shape=(2, 3))
        package.Tensor.metadata = lambda value: metadata[value._handle]
        meta = metadata[handle]
        def success(label, call, packet, rankn):
            owner.native.packets.clear()
            result = call()
            need(owner.native.packets == [packet], "entire one-frame literal/arithmetic/release packet " + label)
            need(isinstance(result, package.Tensor) and result._session is owner
                 and result._rankn is rankn and result._handle != handle,
                 "native result handle and rank-N routing flag " + label)
            records.append(dict(case=label, kind="route", packet_hex=packet.hex(), rankn=rankn))
        def rejection(label, call, error_type, packets=(), exact=None):
            owner.native.packets.clear()
            try:
                call()
            except BaseException as error:
                need(type(error) is error_type and (exact is None or error is exact),
                     "source refusal class and preserved native error " + label)
            else:
                raise ValueError("missing source refusal " + label)
            need(owner.native.packets == list(packets), "exact failed atomic request extent " + label)
            records.append(dict(case=label, kind="refusal", error_type=error_type.__name__,
                                packet_hex=[packet.hex() for packet in packets]))
        for flag in (False, True):
            left._rankn = flag
            meta.shape = (2, 1, 1, 1, 3) if flag else (2, 3)
            for name, action, operation in OPERATIONS:
                for scalar in VALUES:
                    calls = (
                        ("function", False, lambda name=name, scalar=scalar: getattr(package, name)(left, scalar)),
                        ("method", False, lambda name=name, scalar=scalar: getattr(left, name)(scalar)),
                        ("operator", False, lambda operation=operation, scalar=scalar: operation(left, scalar)),
                        ("reflected", True, lambda operation=operation, scalar=scalar: operation(scalar, left)),
                    )
                    for form, reverse, call in calls:
                        label = name + "-" + str(int(flag)) + "-" + str(scalar) + "-" + form
                        if flag and not enabled:
                            rejection(label, call, NotImplementedError)
                        else:
                            success(label, call, expected_packet(action, scalar, reverse, flag, handle), flag)
        left._rankn = True
        meta.shape = (2, 3)
        for name, action, operation in OPERATIONS:
            for reverse in (False, True):
                call = (lambda operation=operation: operation(-3, left)) if reverse else (
                    lambda operation=operation: operation(left, -3))
                label = name + "-rankn-flag-low-rank-shape-" + str(reverse)
                if enabled:
                    success(label, call, expected_packet(action, -3, reverse, True, handle), True)
                else:
                    rejection(label, call, NotImplementedError)
        for flag in (False, True):
            left._rankn = flag
            meta.shape = (2, 1, 1, 1, 3) if flag else (2, 3)
            overflow = NotImplementedError if flag and not enabled else OverflowError
            bad = (("bool-false", False, NotImplementedError),
                   ("bool-true", True, NotImplementedError),
                   ("below-min", -(1 << 63) - 1, overflow),
                   ("above-max", 1 << 63, overflow),
                   ("float", 2.5, TypeError),
                   ("complex", 1 + 2j, NotImplementedError),
                   ("text", "2", TypeError), ("none", None, TypeError))
            for name, action, operation in OPERATIONS:
                for label, scalar, kind in bad:
                    rejection(name + "-" + str(flag) + "-reject-" + label,
                              lambda operation=operation, scalar=scalar: operation(left, scalar), kind)
        left._rankn = True
        meta.shape = (2, 1, 1, 1, 3)
        for name, action, operation in OPERATIONS:
            call = lambda operation=operation: operation(left, 2)
            left._released = True
            rejection(name + "-released", call, package.ProtocolError)
            left._released = False
            owner.native.closed = True
            rejection(name + "-closed", call, package.ProtocolError)
            owner.native.closed = False
        for name in ("add", "sub"):
            rejection(name + "-nondefault-alpha-unchanged",
                      lambda name=name: getattr(package, name)(left, 2, alpha=2), NotImplementedError)
        for flag in (False, True):
            if flag and not enabled:
                continue
            left._rankn = flag
            meta.shape = (2, 1, 1, 1, 3) if flag else (2, 3)
            for name, action, operation in OPERATIONS:
                packet = expected_packet(action, -7, False, flag, handle)
                for status in (1, 2, 3, 5, 7, 9):
                    error = package.NativeError(status)
                    owner.native.failure = error
                    label = name + "-" + str(flag) + "-native-status-" + str(status)
                    call = lambda operation=operation: operation(left, -7)
                    rejection(label, call, package.NativeError, (packet,), error)
                    success(label + "-recovery", call, packet, flag)
        need(len(records) == (302 if enabled else 266)
             and len({row["case"] for row in records}) == len(records), "complete distinct scalar population")
    return dict(status="PASS_COMPLETE_SCALAR_WIRE_SOURCE_ONLY", enabled=enabled,
                cases=records, controls=len(records), actual_HIA=False, actual_Torch=False,
                fake_transport_only_for_SOURCE=True, complete_actual_input_encoder_used=True,
                mathematical_Tensor_output_computed_in_Python=False)


def verify(parent, original_rankn, tensor_controls, before14, after14, delta):
    need(set(before14) == set(after14) == set(parent.AFTER), "exact complete fourteen modules")
    need({name: parent.identity(raw) for name, raw in before14.items()} == delta["before"]
         and {name: parent.identity(raw) for name, raw in after14.items()} == delta["after"],
         "all complete original and final client identities")
    for name in before14:
        compile(before14[name], name, "exec", dont_inherit=True, optimize=0)
        compile(after14[name], name, "exec", dont_inherit=True, optimize=0)
        if name != TARGET:
            need(before14[name] == after14[name], "whole unchanged source " + name)
    original_ast, candidate_ast = parent.existing_bodies(before14), parent.existing_bodies(after14)
    changed = [key for key in original_ast if original_ast[key] != candidate_ast.get(key)]
    need(set(original_ast) == set(candidate_ast) and changed == [(TARGET, "Tensor", "_binary", ())],
         "only the existing complete Tensor._binary changes")
    legacy_before = parent.exercise_routes(before14, "hia_scalar_eight_before")
    legacy_after = parent.exercise_routes(after14, "hia_scalar_eight_after")
    need(legacy_before == legacy_after and legacy_before["all_controls"] == 396,
         "all396 original eight-operation routes remain identical")
    original = original_rankn.exercise(parent, before14, "hia_scalar_prior101", repaired=True)
    need(original["controls"] == 101, "entire prior101 SOURCE population retained on its original client")
    pair_before = tensor_controls.exercise(parent, before14, "hia_scalar_pair_before95", repaired=True)
    pair_after = tensor_controls.exercise(parent, after14, "hia_scalar_pair_after95", repaired=True)
    need(pair_before == pair_after and pair_before["controls"] == 95,
         "all95 unaffected tensor/tensor and nondefault-alpha controls identical")
    baseline = exercise(parent, before14, "hia_scalar_original", enabled=False)
    candidate = exercise(parent, after14, "hia_scalar_candidate", enabled=True)
    mutations = (
        ("wrong-opcode", b"opcode = 150 if self._rankn else 103",
         b"opcode = 149 if self._rankn else 103"),
        ("wrong-version", b"(150, 1, operation, left, right) if opcode == 150",
         b"(150, 2, operation, left, right) if opcode == 150"),
        ("missing-version", b"(150, 1, operation, left, right) if opcode == 150",
         b"(150, operation, left, right) if opcode == 150"),
        ("wrong-action", b"(150, 1, operation, left, right) if opcode == 150",
         b"(150, 1, 1, left, right) if opcode == 150"),
        ("wrong-result-domain", b"return self._session._wrap(rows[1], rankn=opcode == 150)",
         b"return self._session._wrap(rows[1], rankn=False)"),
        ("release-omitted", b"request([literal, binary, (41, reference(1))])",
         b"request([literal, binary])"),
        ("output-released", b"request([literal, binary, (41, reference(1))])",
         b"request([literal, binary, (41, reference(2))])"),
        ("wrong-literal-extent", b"_literal(raw, (), dtype, 0, command_count=3)",
         b"_literal(raw, (), dtype, 0, command_count=2)"),
        ("reversed-input-ignored",
         b"left, right = (reference(1), handle) if reverse else (handle, reference(1))",
         b"left, right = (handle, reference(1))"),
        ("boolean-admitted",
         b'if isinstance(other, bool):\n                    raise NotImplementedError("int64 scalar arithmetic excludes Boolean scalars")',
         b'if False:\n                    raise NotImplementedError("int64 scalar arithmetic excludes Boolean scalars")'),
    )
    rejected = []
    for number, (label, old, new) in enumerate(mutations):
        need(after14[TARGET].count(old) == 1, "unique targeted complete scalar mutation " + label)
        mutant = dict(after14)
        mutant[TARGET] = after14[TARGET].replace(old, new, 1)
        compile(mutant[TARGET], TARGET, "exec", dont_inherit=True, optimize=0)
        try:
            exercise(parent, mutant, "hia_scalar_mutant_" + str(number), enabled=True)
        except ValueError as error:
            need(str(error), "observed targeted SOURCE failure")
            rejected.append(dict(case=label, error=str(error)))
        else:
            raise ValueError("scalar SOURCE mutation escaped: " + label)
    return dict(schema="heptatorch.i64-rankn-scalar-client.source-controls.v1",
                status="PASS_COMPLETE_RANKN_I64_SCALAR_SOURCE_ONLY",
                all13_other_files_identical=True, changed_callable=list(changed[0]),
                legacy_eight_routes=legacy_after, original_rankn101=original,
                unaffected_tensor_routes95=pair_after, original_scalar=baseline, candidate_scalar=candidate,
                rejected_mutations=rejected, all10_mutations_rejected=len(rejected) == 10,
                deliberately_expanded_prior_scalar_refusals=6,
                actual_HIA=False, actual_Torch=False, native_numeric_qualification=False)
