"""Observe the fifteen native MSE cases from the unchanged fixed21 population.

Use only inside the source-owned installed worker. Runtime construction, image
admission, complete process/stream custody and comparison remain the parent
worker's obligations. Every Tensor operation below uses the same native Owner.
"""
import math
import struct
import traceback

SCHEMA = "heptatorch.f64-mean-mse.fixed-torch-source-cases.v1"
GIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
SCOPE = "CURRENT_CONTIGUOUS_F64_MSE_CANDIDATE"
NATIVE_ORDINALS = tuple(range(5, 19)) + (20,)


def _need(value, message):
    if not value:
        raise ValueError(message)


def _f64(word):
    _need(type(word) is str and len(word) == 16
          and all(c in "0123456789abcdef" for c in word), "exact binary64 word")
    return struct.unpack("<d", bytes.fromhex(word)[::-1])[0]


def _error(error):
    return dict(type_module=type(error).__module__,
                type_name=type(error).__qualname__, message=str(error),
                repr=repr(error), complete_traceback="".join(traceback.format_exception(type(error), error, error.__traceback__)),
                native_status=getattr(error, "status", None),
                native_opcodes=list(getattr(error, "opcodes", ())),
                notes=list(getattr(error, "__notes__", [])))


class Owned:
    def __init__(self):
        self.values = {}
        self.optimizers = []

    def keep(self, value):
        if value is not None:
            self.values.setdefault(id(value), value)
        return value

    def close(self, primary):
        secondary = []
        first = None
        for value in list(reversed(self.optimizers)) + list(reversed(list(self.values.values()))):
            try:
                value.close()
            except BaseException as error:
                secondary.append(_error(error))
                if primary is not None:
                    primary.add_note("MSE observation cleanup also failed: " + repr(error))
                elif first is None:
                    first = error
        if first is not None:
            for other in secondary[1:]:
                first.add_note("additional cleanup: " + repr(other))
            raise first
        return secondary


def _tensor(runtime, owned, spec):
    shape, words = spec["shape"], spec["words"]
    _need(type(shape) is list and len(shape) <= 4
          and all(type(n) is int and n >= 0 for n in shape), "exact low-rank shape")
    _need(math.prod(shape) == len(words), "every original word is present")
    _need(type(spec["requires_grad"]) is bool and "transform" not in spec,
          "contiguous candidate; no hidden reference transform")
    for word in words:
        _f64(word)
    raw = b"".join(bytes.fromhex(word)[::-1] for word in words)
    return owned.keep(runtime.from_bytes(
        raw, tuple(shape), dtype=runtime._dtypes.float64,
        requires_grad=spec["requires_grad"]))


def _observe(runtime, value):
    if value is None:
        return None
    first_frame = runtime._session.frames + 1
    fact = runtime._metadata(value)
    raw = value.to_bytes()
    last_frame = runtime._session.frames
    _need(len(raw) == fact["numel"] * fact["dtype_width"], "complete native logical bytes")
    names = {0: "torch.float32", 4: "torch.float64"}
    _need(fact["dtype_code"] in names, "F32 step or F64 values")
    result = dict(dtype=names[fact["dtype_code"]], shape=list(fact["shape"]),
                  stride=list(fact["strides"]),
                  storage_offset_decimal=str(fact["storage_offset"]),
                  version_decimal=str(fact["version"]), numel=fact["numel"],
                  element_size=fact["dtype_width"],
                  requires_grad=bool(fact["requires_grad"]),
                  is_leaf=bool(fact["is_leaf"]),
                  logical_contiguous_raw_hex=raw.hex(),
                  complete_native_metadata=fact,
                  complete_native_wire=dict(owner_root=str(runtime._journal),
                      tensor_identity=str(value._handle),
                      query_first_frame=first_frame, query_last_frame=last_frame))
    if fact["dtype_code"] == 4:
        result["words"] = [format(int.from_bytes(raw[i:i+8], "little"), "016x")
                           for i in range(0, len(raw), 8)]
    return result


def _default_f32(runtime):
    # Exact existing Backend.default_scalar_dtype_locked getter; no setter.
    with runtime._lock:
        runtime._check_open()
        row, = runtime._exchange_locked([(60081,)])
        _need(row["value"] == 0 and not row["payload"],
              "this case starts/ends with the original native F32 scalar default")
    return dict(opcode=60081, dtype_code=0, payload_hex="")


def _gradient(runtime, owned, value):
    return _observe(runtime, owned.keep(value.grad))


