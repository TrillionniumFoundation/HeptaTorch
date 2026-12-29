"""Native numerical work and explicit public/Storage lifecycle checks."""
import math
import struct
import warnings

REPLICA_WARNING = (
    "Calling .zero_grad() from a module created with nn.DataParallel() has no effect. "
    "The parameters are copied (in a differentiable manner) from the original module. "
    "This means they are not leaf nodes in autograd and so don't accumulate gradients. "
    "If you need gradients in your forward method, consider using autograd.grad instead.")


def need(value, message):
    if not value:
        raise AssertionError(message)


def shape(rank):
    return () if rank == 0 else (2,) + (1,) * (rank - 1)


def pack(dtype, values):
    if dtype == "bfloat16":
        return b"".join(struct.pack("<f", value)[2:] for value in values)
    return struct.pack("<" + {"float32": "f", "float64": "d", "float16": "e"}[dtype] * len(values), *values)


def snapshot(tensor):
    m = tensor.metadata()
    return dict(handle=tensor._handle, shape=list(m.shape), strides=list(m.strides),
                dtype=m.dtype.name, numel=m.numel, storage_id=m.storage_id,
                version_id=m.version_id, version=m.version, incarnation=m.incarnation,
                storage_bytes=m.storage_bytes, offset=m.storage_offset_bytes,
                is_leaf=m.is_leaf, requires_grad=m.requires_grad,
                data=tensor.to_bytes().hex())


def stable_data(before, after):
    return all(before[key] == after[key] for key in before
               if key not in ("version", "requires_grad", "is_leaf"))


class State:
    def __init__(self, ht, session):
        self.ht, self.session = ht, session
        self.objects, self.owners, self.weaks, self.optimizers = [], [], [], []

    def hold(self, tensor):
        if not any(value is tensor for value in self.objects):
            self.objects.append(tensor)
        return tensor

    def drop(self, tensor):
        if not tensor._released:
            tensor.release()
        self.objects[:] = [value for value in self.objects if value is not tensor]

    def tensor(self, dtype, rank, values=(2.0, 3.0), requires=False):
        dims = shape(rank)
        count = math.prod(dims)
        return self.hold(self.session.from_bytes(pack(dtype, list(values)[:count]), dims,
                         dtype=getattr(self.ht, dtype), requires_grad=requires))

    def parameter(self, dtype, rank, values=(2.0, 3.0)):
        source = self.tensor(dtype, rank, values)
        result = self.hold(self.ht.nn.Parameter(source))
        self.drop(source)
        self.owners.append(result)
        return result

    def tree(self, parameters):
        root, left, right = self.ht.nn.Module(), self.ht.nn.Module(), self.ht.nn.Module()
        root.left, root.right = left, right
        root.alias = parameters[0]
        left.weight = right.weight = parameters[0]
        if len(parameters) == 2:
            left.bias = right.bias = parameters[1]
        root.register_parameter("absent", None)
        root.empty = self.ht.nn.Module()
        actual = list(root.parameters())
        need(len(actual) == len(parameters)
             and all(a is b for a, b in zip(actual, parameters)),
             "Module.parameters must deduplicate tied Parameters across shared children")
        return root

    def weak(self, tensor):
        storage = tensor.metadata().storage_id
        row = self.session.native.command(42, tensor._handle)
        need(row.value and not row.payload, "create a native weak Storage reference")
        self.weaks.append(row.value)
        return row.value, storage

    def alive(self, weak):
        try:
            row = self.session.native.command(43, weak)
        except self.ht.NativeError as error:
            need(error.status == 6, "expired Storage must return weak-lock status 6")
            return False
        need(row.value and not row.payload, "weak lock publishes a StrongHold")
        released = self.session.native.command(45, row.value)
        need(released.value == 1 and not released.payload, "release temporary StrongHold")
        return True

    def storage(self, handle):
        row = self.session.native.command(51, handle)
        need(row.value == handle and len(row.payload) == 64, "read all eight Storage words")
        return list(struct.unpack("<8Q", row.payload))

    def grad(self, parameter, retained=None):
        value = parameter.grad
        if value is None:
            return None
        if retained is not None:
            need(value is retained, "gradient query preserves the caller's original Python wrapper")
        try:
            return snapshot(value)
        finally:
            if value is not retained:
                value.release()

    def expired(self, weak, storage, observation):
        words = self.storage(storage)
        alive = self.alive(weak)
        observation.update(final_storage=words, storage_expired=not alive)
        need(not alive and words[5] == 0 and words[7] == 1,
             "all gradient strong obligations and payload must expire after explicit releases")

    def cleanup(self):
        errors = []
        for owner in self.owners:
            if not owner._released:
                try:
                    owner.grad = None
                except BaseException as error:
                    errors.append(repr(error))
        for optimizer in self.optimizers:
            try:
                values = [v for state in optimizer.state.values() for v in state.values()
                          if hasattr(v, "_handle")]
                for value in values:
                    if not value._released:
                        value.release()
                if hasattr(optimizer, "close"):
                    optimizer.close()
            except BaseException as error:
                errors.append(repr(error))
        for tensor in reversed(self.objects):
            if not tensor._released:
                try:
                    tensor.release()
                except BaseException as error:
                    errors.append(repr(error))
        for weak in self.weaks:
            try:
                row = self.session.native.command(44, weak)
                need(row.value == 1 and not row.payload, "release final weak reference")
            except BaseException as error:
                errors.append(repr(error))
        try:
            need(self.session.audit(), "final native object obligation audit")
        except BaseException as error:
            errors.append(repr(error))
        return errors


