"""Actual shared F32 Linear/Generator cases; no Python tensor arithmetic."""
import traceback
import warnings

CASE_NAMES = (
    "generator-seed", "generator-clone-restore", "generator-state-canonicalization",
    "linear-vector", "linear-matrix", "linear-rank3", "linear-rank4", "linear-no-bias",
    "linear-reset-order", "linear-sequential", "linear-zero-input", "linear-zero-output",
    "linear-strided-reset", "uniform-empty-constant", "uniform-grad-refusal",
    "uniform-saved-version", "generator-equal-bounds",
)
EMPTY_WARNING = "Initializing zero-element tensors is a no-op"


def scenario(B, name):
    if name not in CASE_NAMES:
        raise ValueError("unknown fixed Linear/Generator scenario")
    facts, assertions, errors = {}, [], []
    def need(ok, label):
        if not ok:
            raise ValueError("Linear scenario " + name + ": " + label)
        assertions.append(dict(label=label, passed=True))
    def snap(label, tensor):
        value = B.snapshot(tensor)
        facts[label] = value
        return value
    def state(label, generator=None):
        value = B.state(generator)
        facts[label] = value
        return bytes.fromhex(value["state_hex"])
    def fail(call, label, native_status):
        first = B.runtime._session.frames + 1 if B.kind == "native" else None
        try:
            call()
        except Exception as error:
            errors.append(dict(label=label, type=type(error).__name__, text=str(error),
                traceback=traceback.format_exc(), args=repr(error.args),
                notes=list(getattr(error, "__notes__", ())),
                native_status=getattr(error,"status",None),
                native_opcodes=list(getattr(error,"opcodes",())),
                complete_native_failure_window=None if B.kind != "native" else dict(
                    owner_root=str(next(root for runtime, root in B.runtimes if runtime is B.runtime)),
                    first_frame=first, last_frame=B.runtime._session.frames)))
            need(isinstance(error, RuntimeError), label + " is an actual RuntimeError")
            if B.kind == "native":
                need(error.status == native_status, "native status for " + label)
            return error
        raise ValueError("expected actual refusal: " + label)
    def grads(model, value):
        for label, tensor in (("input_gradient", value),("weight_gradient",model.weight),
                              ("bias_gradient",model.bias)):
            if tensor is not None:
                grad = tensor.grad
                need(grad is not None, label + " exists after actual backward")
                snap(label, grad)
    B.seed(12345)
    with warnings.catch_warnings(record=True) as emitted:
        warnings.simplefilter("always")
        if name == "generator-seed":
            g = B.generator()
            need(B.seed_value(g) == "67280421310721", "original explicit CPU Generator default seed")
            state("default", g)
            g.manual_seed(-1)
            need(B.seed_value(g) == "18446744073709551615", "negative seed maps to the original uint64 word")
            state("negative_seed", g)
            g.manual_seed(0)
            need(B.seed_value(g) == "0", "zero seed is accepted")
            state("zero_seed", g)
        elif name == "generator-clone-restore":
            g = B.generator(71)
            prefix = B.empty((3,))
            B.uniform(prefix, -1, 1, generator=g)
            snap("prefix", prefix)
            saved = state("saved", g)
            cloned = g.clone_state()
            need(state("clone_before", cloned) == saved, "clone starts with complete identical state")
            left, right = B.empty((7,)), B.empty((7,))
            B.uniform(left, -0.5, 0.75, generator=g)
            B.uniform(right, -0.5, 0.75, generator=cloned)
            first, second = snap("left", left), snap("right", right)
            need(first["logical_hex"] == second["logical_hex"], "independent Generator clones produce identical native words")
            need(state("left_after", g) == state("right_after", cloned), "independent Generator clones advance identically")
            B.restore(saved, g)
            restored = B.empty((7,))
            B.uniform(restored, -0.5, 0.75, generator=g)
            need(snap("restored", restored)["logical_hex"] == first["logical_hex"], "complete state restore reproduces every later word")
        elif name == "generator-state-canonicalization":
            g = B.generator(91)
            before = state("canonical_before", g)
            supplied = bytearray(before)
            supplied[5044:5048] = bytes.fromhex("11223344")
            supplied[5053:5056] = bytes.fromhex("556677")
            facts["complete_supplied_state_hex"] = supplied.hex()
            B.restore(bytes(supplied), g)
            need(state("canonical_after", g) == before, "original native state restore canonicalizes unused padding")
            x = B.empty((5,))
            B.uniform(x, -1, 1, generator=g)
            snap("after_restore_draw", x)
            state("after_restore_rng", g)
        elif name in ("linear-vector","linear-matrix","linear-rank3","linear-rank4","linear-no-bias"):
            shape = {"linear-vector":(2,), "linear-matrix":(2,2),
                "linear-rank3":(2,1,2), "linear-rank4":(1,2,1,2),
                "linear-no-bias":(2,2)}[name]
            model = B.linear(2, 3, bias=name != "linear-no-bias")
            snap("weight", model.weight)
            if model.bias is not None:
                snap("bias", model.bias)
            facts["parameter_names"] = [key for key, value in model.named_parameters()]
            facts["extra_repr"] = model.extra_repr()
            state("initialized_rng")
            numbers = [1., -0.] if shape == (2,) else [1., -0., 2., -1.]
            x = B.tensor(numbers, shape, "float32", True)
            snap("input", x)
            y = model(x)
            snap("output", y)
            total = y.sum()
            snap("loss", total)
            total.backward()
            grads(model, x)
        elif name == "linear-reset-order":
            model = B.linear(3, 2)
            before_weight, before_bias = snap("weight_before", model.weight), snap("bias_before", model.bias)
            state("rng_before")
            weight, bias = model.weight, model.bias
            model.reset_parameters()
            after_weight, after_bias = snap("weight_after", model.weight), snap("bias_after", model.bias)
            need(model.weight is weight and model.bias is bias, "reset preserves both registered Parameter objects")
            for before, after, label in ((before_weight,after_weight,"weight"),(before_bias,after_bias,"bias")):
                need(before["storage_identity"] == after["storage_identity"]
                    and after["version"] == before["version"] + 1
                    and after["requires_grad"] and after["leaf"],
                    label + " reset preserves Storage/leaf and bumps shared Version once")
            state("rng_after")
        elif name == "linear-sequential":
            first, second = B.linear(2, 3), B.linear(3, 1, bias=False)
            model = B.nn.Sequential(first, second)
            facts["names"] = [key for key, value in model.named_parameters()]
            for key, value in model.named_parameters():
                snap(key, value)
            x = B.tensor([1., 0., -1., 2.], (2,2), "float32", True)
            output = model(x)
            snap("output", output)
            output.sum().backward()
            snap("input_gradient", x.grad)
            for key, value in model.named_parameters():
                snap(key + ".grad", value.grad)
            state("sequential_rng")
        elif name in ("linear-zero-input","linear-zero-output"):
            before_rng = state("rng_before")
            no_input = name == "linear-zero-input"
            model = B.linear(0, 3) if no_input else B.linear(3, 0)
            weight, bias = snap("weight", model.weight), snap("bias", model.bias)
            need(weight["version"] == 0 and bias["version"] == 1,
                 "zero-element Kaiming skips Version while even empty uniform bias bumps once")
            after_rng = state("rng_after")
            need((before_rng != after_rng) if no_input else (before_rng == after_rng),
                 "zero-input bias consumes draws; zero-output initialization consumes none")
            x = B.tensor([] if no_input else [1., -0., -2.], (0,) if no_input else (3,),
                         "float32", True)
            output = model(x)
            snap("output", output)
            output.sum().backward()
            grads(model, x)
        elif name == "linear-strided-reset":
            model = B.linear(2, 3)
            base = B.tensor([1.,2.,3.,4.,5.,6.], (2,3), "float32")
            view = base.as_strided((3,2),(1,3))
            model.weight = B.nn.Parameter(view)
            before = snap("weight_before", model.weight)
            model.reset_parameters()
            after = snap("weight_after", model.weight)
            snap("base_after", base)
            need(after["strides"] == [1,3] and after["storage_identity"] == before["storage_identity"]
                 and after["version"] == before["version"] + 1,
                 "strided initialization writes original shared layout and increments its Version")
            x = B.tensor([1.,-0.,2.,-1.], (2,2), "float32", True)
            y = model(x)
            snap("output", y)
            y.sum().backward()
            grads(model, x)
            state("strided_rng")
        elif name == "uniform-empty-constant":
            value = B.empty((0,2), requires_grad=True)
            before = snap("empty_before", value)
            rng = state("rng_before")
            B.uniform(value, 7, 7)
            after = snap("empty_after", value)
            need(after["version"] == before["version"] + 1
                 and before["storage_identity"] == after["storage_identity"]
                 and after["requires_grad"], "empty explicit no-grad uniform still mutates shared Version")
            need(state("rng_after_empty") == rng, "empty uniform consumes no random draws")
            filled = B.empty((3,), requires_grad=True)
            B.uniform(filled, 7, 7)
            got = snap("constant", filled)
            need(got["logical_hex"] == "0000e040"*3 and got["requires_grad"] and got["version"] == 1,
                 "equal nonzero bounds fill exact F32 words without changing leaf gradient intent")
            need(state("rng_after_constant") != rng, "nonempty equal bounds still consume native RNG draws")
        elif name == "uniform-grad-refusal":
            value = B.tensor([1.,-0.], (2,), "float32", True)
            before = snap("before", value)
            rng = state("rng_before")
            fail(lambda:B.uniform(value, -1, 1, no_grad=False), "grad leaf uniform without no-grad", 5)
            after = snap("after", value)
            need(before["logical_hex"] == after["logical_hex"] and before["version"] == after["version"],
                 "ordinary uniform refusal leaves all data and shared Version unchanged")
            need(state("rng_after") == rng, "ordinary uniform refusal preserves complete Generator state")
        elif name == "uniform-saved-version":
            value = B.tensor([2.,-3.], (2,), "float32", True)
            output = value.square().sum()
            before = snap("before", value)
            B.uniform(value, -1, 1)
            after = snap("after", value)
            need(after["requires_grad"] and after["version"] == before["version"] + 1,
                 "explicit no-grad initialization preserves grad intent and invalidates old Saved Version")
            fail(lambda:output.backward(), "Saved version mismatch after uniform", 6)
            gradient = value.grad
            facts["gradient_present_after_refusal"] = gradient is not None
            if gradient is not None:
                snap("gradient_after_refusal", gradient)
            state("rng_after_refusal")
        elif name == "generator-equal-bounds":
            g, control = B.generator(23), B.generator(23)
            value, other = B.empty((4,)), B.empty((4,))
            B.uniform(value, -0.0, -0.0, generator=g)
            B.uniform(other, -1.0, 1.0, generator=control)
            need(snap("negative_zero_constant", value)["logical_hex"] == "00000080"*4,
                 "equal negative-zero bounds preserve every F32 sign bit")
            need(state("equal_bounds_rng", g) == state("ordinary_bounds_rng", control),
                 "equal bounds and ordinary bounds consume the same four native draws")
        else:
            raise AssertionError("exhaustive fixed scenario dispatch")
    warnings_complete = [dict(category=w.category.__name__, category_module=w.category.__module__,
        text=str(w.message), filename=w.filename, lineno=w.lineno) for w in emitted]
    expected = 1 if name in ("linear-zero-input","linear-zero-output") else 0
    need(len(warnings_complete) == expected and
         all(w.category is UserWarning and str(w.message) == EMPTY_WARNING for w in emitted),
         "only each intentional exact zero-element initialization warning is locally captured")
    return dict(schema="heptatorch.linear.actual-scenario.v1",
        status="PASS_FINITE_ACTUAL_LINEAR_GENERATOR_SCENARIO", id=name, backend=B.kind,
        facts=facts, assertions=assertions, errors=errors, complete_warnings=warnings_complete)