def _single(api, runtime, owned, case):
    source = _tensor(runtime, owned, case["input"])
    alias = case.get("target_alias")
    if alias == "same_tensor":
        target = source
    elif alias == "detached_shared_version_leaf":
        target = owned.keep(source.detach())
        target.requires_grad_(True)
    else:
        _need(alias is None, "known alias mode")
        target = _tensor(runtime, owned, case["target"])
    before = dict(input=_observe(runtime, source), target=_observe(runtime, target))
    output = owned.keep(runtime.mse_loss(source, target))
    after = dict(input=_observe(runtime, source), target=_observe(runtime, target))
    for name in ("input", "target"):
        _need({key: value for key, value in after[name].items() if key != "complete_native_wire"}
              == {key: value for key, value in before[name].items() if key != "complete_native_wire"},
              "MSE forward leaves complete source values and metadata unchanged")
    result = dict(ordinal=case["ordinal"], id=case["id"], native_scope=case["native_scope"],
                  complete_before=before, forward=_observe(runtime, output),
                  input_is_target=target is source, mutation=None, backward_error=None,
                  native_source_stability=dict(complete_after=after))
    mutation = case.get("mutation")
    if mutation is not None:
        destination = source if mutation["target"] == "input" else target
        replacement = _tensor(runtime, owned, dict(
            shape=list(destination.shape), words=mutation["words"], requires_grad=False))
        vb = [str(runtime._metadata(source)["version"]),
              str(runtime._metadata(target)["version"])]
        destination.copy_(replacement, no_grad=True)
        result["mutation"] = dict(
            target=mutation["target"], versions_before_decimal=vb,
            versions_after_decimal=[str(runtime._metadata(source)["version"]),
                                    str(runtime._metadata(target)["version"])],
            complete_input_after=_observe(runtime, source),
            complete_target_after=_observe(runtime, target))
    expected = case["expected_outcome"]
    if expected == "observe_forward_no_backward":
        _need(not output.requires_grad, "no-grad output remains untracked")
        result["status"] = "OBSERVED_FORWARD_ONLY"
    else:
        seed = _tensor(runtime, owned, dict(shape=[], words=[case["seed_word"]], requires_grad=False))
        result["seed"] = _observe(runtime, seed)
        first_frame = runtime._session.frames + 1
        try:
            output.backward(seed)
        except Exception as error:
            result["backward_error"] = _error(error)
            result["backward_error"]["complete_native_failure_window"] = dict(
                owner_root=str(runtime._journal), first_frame=first_frame,
                last_frame=runtime._session.frames)
            result["status"] = (
                "OBSERVED_SAVED_VERSION_ERROR"
                if expected == "observe_saved_version_error"
                and isinstance(error, api.NativeError) and error.status == 6
                and result["backward_error"]["native_opcodes"] == [57]
                else "UNEXPECTED_BACKWARD_ERROR")
        else:
            result["status"] = ("MISSING_EXPECTED_SAVED_VERSION_ERROR"
                                if expected == "observe_saved_version_error"
                                else "OBSERVED_FORWARD_AND_BACKWARD")
    result["input_gradient"] = _gradient(runtime, owned, source)
    result["target_gradient"] = _gradient(runtime, owned, target)
    if result["status"] == "OBSERVED_SAVED_VERSION_ERROR":
        if result["input_gradient"] is not None or result["target_gradient"] is not None:
            result["status"] = "UNEXPECTED_PARTIAL_GRADIENT_BEFORE_SAVED_ERROR"
    return result


def _state(runtime, owned, optimizer, parameter):
    state = optimizer.state[parameter]
    _need(set(state) == {"step", "exp_avg", "exp_avg_sq"}, "whole non-AMSGrad state")
    result = {name: _observe(runtime, owned.keep(state[name])) for name in sorted(state)}
    _need(result["step"]["dtype"] == "torch.float32"
          and result["step"]["shape"] == [], "independent lazy scalar-step policy")
    return result


