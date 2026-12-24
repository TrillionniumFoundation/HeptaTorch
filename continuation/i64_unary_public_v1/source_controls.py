"""Whole-client SOURCE routing checks for the existing I64 unary HIA commands.

Fake transport is used only to observe Python dispatch. No HIA or Torch
numerical result is produced or qualified by this module.
"""
import operator
import struct
import threading
import types
import weakref

TARGET = "heptatorch/_tensor.py"
FUNCTIONS = "heptatorch/_functional_ops.py"
INITIALIZER = "heptatorch/__init__.py"
LEGACY_ROUTES = (
    ("neg-function", "neg", 1), ("neg-method", "neg", 1), ("neg-operator", "neg", 1),
    ("abs-function", "abs", 2), ("absolute-function", "absolute", 2),
    ("abs-method", "abs", 2), ("absolute-method", "absolute", 2), ("abs-operator", "abs", 2),
)
NEW_ROUTES = (
    ("sign-function", "sign", 3), ("sign-method", "sign", 3),
    ("bitwise-not-function", "bitwise_not", 4), ("bitwise-not-method", "bitwise_not", 4),
    ("invert-operator", "bitwise_not", 4),
)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def exercise(parent, raw14, tag, *, candidate):
    records = []
    with parent.import_client(raw14, "/source-only-unary-client14", tag) as package:
        metadata, metadata_reads = {}, []
        class Native:
            closed = False
            def __init__(self):
                self.commands = []
                self.next_handle = (1 << 32) | (1 << 24) | 100
                self.failure = None
            def command(self, opcode, *fields):
                self.commands.append((opcode, *fields))
                if self.failure is not None:
                    error, self.failure = self.failure, None
                    raise error
                self.next_handle += 1
                return package.Response(opcode, self.next_handle, b"")
        session = package.TensorSession.__new__(package.TensorSession)
        session.native = Native()
        session._gate = threading.RLock()
        session._tensors = weakref.WeakValueDictionary()
        session._grad_nodes = weakref.WeakValueDictionary()
        session._requires_partial_backward = False
        operand = session._wrap(package.Response(0, (1 << 32) | (1 << 24) | 1, b""))
        metadata[operand._handle] = types.SimpleNamespace(
            dtype=package.int64, requires_grad=False, shape=(2, 1, 1, 1, 3))
        metadata_failure = [None]
        promote_rankn = [False]
        def read_metadata(value):
            value._session._handle(value)
            metadata_reads.append(value._handle)
            if metadata_failure[0] is not None:
                raise metadata_failure[0]
            if promote_rankn[0]:
                value._rankn = True
            return metadata[value._handle]
        package.Tensor.metadata = read_metadata
        def call_for(label, method):
            if label.endswith("-function"):
                return lambda: getattr(package, method)(operand)
            if label == "neg-operator":
                return lambda: operator.neg(operand)
            if label == "abs-operator":
                return lambda: operator.abs(operand)
            if label == "invert-operator":
                return lambda: operator.invert(operand)
            return lambda: getattr(operand, method)()
        def success(label, call, command, rankn, reads=None):
            session.native.commands.clear()
            metadata_reads.clear()
            result = call()
            need(session.native.commands == [command], "one exact native route " + label)
            need(isinstance(result, package.Tensor) and result._session is session
                 and result._rankn is rankn and result._handle != operand._handle,
                 "independent native result handle and route flag " + label)
            if reads is not None:
                need(len(metadata_reads) == reads, "exact metadata selection reads " + label)
            records.append(dict(case=label, kind="route", commands=[list(command)],
                                rankn=rankn, metadata_reads=len(metadata_reads)))
        def rejection(label, call, kind, commands=(), exact=None):
            session.native.commands.clear()
            metadata_reads.clear()
            try:
                call()
            except BaseException as error:
                need(type(error) is kind and (exact is None or error is exact),
                     "original refusal type and object " + label)
            else:
                raise ValueError("missing SOURCE refusal " + label)
            need(session.native.commands == list(commands), "refusal target command extent " + label)
            records.append(dict(case=label, kind="refusal", error_type=kind.__name__,
                                commands=[list(row) for row in commands]))
        # Every old low-rank floating, complex, AD and I64 route keeps its exact
        # command. The old _unary implementation itself is never changed.
        dtypes = (package.float32, package.float64, package.int64, package.bool,
                  package.complex64, package.complex128)
        for dtype in dtypes:
            grad_flags = (False,) if dtype in (package.int64, package.bool) else (False, True)
            for grad in grad_flags:
                metadata[operand._handle].dtype = dtype
                metadata[operand._handle].requires_grad = grad
                for flag in (False, True):
                    operand._rankn = flag
                    for label, method, action in LEGACY_ROUTES:
                        changed = candidate and flag and dtype is package.int64
                        operation = (60123 if dtype in (package.complex64, package.complex128)
                                     else 6) if action == 1 else 26
                        command = ((157, 1, action, operand._handle) if changed
                                   else (3, operation, operand._handle))
                        if action == 1:
                            reads = 2 if changed else 1
                        else:
                            reads = (2 if changed else int(flag)) if candidate else 0
                        full_label = ("legacy-" + dtype.name + "-" + str(int(grad)) + "-"
                                      + str(int(flag)) + "-" + label)
                        success(full_label, call_for(label, method), command, changed, reads)
        need(len(records) == 160, "all160 complete legacy unary dispatch observations")
        if not candidate:
            for owner, name in ((package, "sign"), (package, "bitwise_not"),
                                (package.Tensor, "sign"), (package.Tensor, "bitwise_not"),
                                (package.Tensor, "__invert__"), (package.Tensor, "_i64_unary")):
                need(not hasattr(owner, name), "original missing unary public entry")
                records.append(dict(case="absent-" + ("module" if owner is package else "Tensor")
                                    + "-" + name, kind="original-absence"))
            need(len(records) == 166, "all166 original SOURCE observations")
            return dict(status="PASS_ORIGINAL_UNARY_ROUTING_SOURCE_ONLY", controls=len(records),
                        cases=records, fake_transport_only_for_SOURCE=True,
                        actual_HIA_execution=False, actual_Torch=False)
        for name in ("sign", "bitwise_not"):
            need(name in package.__all__ and callable(getattr(package, name, None))
                 and callable(getattr(package.Tensor, name, None)), "new complete public export " + name)
        meta = metadata[operand._handle]
        meta.dtype, meta.requires_grad = package.int64, False
        all_routes = LEGACY_ROUTES + NEW_ROUTES
        for flag in (False, True):
            operand._rankn = flag
            for label, method, action in all_routes:
                use_rankn = flag or action in (3, 4)
                command = ((157, 1, action, operand._handle) if use_rankn else
                           (3, 6 if action == 1 else 26, operand._handle))
                success("i64-" + str(int(flag)) + "-" + label, call_for(label, method), command, use_rankn)
        for dtype in (package.float32, package.float64, package.bool,
                      package.complex64, package.complex128):
            meta.dtype = dtype
            for flag in (False, True):
                operand._rankn = flag
                for label, method, action in NEW_ROUTES:
                    rejection("new-dtype-" + dtype.name + "-" + str(int(flag)) + "-" + label,
                              call_for(label, method), NotImplementedError)
        meta.dtype, meta.requires_grad = package.int64, True
        operand._rankn = True
        for label, method, action in all_routes:
            rejection("i64-tracked-" + label, call_for(label, method), NotImplementedError)
        meta.requires_grad = False
        for state in ("released", "closed"):
            if state == "released":
                operand._released = True
            else:
                session.native.closed = True
            for label, method, action in all_routes:
                rejection(state + "-" + label, call_for(label, method), package.ProtocolError)
            operand._released = False
            session.native.closed = False
        for name in ("neg", "abs", "absolute", "sign", "bitwise_not"):
            for number, value in enumerate((None, 1, [])):
                rejection(name + "-non-Tensor-" + str(number),
                          lambda name=name, value=value: getattr(package, name)(value), TypeError)
            rejection(name + "-out-not-exposed",
                      lambda name=name: getattr(package, name)(operand, out=operand), TypeError)
            rejection(name + "-method-extra-argument",
                      lambda name=name: getattr(operand, name)(operand), TypeError)
        representatives = (("neg", 1), ("abs", 2), ("sign", 3), ("bitwise_not", 4))
        for method, action in representatives:
            call = lambda method=method: getattr(operand, method)()
            command = (157, 1, action, operand._handle)
            for status in (1, 2, 3, 6, 7, 64115):
                error = package.NativeError(status)
                session.native.failure = error
                rejection(method + "-native-error-" + str(status), call, package.NativeError,
                          (command,), error)
                success(method + "-after-error-" + str(status), call, command, True)
            for number, error in enumerate((package.ProtocolError("fixed SOURCE metadata refusal"),
                                            package.NativeError(7))):
                metadata_failure[0] = error
                rejection(method + "-metadata-error-" + str(number), call, type(error), (), error)
                metadata_failure[0] = None
        for action in (1, 2, 3, 4):
            command = (157, 1, action, operand._handle)
            body = package.encode_packet([command])
            need(type(body) is bytes and len(body) == 96 and body[:8] == b"HTORCH03"
                 and struct.unpack("<3Q", body[8:32]) == (1, 96, 0)
                 and struct.unpack("<8Q", body[32:]) == command + (0, 0, 0, 0),
                 "actual retained encoder packs opcode157 v1 action and reserved words")
            records.append(dict(case="encoder-" + str(action), kind="original-encoder",
                                request_hex=body.hex(), command=list(command)))
        operand._rankn = False
        promote_rankn[0] = True
        success("neg-metadata-discovers-rankn", lambda: -operand,
                (157, 1, 1, operand._handle), True, 2)
        promote_rankn[0] = False
        need(len(records) == 361, "all361 candidate SOURCE observations")
        need(len({row["case"] for row in records}) == len(records), "unique complete unary controls")
        return dict(status="PASS_CURRENT_UNARY_ROUTING_SOURCE_ONLY", controls=len(records),
                    cases=records, fake_transport_only_for_SOURCE=True,
                    actual_HIA_execution=False, actual_Torch=False)