def comparison_view(row):
    """Retain all portable values, signed bits, Versions and Generator bytes."""
    def walk(value):
        if type(value) is list:
            return [walk(x) for x in value]
        if type(value) is dict:
            if "logical_hex" in value:
                return {key:value[key] for key in ("dtype","shape","strides","numel","offset",
                    "requires_grad","leaf","version","logical_hex")}
            if value.get("kind") == "CPU_GENERATOR_BYTES":
                return {key:value[key] for key in ("kind","bytes","state_hex")}
            return {key:walk(item) for key,item in value.items()}
        return value
    return dict(id=row["id"], facts=walk(row["facts"]),
        assertions=[x["label"] for x in row["assertions"] if not x["label"].startswith("native status for ")],
        refusals=[x["label"] for x in row["errors"]],
        warnings=[{key:x[key] for key in ("category","category_module","text")} for x in row["complete_warnings"]])

# Own3940 Float64 cases; the seventeen complete parent cases above are retained.
F64_CASE_NAMES = (
    "f64-vector", "f64-matrix", "f64-rank3", "f64-rank4", "f64-no-bias",
    "f64-bias-only", "f64-weight-only", "f64-input-only",
    "f64-input-disabled-after-forward", "f64-weight-disabled-after-forward",
    "f64-bias-disabled-after-forward", "f64-bias-enabled-after-forward",
    "f64-input-bias-alias", "f64-strided-input", "f64-strided-weight",
    "f64-zero-input", "f64-zero-output", "f64-retained-clear",
    "f64-generator-restore", "f64-uniform-empty-equal", "f64-uniform-grad-refusal",
    "f64-saved-version-refusal", "f64-constructor-reset",
    "f64-wrong-dtype", "f64-wrong-shape", "f64-input-weight-alias",
)
_ORIGINAL_CASE_NAMES = CASE_NAMES
_ORIGINAL_SCENARIO = scenario
CASE_NAMES = CASE_NAMES + F64_CASE_NAMES