def lifecycle(state, case, observation):
    dtype, rank, none = case["dtype"], case["rank"], case["set_to_none"]
    tracked = case["kind"].startswith("tracked_")
    retained = case.get("retained", tracked)
    shared = case.get("shared", False)
    parameters = [state.parameter(dtype, rank)]
    if shared:
        parameters.append(state.parameter(dtype, rank, (4.0, 5.0)))
    root = state.tree(parameters)
    before = [snapshot(p) for p in parameters]
    if case["kind"] == "tracked_nonleaf":
        base = state.tensor(dtype, rank, requires=True)
        factor = state.tensor(dtype, rank, (2.0, 2.0))
        gradient = state.hold(base * factor)
        need(not gradient.is_leaf and gradient.requires_grad, "native nonleaf gradient fixture")
    else:
        gradient = state.tensor(dtype, rank, (4.0, 6.0), requires=tracked)
    initial = snapshot(gradient)
    weak, storage = state.weak(gradient)
    for parameter in parameters:
        parameter.grad = gradient
    observation.update(initial_gradient=initial, initial_storage=state.storage(storage),
                       parameter_count=len(parameters), tied_parameter_deduplication=True)
    if not retained:
        state.drop(gradient)
        gradient = None
    need(state.alive(weak) and state.session.audit(), "bindings retain valid gradient Storage")
    for step in range(3):
        if step == 1:
            for parameter in parameters:
                parameter.requires_grad_(False)
        need(root.zero_grad(set_to_none=none) is None, "Module.zero_grad returns None")
        need(state.session.audit(), "native audit after every Module gradient clear")
    need([p.to_bytes().hex() for p in parameters] == [p["data"] for p in before]
         and [p._version for p in parameters] == [p["version"] for p in before],
         "Module zero_grad preserves every parameter value and version")
    observed = [state.grad(p, gradient) for p in parameters]
    observation["after_gradients"] = observed
    if none:
        need(all(value is None for value in observed), "set_to_none removes all gradient bindings")
        if retained:
            need(snapshot(gradient) == initial, "clearing bindings preserves the caller's gradient state")
        else:
            state.expired(weak, storage, observation)
    else:
        expected = pack(dtype, [0.0] * math.prod(shape(rank))).hex()
        for value in observed:
            need(value is not None and value["data"] == expected,
                 "existing native gradient becomes all zero without removing the binding")
            need(value["storage_id"] == initial["storage_id"]
                 and value["version_id"] == initial["version_id"]
                 and (not retained or value["handle"] == initial["handle"]),
                 "zeroing retains Storage/Version and every caller-held gradient identity")
            need(value["version"] == initial["version"] + 3 * len(parameters),
                 "each distinct bound Parameter causes one in-place gradient version increment per call")
            need(value["is_leaf"] and not value["requires_grad"],
                 "zeroing detaches tracked gradients in place")
    observation.update(after_gradients=observed, calls=3, disabled_parameter_calls=2,
                       parameter_values_unchanged=True, parameter_versions_unchanged=True)
    for parameter in parameters:
        parameter.grad = None
    if retained:
        need(not gradient._released and state.alive(weak), "caller still owns its live gradient")
        state.drop(gradient)
        gradient = None
    state.expired(weak, storage, observation)