def verify(parent, arithmetic, before14, after14, plan):
    need(type(before14) is dict and type(after14) is dict
         and set(before14) == set(after14) == set(plan["before"]) == set(plan["after"])
         and len(before14) == 14, "entire fixed before/after client14")
    for name in before14:
        need(parent.identity(before14[name]) == plan["before"][name]
             and parent.identity(after14[name]) == plan["after"][name],
             "complete client identities " + name)
        compile(before14[name], name, "exec", dont_inherit=True, optimize=0)
        compile(after14[name], name, "exec", dont_inherit=True, optimize=0)
    changed_files = {name for name in before14 if before14[name] != after14[name]}
    need(changed_files == {TARGET, FUNCTIONS, INITIALIZER}, "exact three changed client files")
    count = 0
    for row in plan["files"]:
        name, current = row["path"], before14[row["path"]]
        for edit in row["literal_edits"]:
            old, new = edit["before"].encode(), edit["after"].encode()
            need(current.count(old) == 1, "one complete original literal")
            current = current.replace(old, new, 1)
            count += 1
        need(current == after14[name], "entire forward changed source")
        for edit in reversed(row["literal_edits"]):
            old, new = edit["before"].encode(), edit["after"].encode()
            need(current.count(new) == 1, "one complete inverse literal")
            current = current.replace(new, old, 1)
        need(current == before14[name], "entire original source inverse")
    need(count == 6, "exact six complete client literal groups")
    before_ast, after_ast = parent.existing_bodies(before14), parent.existing_bodies(after14)
    changed = {key for key in before_ast if before_ast[key] != after_ast.get(key)}
    need(changed == {(TARGET, "Tensor", "__neg__", ()), (TARGET, "Tensor", "abs", ())},
         "only exact existing neg/abs methods changed")
    added = set(after_ast) - set(before_ast)
    need(added == {(TARGET, "Tensor", "_i64_unary", ()), (TARGET, "Tensor", "sign", ()),
                   (TARGET, "Tensor", "bitwise_not", ()), (TARGET, "Tensor", "__invert__", ()),
                   (FUNCTIONS, "sign"), (FUNCTIONS, "bitwise_not")}
         and not (set(before_ast) - set(after_ast)), "exact six added and no removed complete callables")
    legacy_before = parent.exercise_routes(before14, "hia_unary_original_eight")
    legacy_after = parent.exercise_routes(after14, "hia_unary_candidate_eight")
    need(legacy_before == legacy_after and legacy_before["all_controls"] == 396,
         "all396 original public binary controls exactly unchanged")
    arithmetic_before = arithmetic.exercise(parent, before14, "hia_unary_original_arithmetic", repaired=True)
    arithmetic_after = arithmetic.exercise(parent, after14, "hia_unary_candidate_arithmetic", repaired=True)
    need(arithmetic_before == arithmetic_after and arithmetic_before["controls"] == 101,
         "all101 current rank-N arithmetic controls exactly unchanged")
    original = exercise(parent, before14, "hia_unary_original_unary", candidate=False)
    current = exercise(parent, after14, "hia_unary_candidate_unary", candidate=True)
    original_low = [row for row in original["cases"][:160] if row["case"].split("-")[3] == "0"]
    current_low = [row for row in current["cases"][:160] if row["case"].split("-")[3] == "0"]
    need(len(original_low) == len(current_low) == 80 and original_low == current_low,
         "all80 low-rank float/complex/AD/I64 calls including exact metadata reads remain identical")
    mutations = [
        ("opcode", TARGET, b"native.command(157, 1, operation, handle)", b"native.command(156, 1, operation, handle)"),
        ("version", TARGET, b"native.command(157, 1, operation, handle)", b"native.command(157, 0, operation, handle)"),
        ("action-forwarding", TARGET, b"native.command(157, 1, operation, handle)", b"native.command(157, 1, 1, handle)"),
        ("input-handle", TARGET, b"native.command(157, 1, operation, handle)", b"native.command(157, 1, operation, handle + 1)"),
        ("result-domain", TARGET, b"row = self._session.native.command(157, 1, operation, handle)\n            return self._session._wrap(row, rankn=True)", b"row = self._session.native.command(157, 1, operation, handle)\n            return self._session._wrap(row, rankn=False)"),
        ("dtype-guard", TARGET, b"if meta.dtype is not int64 or meta.requires_grad:", b"if meta.requires_grad:"),
        ("gradient-guard", TARGET, b"if meta.dtype is not int64 or meta.requires_grad:", b"if meta.dtype is not int64:"),
        ("neg-action", TARGET, b"return self._i64_unary(1)", b"return self._i64_unary(2)"),
        ("abs-action", TARGET, b"return self._i64_unary(2)", b"return self._i64_unary(1)"),
        ("sign-action", TARGET, b"return self._i64_unary(3)", b"return self._i64_unary(4)"),
        ("inverse-action", TARGET, b"return self._i64_unary(4)", b"return self._i64_unary(3)"),
        ("inverse-operator", TARGET, b"    def __invert__(self):\n        return self.bitwise_not()", b"    def __invert__(self):\n        return self.sign()"),
        ("low-rank-neg", TARGET, b"if self._rankn and dtype is int64:", b"if dtype is int64:"),
        ("low-rank-abs", TARGET, b"        if self._rankn:\n            with self._session._gate:\n                if self.dtype is int64:", b"        if True:\n            with self._session._gate:\n                if self.dtype is int64:"),
        ("functional-inverse", FUNCTIONS, b"    return _tensor(input).bitwise_not()", b"    return _tensor(input).sign()"),
        ("sign-export", INITIALIZER, b"from ._functional_ops import sign, bitwise_not", b"from ._functional_ops import bitwise_not"),
    ]
    refused = []
    for number, (name, path, old, new) in enumerate(mutations):
        need(after14[path].count(old) == 1, "unique actual mutation site " + name)
        mutant = dict(after14)
        mutant[path] = mutant[path].replace(old, new, 1)
        compile(mutant[path], path, "exec", dont_inherit=True, optimize=0)
        try:
            exercise(parent, mutant, "hia_unary_mutant_" + str(number), candidate=True)
        except (ValueError, AttributeError) as error:
            need(str(error), "observed mutation failure")
            refused.append(dict(case=name, error_type=type(error).__name__, message=str(error)))
        else:
            raise ValueError("unary routing mutation escaped: " + name)
    need(len(refused) == 16, "all16 actual mutated clients rejected")
    return dict(schema="heptatorch.i64-unary-public.source-controls.v1",
                status="PASS_COMPLETE_I64_UNARY_PUBLIC_SOURCE_ONLY",
                complete_before_callable_count=len(before_ast), complete_after_callable_count=len(after_ast),
                changed_existing_methods=["Tensor.__neg__", "Tensor.abs"], new_callables=6,
                all11_other_files_identical=True, whole_six_literal_inverse=True,
                original_eight_binary_SOURCE=legacy_after, current_arithmetic_SOURCE=arithmetic_after,
                original_unary_SOURCE=original, current_unary_SOURCE=current,
                exact_low_rank_unchanged_controls=80, targeted_mutation_refusals=refused,
                all16_target_mutations_rejected=True, actual_HIA_execution=False,
                actual_Torch=False, numeric_qualification=False, full_PyTorch_qualification=False)