def _float64_scenario(B, name):
    if name not in F64_CASE_NAMES:
        raise ValueError("unknown fixed Float64 Linear case")
    facts, assertions, errors = {}, [], []
    def need(ok, label):
        if not ok:
            raise ValueError("Float64 Linear " + name + ": " + label)
        assertions.append(dict(label=label, passed=True))
    def snap(label, value):
        facts[label] = B.snapshot(value)
        return facts[label]
    def state(label, generator=None):
        facts[label] = B.state(generator)
        return bytes.fromhex(facts[label]["state_hex"])
    def refusal(call, label, status):
        first = B.runtime._session.frames + 1 if B.kind == "native" else None
        try:
            call()
        except Exception as error:
            errors.append(dict(label=label, type=type(error).__name__, text=str(error),
                traceback=traceback.format_exc(), args=repr(error.args),
                notes=list(getattr(error, "__notes__", ())),
                native_status=getattr(error, "status", None),
                native_opcodes=list(getattr(error, "opcodes", ())),
                complete_native_failure_window=None if B.kind != "native" else dict(
                    owner_root=str(next(root for runtime, root in B.runtimes if runtime is B.runtime)),
                    first_frame=first, last_frame=B.runtime._session.frames)))
            need(isinstance(error, RuntimeError), label + " is an actual RuntimeError")
            if B.kind == "native":
                need(error.status == status, "native status for " + label)
            return
        raise ValueError("missing actual native/reference refusal: " + label)
    def tensor(values, shape, grad=False):
        return B.tensor(values, shape, "float64", grad)
    def grad(label, value, expected):
        actual = value.grad
        facts[label + "_present"] = actual is not None
        need((actual is not None) == expected, label + " has the captured/current-leaf expected presence")
        if actual is not None:
            snap(label, actual)
    B.seed(411)
    with warnings.catch_warnings(record=True) as emitted:
        warnings.simplefilter("always")
        if name == "f64-generator-restore":
            generator = B.generator(731)
            prefix = B.empty64((3,))
            B.uniform(prefix, -1.25, 0.75, generator=generator)
            snap("prefix", prefix)
            saved = state("saved", generator)
            clone = generator.clone_state()
            left, right = B.empty64((5,)), B.empty64((5,))
            B.uniform(left, -0.5, 0.875, generator=generator)
            B.uniform(right, -0.5, 0.875, generator=clone)
            need(snap("left", left)["logical_hex"] == snap("right", right)["logical_hex"],
                 "full binary64 Generator clone words agree")
            need(state("left_after", generator) == state("right_after", clone),
                 "two-word-per-double Generator states agree")
            B.restore(saved, generator)
            restored = B.empty64((5,))
            B.uniform(restored, -0.5, 0.875, generator=generator)
            need(snap("restored", restored)["logical_hex"] == facts["left"]["logical_hex"],
                 "complete Generator restoration reproduces every binary64 word")
        elif name == "f64-uniform-empty-equal":
            value = B.empty64((0, 2), requires_grad=True)
            before = snap("empty_before", value)
            old = state("rng_before")
            B.uniform(value, 7.0, 7.0)
            after = snap("empty_after", value)
            need(after["version"] == before["version"] + 1 and after["requires_grad"]
                 and after["storage_identity"] == before["storage_identity"],
                 "empty binary64 uniform preserves leaf Storage and bumps shared Version")
            need(state("rng_after_empty") == old, "empty binary64 uniform consumes zero draws")
            first, second = B.generator(73), B.generator(73)
            a, b = B.empty64((4,)), B.empty64((4,))
            B.uniform(a, -0.0, -0.0, generator=first)
            B.uniform(b, -1.0, 1.0, generator=second)
            need(snap("equal_negative_zero", a)["logical_hex"] == "0000000000000080" * 4,
                 "equal binary64 negative-zero bounds preserve every sign bit")
            snap("ordinary", b)
            need(state("equal_rng", first) == state("ordinary_rng", second),
                 "nonempty constant and ordinary doubles consume the same two draws per element")
        elif name == "f64-uniform-grad-refusal":
            value = tensor([1.0, -0.0], (2,), True)
            before = snap("before", value)
            old = state("rng_before")
            refusal(lambda: B.uniform(value, -1.0, 1.0, no_grad=False),
                    "binary64 leaf uniform without explicit no-grad", 5)
            after = snap("after", value)
            need(after["logical_hex"] == before["logical_hex"] and after["version"] == before["version"],
                 "ordinary binary64 uniform refusal preserves data and Version")
            need(state("rng_after") == old, "ordinary binary64 uniform refusal preserves all Generator bytes")
        elif name == "f64-constructor-reset":
            model = B.linear64(2, 2)
            first, second = snap("weight_before", model.weight), snap("bias_before", model.bias)
            state("initialized_rng")
            weight, bias = model.weight, model.bias
            model.reset_parameters()
            after, other = snap("weight_after", model.weight), snap("bias_after", model.bias)
            need(model.weight is weight and model.bias is bias, "typed reset preserves both registered Parameter objects")
            for a, b, label in ((first, after, "weight"), (second, other, "bias")):
                need(a["dtype"] == b["dtype"] == "float64" and a["storage_identity"] == b["storage_identity"]
                     and b["version"] == a["version"] + 1 and b["requires_grad"] and b["leaf"],
                     label + " binary64 reset preserves Storage and increments shared Version once")
            state("reset_rng")
            x = tensor([1.0, -0.0], (2,), True)
            y = model(x)
            snap("output", y)
            y.backward(tensor([1.0, -1.0], (2,)))
            grad("input_gradient", x, True)
            grad("weight_gradient", model.weight, True)
            grad("bias_gradient", model.bias, True)
        else:
            shape = {"f64-vector": (2,), "f64-rank3": (2, 1, 2),
                     "f64-rank4": (1, 2, 1, 2)}.get(name, (2, 2))
            if name in ("f64-input-bias-alias", "f64-bias-only", "f64-weight-only", "f64-input-only",
                        "f64-input-disabled-after-forward", "f64-weight-disabled-after-forward",
                        "f64-bias-disabled-after-forward", "f64-bias-enabled-after-forward"):
                shape = (2,)
            numbers = [float.fromhex("0x1.0000000001000p+0"), -0.0, 0.5, -0.5]
            if shape == (2,):
                numbers = numbers[:2]
            xgrad = name not in ("f64-bias-only", "f64-weight-only")
            wgrad = name not in ("f64-bias-only", "f64-input-only")
            bgrad = name not in ("f64-weight-only", "f64-input-only", "f64-bias-enabled-after-forward")
            x = tensor(numbers, shape, xgrad)
            weight = tensor([1.0, 0.5, -0.5, 1.0], (2, 2), wgrad)
            bias = None if name == "f64-no-bias" else tensor([0.25, -0.5], (2,), bgrad)
            if name == "f64-input-bias-alias":
                bias = x
            elif name == "f64-input-weight-alias":
                weight = x
            elif name == "f64-strided-input":
                base = tensor(numbers, (2, 2))
                x = base.as_strided((2, 2), (1, 2)).requires_grad_(True)
            elif name == "f64-strided-weight":
                base = tensor([1.0, 0.5, -0.5, 1.0], (2, 2))
                weight = B.nn.Parameter(base.as_strided((2, 2), (1, 2)))
            elif name == "f64-zero-input":
                x = tensor([], (2, 0), True)
                weight = tensor([], (2, 0), True)
            elif name == "f64-zero-output":
                weight = tensor([], (0, 2), True)
                bias = tensor([], (0,), True)
            elif name == "f64-wrong-dtype":
                wrong = B.tensor([1.0, 0.5, -0.5, 1.0], (2, 2), "float32", True)
                before = snap("before", x)
                refusal(lambda: B.affine(x, wrong, bias), "binary64 affine rejects a different weight dtype", 7)
                after = snap("after", x)
                need(before["logical_hex"] == after["logical_hex"] and before["version"] == after["version"],
                     "wrong-dtype refusal preserves original input words and Version")
            elif name == "f64-wrong-shape":
                wrong = tensor([1.0, 2.0, 3.0], (1, 3), True)
                before = snap("before", x)
                refusal(lambda: B.affine(x, wrong, bias), "binary64 affine rejects the inner shape mismatch", 2)
                after = snap("after", x)
                need(before["logical_hex"] == after["logical_hex"] and before["version"] == after["version"],
                     "wrong-shape refusal preserves original input words and Version")
            if name not in ("f64-wrong-dtype", "f64-wrong-shape"):
                snap("input", x)
                snap("weight", weight)
                if bias is not None:
                    snap("bias", bias)
                y = B.affine(x, weight, bias)
                y.retain_grad()
                observed = snap("output", y)
                need(observed["dtype"] == "float64", "affine output is genuine binary64")
                count = observed["numel"]
                seeds = [1.0, -1.0, 0.5, -0.5]
                seed = tensor([seeds[i % 4] for i in range(count)], tuple(observed["shape"]))
                snap("seed", seed)
                if name == "f64-input-disabled-after-forward":
                    x.requires_grad_(False)
                    xgrad = False
                elif name == "f64-weight-disabled-after-forward":
                    weight.requires_grad_(False)
                    wgrad = False
                elif name == "f64-bias-disabled-after-forward":
                    bias.requires_grad_(False)
                    bgrad = False
                elif name == "f64-bias-enabled-after-forward":
                    bias.requires_grad_(True)
                if name == "f64-saved-version-refusal":
                    before = snap("weight_before_write", weight)
                    B.uniform(weight, -0.5, 0.5)
                    after = snap("weight_after_write", weight)
                    need(after["version"] == before["version"] + 1 and after["requires_grad"],
                         "no-grad binary64 mutation increments the Saved shared Version")
                    refusal(lambda: y.backward(seed), "binary64 Saved weight Version mismatch", 6)
                    for label, value in (("input_after_failure", x), ("weight_after_failure", weight),
                                         ("bias_after_failure", bias)):
                        actual = value.grad
                        facts[label + "_present"] = actual is not None
                        if actual is not None:
                            snap(label, actual)
                else:
                    y.backward(seed, retain_graph=name == "f64-retained-clear")
                    grad("input_gradient", x, xgrad)
                    grad("weight_gradient", weight, wgrad)
                    if bias is not None:
                        grad("bias_gradient", bias, bgrad)
                    held = y.grad
                    need(held is not None, "public93 retains the own63291 or original matmul output gradient")
                    retained = snap("retained_output_gradient", held)
                    if name == "f64-retained-clear":
                        y.grad = None
                        need(y.grad is None, "clearing retained binding publishes no new gradient")
                        need(snap("held_after_clear", held)["logical_hex"] == retained["logical_hex"],
                             "held canonical gradient survives clear")
                        y.backward(seed)
                        grad("retained_output_gradient_again", y, True)
                facts["input_requires_grad_after"] = x.requires_grad
                facts["weight_requires_grad_after"] = weight.requires_grad
                facts["bias_requires_grad_after"] = None if bias is None else bias.requires_grad
    warnings_complete = [dict(category=w.category.__name__, category_module=w.category.__module__,
        text=str(w.message), filename=w.filename, lineno=w.lineno) for w in emitted]
    need(not warnings_complete, "no implicit nonleaf gradient warning or suppressed warning")
    return dict(schema="heptatorch.linear.actual-scenario.v1",
        status="PASS_FINITE_ACTUAL_LINEAR_GENERATOR_SCENARIO", id=name, backend=B.kind,
        facts=facts, assertions=assertions, errors=errors, complete_warnings=warnings_complete)


def scenario(B, name):
    if name in F64_CASE_NAMES:
        return _float64_scenario(B, name)
    return _ORIGINAL_SCENARIO(B, name)
