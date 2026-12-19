"""Explicit non-native fixtures for the public getter's Python ownership dispatch.

These controls create no Runtime, Session, subprocess, Owner, or numerical tensor.
They call the complete production getter with a labelled exchange fixture only.
"""
import threading
import weakref


def run(api):
    rows = []
    root_handle = (1 << 32) + (1 << 24) + 1
    gradient_handle = (1 << 32) + (1 << 24) + 2

    class Value:
        def __init__(self, handle, selected=False):
            self._handle = handle
            self._grad_acquires = selected
            self._closed = False

    class ExchangeFixture:
        def __init__(self, selected, existing, result, failure=None):
            self._lock = threading.RLock()
            self._broken, self._errors = False, []
            self.calls, self.order = [], []
            self.target = Value(root_handle, selected)
            self.gradient = Value(gradient_handle)
            self._handles = {gradient_handle: weakref.ref(self.gradient)} if existing else {}
            self.original_handles = dict(self._handles)
            self.result, self.failure = result, failure

        def _check_open(self):
            self.order.append("check")
            if self._broken:
                raise RuntimeError("labelled broken fixture")

        def _drain_locked(self):
            self.order.append("drain")

        def _require_tensor(self, value):
            if value not in (self.target, self.gradient) or value._closed:
                raise AssertionError("fixture received an unexpected live object")
            self.order.append("require")

        def _exchange_locked(self, commands):
            if len(commands) != 1:
                raise AssertionError("one exact fixture command")
            command, = commands
            self.calls.append(list(command))
            self.order.append("exchange")
            if command == (91, root_handle):
                return [dict(opcode=91, value=self.result, payload=b"")]
            if command != (41, gradient_handle):
                raise AssertionError("unexpected command in non-native fixture")
            if isinstance(self.failure, BaseException):
                raise self.failure
            if self.failure == "wrong-value":
                return [dict(opcode=41, value=0, payload=b"")]
            if self.failure == "wrong-payload":
                return [dict(opcode=41, value=1, payload=b"x")]
            return [dict(opcode=41, value=1, payload=b"")]

        def _balance_grad_acquire_locked(self, handle):
            return api.Runtime._balance_grad_acquire_locked(self, handle)

        def _adopt_locked(self, record):
            if self._handles or record["value"] != gradient_handle:
                raise AssertionError("only one new fixture publication")
            self._handles[gradient_handle] = weakref.ref(self.gradient)
            return self.gradient

        def _metadata_locked(self, value):
            if value is not self.gradient:
                raise AssertionError("fixture gradient metadata")
            return dict(requires_grad=0)

    cases = [
        ("canonical-existing", False, True, gradient_handle, None),
        ("selected-existing", True, True, gradient_handle, None),
        ("selected-absent", True, False, 0, None),
        ("selected-first-publication", True, False, gradient_handle, None),
        ("selected-release-native-error", True, True, gradient_handle, api.NativeError(2, (41,))),
        ("selected-release-transport-error", True, True, gradient_handle, OSError("labelled exchange failure")),
        ("selected-release-wrong-value", True, True, gradient_handle, "wrong-value"),
        ("selected-release-wrong-payload", True, True, gradient_handle, "wrong-payload"),
    ]
    for name, selected, existing, result, failure in cases:
        fixture = ExchangeFixture(selected, existing, result, failure)
        error = None
        try:
            received = api.Runtime._grad(fixture, fixture.target)
        except BaseException as actual:
            error = actual
        should_balance = selected and existing
        wanted = [[91, root_handle]] + ([[41, gradient_handle]] if should_balance else [])
        if fixture.calls != wanted or fixture.order[:4] != ["check", "drain", "require", "exchange"]:
            raise AssertionError("complete source getter order or exact request sequence")
        if failure is None:
            if error is not None:
                raise error
            if received is not (fixture.gradient if result else None):
                raise AssertionError("source getter did not return its one existing or newly adopted wrapper")
            if fixture._broken or fixture._errors:
                raise AssertionError("successful fixture was marked broken")
        else:
            if error is None or not fixture._broken or len(fixture._errors) != 1:
                raise AssertionError("a failed balancing release was returned as success")
            if isinstance(failure, BaseException) and error is not failure:
                raise AssertionError("primary exchange exception was replaced")
            wanted_error = dict(stage="gradient_acquire_balance",
                type=type(error).__name__, message=str(error), handle=gradient_handle)
            if fixture._errors != [wanted_error]:
                raise AssertionError("complete balancing exception record")
        if existing and (fixture._handles != fixture.original_handles
                         or fixture._handles[gradient_handle]() is not fixture.gradient
                         or fixture.gradient._closed):
            raise AssertionError("balance-only release changed or closed the original live wrapper")
        rows.append(dict(name=name, selected_getter=selected, complete_commands=fixture.calls,
            balance_only=should_balance, existing_wrapper_preserved=existing,
            first_publication_adopted=bool(result and not existing),
            original_exception_preserved=failure is not None,
            broken_runtime=fixture._broken, complete_errors=fixture._errors,
            passed=True))
    class ExpiredWeakrefFixture(ExchangeFixture):
        def __init__(self, failure):
            super().__init__(True, True, gradient_handle, failure)
            self._closed, self._pending = False, []
            self.expiry = weakref.finalize(self.gradient, api._queue_release,
                                          weakref.ref(self), gradient_handle)

        def _exchange_locked(self, commands):
            records = super()._exchange_locked(commands)
            if commands == [(91, root_handle)]:
                # This explicit non-native fixture expires the wrapper after
                # drain and during the getter exchange. The production GC
                # callback queues the old reference; it performs no native I/O.
                self.gradient = None
                if (self._handles[gradient_handle]() is not None
                        or self._pending != [gradient_handle] or self.expiry.alive):
                    raise AssertionError("actual weakref expiry and production release queue")
            return records

    expired_cases = [
        ("selected-expired-cached-weakref", None),
        ("selected-expired-cached-weakref-balance-error",
         OSError("labelled expired-wrapper balance failure")),
    ]
    primary_message = "HeptaTorch Tensor: canonical native91 publication has one live wrapper"
    for name, failure in expired_cases:
        fixture = ExpiredWeakrefFixture(failure)
        error = None
        try:
            api.Runtime._grad(fixture, fixture.target)
        except BaseException as actual:
            error = actual
        if type(error) is not RuntimeError or str(error) != primary_message or error is failure:
            raise AssertionError("cached-wrapper validation remains the primary exception")
        notes = [] if failure is None else [
            "cached native91 wrapper validation cleanup also failed: " + repr(failure)]
        if getattr(error, "__notes__", []) != notes:
            raise AssertionError("entire cleanup exception note on the primary error")
        wanted_errors = [] if failure is None else [dict(stage="gradient_acquire_balance",
            type=type(failure).__name__, message=str(failure), handle=gradient_handle)]
        if fixture._broken is not (failure is not None) or fixture._errors != wanted_errors:
            raise AssertionError("uncertain release poisons Runtime and keeps its exact failure")
        if (fixture.calls != [[91, root_handle], [41, gradient_handle]]
                or fixture.order[:4] != ["check", "drain", "require", "exchange"]):
            raise AssertionError("one selected acquire and exactly one balancing attempt")
        if (fixture._handles != fixture.original_handles
                or fixture._handles[gradient_handle]() is not None
                or fixture._pending != [gradient_handle] or fixture.expiry.alive):
            raise AssertionError("old wrapper release remains queued without unregistering it")
        rows.append(dict(name=name, selected_getter=True, complete_commands=fixture.calls,
            balance_only=True, dead_cached_weakref_verified=True,
            queued_original_release_preserved=True, balance_attempt_count=1,
            original_exception_preserved=True,
            complete_primary_error=dict(type=type(error).__name__, message=str(error), notes=notes),
            broken_runtime=fixture._broken, complete_errors=fixture._errors, passed=True))
    class CanonicalMatmulFixture:
        """Labelled non-native exchange; no Runtime, Owner, Session or subprocess."""
        def __init__(self, requires_grad):
            self._lock = threading.RLock()
            self._broken, self._errors = False, []
            self.calls, self.output_flags = [], []
            self.requires_grad = requires_grad
            self.left, self.right = Value(root_handle), Value(root_handle + 8)
            self.left._matmul_operand = self.right._matmul_operand = True
            self.gradient = Value(gradient_handle)
            self.values = [self.left, self.right, self.gradient]
            self._handles = {gradient_handle: weakref.ref(self.gradient)}
            self.outputs = []

        def _check_open(self):
            if self._broken:
                raise AssertionError("labelled canonical fixture is broken")

        def _drain_locked(self):
            pass

        def _require_tensor(self, value):
            if value not in self.values or value._closed:
                raise AssertionError("canonical fixture received an unknown or closed wrapper")

        def _exchange_locked(self, commands):
            if len(commands) != 1:
                raise AssertionError("one canonical fixture command")
            command, = commands
            self.calls.append(list(command))
            if command[0] == 32 and len(command) == 3:
                return [dict(opcode=32, value=root_handle + 2 + len(self.outputs), payload=b"")]
            if (len(command) == 2 and command[0] == 91
                    and self.outputs and command[1] == self.outputs[-1]._handle):
                return [dict(opcode=91, value=gradient_handle, payload=b"")]
            raise AssertionError("canonical legacy getter must not emit a balancing release")

        def _adopt_locked(self, record):
            if record["opcode"] != 32 or record["value"] != root_handle + 2 + len(self.outputs):
                raise AssertionError("one exact matmul fixture output")
            value = Value(record["value"])
            value._matmul_operand = False
            self.values.append(value)
            self.outputs.append(value)
            self._handles[value._handle] = weakref.ref(value)
            return value

        def _metadata_locked(self, value):
            if value not in self.outputs:
                raise AssertionError("only fixture matmul output metadata")
            return dict(requires_grad=self.requires_grad)

        def _balance_grad_acquire_locked(self, handle):
            return api.Runtime._balance_grad_acquire_locked(self, handle)

    tracked = CanonicalMatmulFixture(1)
    left = tracked.left
    for unused in range(3):
        left = api.Runtime._matmul(tracked, left, tracked.right)
        flags = dict(handle=left._handle, grad_acquires=left._grad_acquires,
                     matmul_operand=left._matmul_operand)
        if flags != dict(handle=root_handle + 2 + unused, grad_acquires=False, matmul_operand=True):
            raise AssertionError("tracked low-rank matmul remains an operand without selected acquisition")
        tracked.output_flags.append(flags)
    first = api.Runtime._grad(tracked, left)
    second = api.Runtime._grad(tracked, left)
    wanted_commands = [[32, root_handle, root_handle + 8],
                       [32, root_handle + 2, root_handle + 8],
                       [32, root_handle + 3, root_handle + 8],
                       [91, root_handle + 4], [91, root_handle + 4]]
    if (tracked.calls != wanted_commands or first is not tracked.gradient
            or second is not first or tracked.gradient._closed
            or tracked._handles[gradient_handle]() is not first
            or tracked._broken or tracked._errors):
        raise AssertionError("complete tracked chain and canonical repeated-wrapper sequence")
    rows.append(dict(name="canonical-lowrank-matmul-triple-and-repeated-grad",
        production_methods=["_matmul", "_grad"], complete_commands=tracked.calls,
        complete_output_flags=tracked.output_flags, same_existing_gradient_twice=True,
        balancing_release_count=0, actual_Runtime_or_Session_created=False, passed=True))

    plain = CanonicalMatmulFixture(0)
    result = api.Runtime._matmul(plain, plain.left, plain.right)
    if result._grad_acquires is not False or result._matmul_operand is not False:
        raise AssertionError("untracked output remains outside the chained-matmul domain")
    before_calls = list(plain.calls)
    error = None
    try:
        api.Runtime._matmul(plain, result, plain.right)
    except BaseException as actual:
        error = actual
    message = "matmul currently accepts created leaves and tracked matmul results"
    if (type(error) is not NotImplementedError or str(error) != message
            or plain.calls != before_calls or plain.calls != [[32, root_handle, root_handle + 8]]
            or plain._broken or plain._errors):
        raise AssertionError("untracked chaining refusal occurs before any additional exchange")
    rows.append(dict(name="canonical-lowrank-untracked-matmul-boundary",
        production_methods=["_matmul"], complete_commands=plain.calls,
        complete_output_flags=[dict(handle=root_handle + 2, grad_acquires=False, matmul_operand=False)],
        complete_refusal=dict(type="NotImplementedError", message=message),
        refusal_sent_no_frame=True, balancing_release_count=0,
        actual_Runtime_or_Session_created=False, passed=True))
    return dict(schema="heptatorch.public.tensor-matmul.non-native-ownership-controls.v1",
        status="PASS_EXPLICIT_NON_NATIVE_GETTER_OWNERSHIP_FIXTURES",
        complete_cases=rows, actual_Python_execution=True,
        actual_Runtime_or_Session_created=False, HIA_or_native_executed=False,
        Torch_executed=False, numerical_qualification=False)