def missing(state, case, observation):
    p = state.parameter(case["dtype"], case["rank"])
    root = state.tree([p])
    buffer = state.tensor(case["dtype"], case["rank"], requires=True)
    state.owners.append(buffer)
    gradient = state.tensor(case["dtype"], case["rank"], (4.0, 6.0))
    buffer.grad = gradient
    root.register_buffer("buffer", buffer)
    before, grad_before = snapshot(p), snapshot(gradient)
    for _ in range(3):
        need(root.zero_grad(set_to_none=case["set_to_none"]) is None, "missing-gradient return")
        need(p.grad is None, "zero_grad must not create a missing parameter gradient")
    need(snapshot(p) == before and snapshot(gradient) == grad_before,
         "missing parameter gradients and registered buffer gradients remain unchanged")
    need(buffer.grad is gradient, "Module.zero_grad visits parameters, preserving buffers")
    observation.update(calls=3, no_gradient_allocated=True, buffer_gradient_untouched=True,
                       parameter=before, buffer_gradient=grad_before)


def pipeline(state, case, observation):
    p = state.parameter(case["dtype"], 1)
    root = state.tree([p])
    options = {"lr": 0.125}
    if case["optimizer"] == "Adam":
        options.update(betas=(0.0, 0.0), eps=4.0)
    optimizer = getattr(state.ht.optim, case["optimizer"])(root.parameters(), **options)
    state.optimizers.append(optimizer)
    seed = state.tensor(case["dtype"], 1, (4.0, 4.0))
    p.backward(seed)
    gradient = state.hold(p.grad)
    initial = snapshot(gradient)
    weak, storage = state.weak(gradient)
    need(initial["data"] == pack(case["dtype"], [4.0, 4.0]).hex(), "native leaf backward gradient")
    if not case["retained"]:
        state.drop(gradient)
        gradient = None
    before = snapshot(p)
    need(root.zero_grad(set_to_none=case["set_to_none"]) is None, "Module clear before optimizer step")
    need(optimizer.step() is None and p.to_bytes().hex() == before["data"],
         "optimizer with cleared or zero gradient preserves numerical parameter values")
    first_version = before["version"] + (0 if case["set_to_none"] else 1)
    need(p._version == first_version, "zero versus missing gradient preserves upstream mutation distinction")
    p.backward(seed)
    current = p.grad
    try:
        current_snapshot = snapshot(current)
        need(current_snapshot["data"] == pack(case["dtype"], [4.0, 4.0]).hex(),
             "backward after clear yields a fresh or accumulated four-valued gradient")
        if gradient is not None and not case["set_to_none"]:
            need(current is gradient, "zero mode preserves caller gradient through the next backward")
        if gradient is not None and case["set_to_none"]:
            need(current is not gradient and snapshot(gradient) == initial,
                 "None mode preserves old caller gradient and binds a fresh backward result")
    finally:
        if current is not gradient:
            current.release()
    del current
    need(optimizer.step() is None, "native optimizer step after second backward")
    expected = [1.5, 2.5] if case["optimizer"] == "SGD" else [1.9375, 2.9375]
    need(p.to_bytes() == pack(case["dtype"], expected) and p._version == first_version + 1,
         "native update matches exact dyadic SGD/Adam values and version")
    p.grad = None
    if gradient is not None:
        need(not gradient._released and state.alive(weak), "pipeline preserves caller-owned gradient")
        state.drop(gradient)
        gradient = None
    state.drop(seed)
    state.expired(weak, storage, observation)
    observation.update(initial_gradient=initial, second_gradient=current_snapshot,
                       parameter= snapshot(p), optimizer=case["optimizer"], native_backwards=2,
                       native_optimizer_steps=2, exact_expected_parameter=expected)


