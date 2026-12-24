"""Actual isolated client imports for the existing HIA rank-N add/sub/mul route."""
import ast
import operator
import threading
import types
import weakref

OPERATIONS = (("add", 1, operator.add), ("sub", 2, operator.sub), ("mul", 3, operator.mul))
TARGET = "heptatorch/_tensor.py"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def exercise(parent, raw14, tag, *, repaired):
    records = []
    with parent.import_client(raw14, "/source-only-rankn-client14", tag) as package:
        metadata = {}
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
        def session():
            value = package.TensorSession.__new__(package.TensorSession)
            value.native = Native()
            value._gate = threading.RLock()
            value._tensors = weakref.WeakValueDictionary()
            value._grad_nodes = weakref.WeakValueDictionary()
            value._requires_partial_backward = False
            return value
        first, second = session(), session()
        def operand(owner, slot):
            value = owner._wrap(package.Response(0, (1 << 32) | (1 << 24) | slot, b""))
            metadata[(id(owner), value._handle)] = types.SimpleNamespace(
                dtype=package.int64, requires_grad=False, shape=(2, 1, 3))
            return value
        package.Tensor.metadata = lambda value: metadata[(id(value._session), value._handle)]
        left, right, foreign = operand(first, 1), operand(first, 2), operand(second, 1)
        def meta(tensor):
            return metadata[(id(tensor._session), tensor._handle)]
        def success(label, call, command, rankn):
            first.native.commands.clear()
            result = call()
            need(first.native.commands == [command], "exact source native route " + label)
            need(isinstance(result, package.Tensor) and result._session is first
                 and result._rankn is rankn and result._handle not in (left._handle, right._handle),
                 "public result domain " + label)
            records.append(dict(case=label, kind="route", commands=[list(command)], rankn=rankn))
        def rejection(label, call, error_type, commands=(), exact=None):
            first.native.commands.clear()
            try:
                call()
            except BaseException as error:
                need(type(error) is error_type and (exact is None or error is exact),
                     "original source refusal class and identity " + label)
            else:
                raise ValueError("missing source refusal " + label)
            need(first.native.commands == list(commands), "exact refusal command extent " + label)
            records.append(dict(case=label, kind="refusal", error_type=error_type.__name__,
                                commands=[list(command) for command in commands]))
        for lflag, rflag in ((False, False), (False, True), (True, False), (True, True)):
            left._rankn, right._rankn = lflag, rflag
            meta(left).shape = (2, 1, 1, 1, 3) if lflag else (2, 1, 3)
            meta(right).shape = (2, 1, 1, 1, 3) if rflag else (2, 1, 3)
            high = lflag or rflag
            for name, action, operation in OPERATIONS:
                command = ((150, 1, action, left._handle, right._handle) if high
                           else (103, action, left._handle, right._handle))
                calls = (
                    ("function", lambda name=name: getattr(package, name)(left, right)),
                    ("method", lambda name=name: getattr(left, name)(right)),
                    ("operator", lambda operation=operation: operation(left, right)),
                    ("reflected", lambda name=name: getattr(right, "__r" + name + "__")(left)),
                )
                for method, call in calls:
                    label = name + "-" + str(int(lflag)) + str(int(rflag)) + "-" + method
                    if high and not repaired:
                        rejection(label, call, NotImplementedError)
                    else:
                        success(label, call, command, high)
        left._rankn = right._rankn = True
        meta(left).shape = meta(right).shape = (2, 1, 1, 1, 3)
        if repaired:
            for name, action, operation in OPERATIONS:
                command = (150, 1, action, left._handle, right._handle)
                call = lambda operation=operation: operation(left, right)
                success(name + "-same-handle", lambda operation=operation: operation(left, left),
                        (150, 1, action, left._handle, left._handle), True)
                rejection(name + "-foreign", lambda operation=operation: operation(left, foreign), ValueError)
                for side, tensor in (("left", left), ("right", right)):
                    tensor._released = True
                    rejection(name + "-" + side + "-released", call, package.ProtocolError)
                    tensor._released = False
                    meta(tensor).requires_grad = True
                    rejection(name + "-" + side + "-tracked", call, NotImplementedError)
                    meta(tensor).requires_grad = False
                first.native.closed = True
                rejection(name + "-closed", call, package.ProtocolError)
                first.native.closed = False
                for status in (1, 2, 3, 7):
                    error = package.NativeError(status)
                    first.native.failure = error
                    rejection(name + "-native-error-" + str(status), call, package.NativeError, (command,), error)
                    success(name + "-after-error-" + str(status), call, command, True)
        for name, action, operation in OPERATIONS:
            rejection(name + "-unchanged-scalar", lambda operation=operation: operation(left, 2),
                      NotImplementedError)
            rejection(name + "-unchanged-reflected-scalar", lambda operation=operation: operation(2, left),
                      NotImplementedError)
        for name in ("add", "sub"):
            rejection(name + "-unchanged-nondefault-alpha",
                      lambda name=name: getattr(package, name)(left, right, alpha=2), NotImplementedError)
        need(len({record["case"] for record in records}) == len(records), "all unique source case labels")
    return dict(status="PASS_RANKN_I64_ARITHMETIC_SOURCE_ROUTING", repaired=repaired,
                cases=records, controls=len(records), source_only=True,
                actual_HIA_execution=False, actual_Torch=False, fake_transport_only_for_SOURCE=True)