def _training(api, runtime, owned, case):
    weight = owned.keep(api.nn.Parameter(_tensor(runtime, owned, case["weight"])))
    bias = owned.keep(api.nn.Parameter(_tensor(runtime, owned, case["bias"])))
    o = case["optimizer"]
    _need(o["kind"] == "AdamW", "fixed original optimizer")
    optimizer = api.optim.AdamW(
        [weight, bias], lr=_f64(o["lr_word"]),
        betas=(_f64(o["beta1_word"]), _f64(o["beta2_word"])),
        eps=_f64(o["epsilon_word"]), weight_decay=_f64(o["weight_decay_word"]),
        amsgrad=o["amsgrad"], maximize=o["maximize"], foreach=o["foreach"],
        capturable=o["capturable"], differentiable=o["differentiable"], fused=o["fused"])
    owned.optimizers.append(optimizer)
    _need(len(case["steps"]) == 2, "two original steps")
    steps = []
    for ordinal, step in enumerate(case["steps"]):
        optimizer.zero_grad(set_to_none=True)
        source = _tensor(runtime, owned, step["input"])
        target = _tensor(runtime, owned, step["target"])
        before = dict(weight=_observe(runtime, weight), bias=_observe(runtime, bias))
        prediction = owned.keep(runtime.linear(source, weight, bias))
        prediction.retain_grad()
        loss = owned.keep(runtime.mse_loss(prediction, target))
        loss.backward()
        row = dict(
            ordinal=ordinal, parameters_before=before,
            input=_observe(runtime, source), target=_observe(runtime, target),
            prediction=_observe(runtime, prediction), loss=_observe(runtime, loss),
            input_gradient=_gradient(runtime, owned, source),
            target_gradient=_gradient(runtime, owned, target),
            retained_prediction_gradient=_gradient(runtime, owned, prediction),
            weight_gradient=_gradient(runtime, owned, weight),
            bias_gradient=_gradient(runtime, owned, bias))
        optimizer.step()
        row["parameters_after"] = dict(weight=_observe(runtime, weight), bias=_observe(runtime, bias))
        row["optimizer_state_after"] = dict(
            weight=_state(runtime, owned, optimizer, weight),
            bias=_state(runtime, owned, optimizer, bias))
        steps.append(row)
    return dict(ordinal=case["ordinal"], id=case["id"], native_scope=case["native_scope"],
                status="OBSERVED_TWO_COMPLETE_TRAINING_STEPS", complete_steps=steps)


def collect_native_mse_cases(api, runtime, population, complete_parent_environment_provenance):
    _need(population["schema"] == SCHEMA
          and population["fixed_Torch_git_commit"] == GIT
          and population["case_count"] == 21 and len(population["cases"]) == 21
          and [c["ordinal"] for c in population["cases"]] == list(range(21)),
          "entire unchanged fixed21 population")
    selected = [c for c in population["cases"] if c["native_scope"] == SCOPE]
    _need(tuple(c["ordinal"] for c in selected) == NATIVE_ORDINALS,
          "exact 15 native candidates; five mean and one strided case remain reference-only")
    _need(isinstance(runtime, api.Runtime) and runtime._spec.get("f64_mse_mean") is not None,
          "the real same-image admitted Runtime with its MSE source profile")
    runtime._recheck()
    observations, cleanup_records = [], []
    fatal = None
    for case in selected:
        owned = Owned()
        primary = None
        row = None
        try:
            default_before = _default_f32(runtime)
            row = (_training(api, runtime, owned, case)
                   if case["operation"] == "linear_mse_adamw_two_steps"
                   else _single(api, runtime, owned, case))
            row["native_default_before"] = default_before
            row["native_default_after"] = _default_f32(runtime)
            observations.append(row)
        except BaseException as error:
            primary = error
            fatal = dict(ordinal=case["ordinal"], id=case["id"], complete_error=_error(error))
        finally:
            try:
                secondary = owned.close(primary)
                cleanup_records.append(dict(ordinal=case["ordinal"], secondary=secondary))
            except BaseException as cleanup:
                cleanup_records.append(dict(ordinal=case["ordinal"], secondary=[_error(cleanup)]))
                if fatal is None:
                    fatal = dict(ordinal=case["ordinal"], id=case["id"], complete_error=_error(cleanup))
        if primary is not None:
            fatal["complete_error"] = _error(primary)
        if fatal is not None or row["status"].startswith(("UNEXPECTED_", "MISSING_")):
            break
    expected_statuses = {"OBSERVED_FORWARD_ONLY", "OBSERVED_FORWARD_AND_BACKWARD",
                         "OBSERVED_SAVED_VERSION_ERROR", "OBSERVED_TWO_COMPLETE_TRAINING_STEPS"}
    complete = (fatal is None and len(observations) == 15
                and all(row["status"] in expected_statuses for row in observations))
    if complete:
        runtime._recheck()
    return dict(
        schema="heptatorch.f64-mse.native-observations.v1",
        status="COMPLETE_NATIVE_OBSERVATIONS_ONLY" if complete else "FAILED_NATIVE_OBSERVATION",
        complete=complete, complete_population=population,
        complete_observations=observations, fatal_error=fatal, cleanup=cleanup_records,
        explicit_reference_only=[c for c in population["cases"] if c["native_scope"] != SCOPE],
        complete_parent_environment_provenance=complete_parent_environment_provenance,
        native_source=runtime._proof["source"], native_image=runtime._proof["native"],
        numeric_qualified_by_observer=False, image_admitted_by_observer=False,
        original_135_or_126_populations_replaced=False)