def truthiness(state, case, observation):
    p = state.parameter("float32", 1)
    root = state.tree([p])
    gradient = state.tensor("float32", 1, (4.0, 6.0))
    missing_gradient = case["value"] == "raising_missing"
    if not missing_gradient:
        p.grad = gradient
    before = snapshot(gradient)
    calls = []
    error = RuntimeError("caller truth conversion failed")

    class Raising:
        def __bool__(self):
            calls.append("bool")
            raise error

    name = case["value"]
    ordinary = dict(zero=0, one=1, none=None, empty_list=[], list=[1],
                    empty_string="", string="x", zero_float=0.0, one_float=1.0)
    if name.startswith("native_"):
        values = (0.0,) if name == "native_zero" else (1.0,)
        rank = 0
        if name == "native_ambiguous":
            values, rank = (1.0, 0.0), 1
        argument = state.tensor("float32", rank, values)
    elif name.startswith("raising"):
        argument = Raising()
    else:
        argument = ordinary[name]
    expected_error = name in ("raising", "native_ambiguous")
    try:
        result = root.zero_grad(set_to_none=argument)
    except BaseException as actual:
        if name == "raising":
            need(actual is error and calls == ["bool"], "propagate caller truth exception exactly once")
        elif name == "native_ambiguous":
            need(type(actual) is RuntimeError and "ambiguous" in str(actual),
                 "native non-scalar truth conversion raises the ordinary Tensor ambiguity error")
        else:
            raise
        need(snapshot(gradient) == before and p.grad is gradient,
             "truth conversion failure precedes all gradient mutation")
        observation["error_contract"] = {"type": type(actual).__name__, "message": str(actual)}
    else:
        need(not expected_error and result is None, "accepted upstream truth-value contract")
        if missing_gradient:
            need(calls == [] and p.grad is None and snapshot(gradient) == before,
                 "missing gradients must not evaluate set_to_none truthiness")
        else:
            none = name in ("one", "list", "string", "one_float", "native_one")
            if none:
                need(p.grad is None and snapshot(gradient) == before,
                     "truthy arguments clear the binding while retaining caller data")
            else:
                need(p.grad is gradient and gradient.to_bytes() == pack("float32", [0.0, 0.0]),
                     "falsey arguments zero the existing gradient in place")
    observation.update(argument=name, truth_calls=calls, gradient=snapshot(gradient))


def replica(state, case, observation):
    p = state.parameter("float32", 1)
    root = state.tree([p])
    root._is_replica = case["replica"]
    gradient = state.tensor("float32", 1, (4.0, 6.0))
    if case["bound"]:
        p.grad = gradient
    before = snapshot(gradient)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("error" if case["warning_error"] else "always")
        if case["warning_error"]:
            try:
                root.zero_grad()
            except UserWarning as error:
                need(str(error) == REPLICA_WARNING and p.grad is gradient,
                     "warnings-as-errors precedes gradient clearing")
                observation["warning_error"] = str(error)
            else:
                raise AssertionError("replica warning must obey the caller's error filter")
        else:
            need(root.zero_grad() is None and p.grad is None, "replica warning does not change ordinary clear flow")
            need(len(caught) == int(case["replica"]), "exact upstream replica warning count")
            if caught:
                need(caught[0].category is UserWarning and str(caught[0].message) == REPLICA_WARNING
                     and caught[0].filename == __file__, "replica warning text, type and caller stacklevel")
    need(snapshot(gradient) == before, "replica paths preserve caller-owned gradient data")
    observation["warnings"] = [{"category": item.category.__name__, "message": str(item.message),
                                "filename": item.filename, "lineno": item.lineno} for item in caught]


def exercise(state, case, observation):
    kind = case["kind"]
    if kind in ("bound", "tracked_leaf", "tracked_nonleaf"):
        lifecycle(state, case, observation)
    elif kind == "missing":
        missing(state, case, observation)
    elif kind == "pipeline":
        pipeline(state, case, observation)
    elif kind == "truthiness":
        truthiness(state, case, observation)
    elif kind == "replica":
        replica(state, case, observation)
    else:
        raise AssertionError("unknown fixed Module lifecycle case")