def verify(parent, before14, after14, old, new):
    need(set(before14) == set(after14) == set(parent.AFTER), "complete current fourteen-file client")
    for name in before14:
        need(parent.identity(before14[name]) == parent.AFTER[name], "whole original client " + name)
        compile(before14[name], name, "exec", dont_inherit=True, optimize=0)
        compile(after14[name], name, "exec", dont_inherit=True, optimize=0)
        if name != TARGET:
            need(before14[name] == after14[name], "whole unchanged client file " + name)
    old, new = old.encode(), new.encode()
    need(before14[TARGET].count(old) == after14[TARGET].count(new) == 1
         and before14[TARGET].replace(old, new, 1) == after14[TARGET]
         and after14[TARGET].replace(new, old, 1) == before14[TARGET],
         "one literal rank-N Tensor route and entire original byte inverse")
    before_ast, after_ast = parent.existing_bodies(before14), parent.existing_bodies(after14)
    changed = [key for key in before_ast if before_ast[key] != after_ast.get(key)]
    need(set(before_ast) == set(after_ast) and changed == [(TARGET, "Tensor", "_binary", ())],
         "one complete existing method changed; all other callables unchanged")
    legacy_before = parent.exercise_routes(before14, "hia_rankn_i64_old_eight_routes")
    legacy_after = parent.exercise_routes(after14, "hia_rankn_i64_new_eight_routes")
    need(legacy_before == legacy_after and legacy_before["all_controls"] == 396
         and legacy_before["successful_route_controls"] == 70,
         "all396 previously added eight-operation source controls remain identical")
    baseline = exercise(parent, before14, "hia_rankn_i64_old_arithmetic", repaired=False)
    candidate = exercise(parent, after14, "hia_rankn_i64_new_arithmetic", repaired=True)
    mutations = [
        ("wrong-contiguous-opcode", b"return self._i64_binary(150, operation, other, reverse)",
         b"return self._i64_binary(149, operation, other, reverse)"),
        ("wrong-operation", b"return self._i64_binary(150, operation, other, reverse)",
         b"return self._i64_binary(150, 1, other, reverse)"),
        ("wrong-reflected-orientation", b"return self._i64_binary(150, operation, other, reverse)",
         b"return self._i64_binary(150, operation, other, False)"),
        ("right-rank-flag-ignored", b"if self._rankn or other._rankn:\n                            return self._i64_binary",
         b"if self._rankn:\n                            return self._i64_binary"),
    ]
    rejected = []
    for index, (label, old_span, new_span) in enumerate(mutations):
        need(after14[TARGET].count(old_span) == 1, "unique source mutation " + label)
        mutant = dict(after14)
        mutant[TARGET] = after14[TARGET].replace(old_span, new_span, 1)
        compile(mutant[TARGET], TARGET, "exec", dont_inherit=True, optimize=0)
        try:
            exercise(parent, mutant, "hia_rankn_i64_mutation_" + str(index), repaired=True)
        except ValueError as error:
            need(str(error), "actual target mutation rejection")
            rejected.append(dict(case=label, error=str(error)))
        else:
            raise ValueError("rank-N source mutation escaped: " + label)
    return dict(schema="heptatorch.i64-rankn-arithmetic-client.source-controls.v1",
                status="PASS_COMPLETE_RANKN_I64_ARITHMETIC_SOURCE_ONLY",
                complete_original_callable_count=len(before_ast), changed_callable=list(changed[0]),
                all13_other_files_identical=True, complete_literal_inverse=True,
                legacy_eight_routes=legacy_after, actual_original_arithmetic_SOURCE=baseline,
                actual_candidate_arithmetic_SOURCE=candidate, rejected_mutations=rejected,
                all4_target_mutations_rejected=len(rejected) == 4,
                native_qualification=False, actual_HIA_execution=False, actual_Torch=False)
