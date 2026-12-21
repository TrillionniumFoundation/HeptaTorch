"""Finite F64 mean/MSE observations for the existing private fixed-Torch worker.

This module is SOURCE only until its caller executes it. It does not install or
admit Torch, run native HIA, compare against a JavaScript oracle, or qualify an
image. The parent worker must retain its complete wheel/environment/process
provenance and compare actual native output with these actual observations.
"""
import math
import struct
import sys
import traceback

TORCH_GIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
POPULATION_SCHEMA = "heptatorch.f64-mean-mse.fixed-torch-source-cases.v1"


def _require(value, label):
    if not value:
        raise ValueError(label)


def _f64(word):
    _require(isinstance(word, str) and len(word) == 16
             and all(c in "0123456789abcdef" for c in word), "binary64 word")
    return struct.unpack("<d", int(word, 16).to_bytes(8, "little"))[0]


def _tensor(torch, specification):
    shape = specification["shape"]
    words = specification["words"]
    _require(isinstance(shape, list) and len(shape) <= 4
             and all(type(n) is int and n >= 0 for n in shape), "rank/shape")
    _require(math.prod(shape) == len(words), "complete tensor word count")
    _require(type(specification["requires_grad"]) is bool, "requires_grad bool")
    for word in words:
        _f64(word)  # Validate lexeme; construct from the original bytes below.
    if words:
        payload = bytearray(b"".join(int(word, 16).to_bytes(8, "little")
                                   for word in words))
        value = torch.frombuffer(payload, dtype=torch.float64).clone().reshape(shape)
    else:
        value = torch.empty(shape, dtype=torch.float64, device="cpu")
    transform = specification.get("transform")
    if transform is not None:
        _require(set(transform) == {"op", "dims"} and transform["op"] == "transpose",
                 "only explicit transpose reference")
        first, second = transform["dims"]
        _require(type(first) is int and type(second) is int
                 and 0 <= first < len(shape) and 0 <= second < len(shape),
                 "transpose dimensions")
        value = value.transpose(first, second)
    value = value.detach()
    value.requires_grad_(specification["requires_grad"])
    _require(value.device.type == "cpu" and value.dtype == torch.float64
             and value.is_leaf, "fresh F64 CPU leaf")
    return value


def _observe(torch, value):
    if value is None:
        return None
    raw = bytes(value.detach().contiguous().reshape(-1).view(torch.uint8).tolist())
    result = {
        "dtype": str(value.dtype),
        "shape": list(value.shape),
        "stride": list(value.stride()),
        "storage_offset_decimal": str(value.storage_offset()),
        "version_decimal": str(value._version),
        "numel": value.numel(),
        "element_size": value.element_size(),
        "requires_grad": bool(value.requires_grad),
        "is_leaf": bool(value.is_leaf),
        "logical_contiguous_raw_hex": raw.hex(),
    }
    if value.dtype == torch.float64:
        _require(len(raw) == value.numel() * 8, "complete F64 observation")
        result["words"] = [
            format(int.from_bytes(raw[i:i + 8], "little"), "016x")
            for i in range(0, len(raw), 8)
        ]
    return result


def _error(error):
    return {
        "type_module": type(error).__module__,
        "type_name": type(error).__qualname__,
        "message": str(error),
        "repr": repr(error),
        "complete_traceback": traceback.format_exc(),
    }


def _single(torch, case):
    source = _tensor(torch, case["input"])
    target = None
    if case["operation"] == "mse_mean":
        alias = case.get("target_alias")
        if alias == "same_tensor":
            target = source
        elif alias == "detached_shared_version_leaf":
            target = source.detach().requires_grad_(True)
        else:
            _require(alias is None, "known alias mode")
            target = _tensor(torch, case["target"])
        _require(source.shape == target.shape, "no broadcast in this population")
    before = {"input": _observe(torch, source), "target": _observe(torch, target)}
    if case["operation"] == "mean":
        output = source.mean()
    else:
        _require(case["operation"] == "mse_mean", "known single operation")
        output = torch.nn.functional.mse_loss(source, target, reduction="mean")
    result = {
        "ordinal": case["ordinal"], "id": case["id"],
        "native_scope": case["native_scope"],
        "complete_before": before,
        "forward": _observe(torch, output),
        "input_is_target": target is source,
        "mutation": None, "backward_error": None,
    }
    mutation = case.get("mutation")
    if mutation is not None:
        destination = source if mutation["target"] == "input" else target
        _require(destination is not None, "mutation destination exists")
        replacement = _tensor(torch, {"shape": list(destination.shape),
                                      "words": mutation["words"],
                                      "requires_grad": False})
        versions_before = [str(source._version),
                           None if target is None else str(target._version)]
        with torch.no_grad():
            destination.copy_(replacement)
        result["mutation"] = {
            "target": mutation["target"],
            "versions_before_decimal": versions_before,
            "versions_after_decimal": [str(source._version),
                                      None if target is None else str(target._version)],
            "complete_input_after": _observe(torch, source),
            "complete_target_after": _observe(torch, target),
        }
    expected = case["expected_outcome"]
    if expected == "observe_forward_no_backward":
        _require(not output.requires_grad, "no-grad output must remain untracked")
        result["status"] = "OBSERVED_FORWARD_ONLY"
    else:
        seed = _tensor(torch, {"shape": [], "words": [case["seed_word"]],
                               "requires_grad": False})
        result["seed"] = _observe(torch, seed)
        try:
            output.backward(seed)
        except Exception as error:
            result["backward_error"] = _error(error)
            if expected != "observe_saved_version_error":
                result["status"] = "UNEXPECTED_BACKWARD_ERROR"
            elif not isinstance(error, RuntimeError) or (
                    "modified by an inplace operation" not in str(error)):
                result["status"] = "UNEXPECTED_BACKWARD_ERROR"
            else:
                result["status"] = "OBSERVED_SAVED_VERSION_ERROR"
        else:
            result["status"] = ("MISSING_EXPECTED_SAVED_VERSION_ERROR"
                                if expected == "observe_saved_version_error"
                                else "OBSERVED_FORWARD_AND_BACKWARD")
    # Only leaf .grad is accessed; no non-leaf warning is suppressed.
    result["input_gradient"] = _observe(torch, source.grad)
    result["target_gradient"] = None if target is None else _observe(torch, target.grad)
    if result["status"] == "OBSERVED_SAVED_VERSION_ERROR":
        if source.grad is not None or (target is not None and target.grad is not None):
            result["status"] = "UNEXPECTED_PARTIAL_GRADIENT_BEFORE_SAVED_ERROR"
    return result


def _optimizer_state(torch, optimizer, parameter):
    state = optimizer.state[parameter]
    _require(set(state) == {"step", "exp_avg", "exp_avg_sq"},
             "complete fixed non-AMSGrad AdamW state")
    return {name: _observe(torch, state[name]) for name in sorted(state)}


def _training(torch, case):
    weight = torch.nn.Parameter(_tensor(torch, case["weight"]))
    bias = torch.nn.Parameter(_tensor(torch, case["bias"]))
    options = case["optimizer"]
    _require(options["kind"] == "AdamW", "fixed optimizer")
    optimizer = torch.optim.AdamW(
        [weight, bias],
        lr=_f64(options["lr_word"]),
        betas=(_f64(options["beta1_word"]), _f64(options["beta2_word"])),
        eps=_f64(options["epsilon_word"]),
        weight_decay=_f64(options["weight_decay_word"]),
        amsgrad=options["amsgrad"], maximize=options["maximize"],
        foreach=options["foreach"], capturable=options["capturable"],
        differentiable=options["differentiable"], fused=options["fused"],
    )
    _require(len(case["steps"]) == 2, "exactly two training steps")
    steps = []
    for ordinal, step in enumerate(case["steps"]):
        optimizer.zero_grad(set_to_none=True)
        source = _tensor(torch, step["input"])
        target = _tensor(torch, step["target"])
        before = {"weight": _observe(torch, weight), "bias": _observe(torch, bias)}
        prediction = torch.nn.functional.linear(source, weight, bias)
        prediction.retain_grad()
        _require(prediction.shape == target.shape, "training no broadcast")
        loss = torch.nn.functional.mse_loss(prediction, target, reduction="mean")
        loss.backward()
        row = {
            "ordinal": ordinal, "parameters_before": before,
            "input": _observe(torch, source), "target": _observe(torch, target),
            "prediction": _observe(torch, prediction), "loss": _observe(torch, loss),
            "input_gradient": _observe(torch, source.grad),
            "target_gradient": _observe(torch, target.grad),
            "retained_prediction_gradient": _observe(torch, prediction.grad),
            "weight_gradient": _observe(torch, weight.grad),
            "bias_gradient": _observe(torch, bias.grad),
        }
        optimizer.step()
        row["parameters_after"] = {"weight": _observe(torch, weight),
                                   "bias": _observe(torch, bias)}
        row["optimizer_state_after"] = {
            "weight": _optimizer_state(torch, optimizer, weight),
            "bias": _optimizer_state(torch, optimizer, bias),
        }
        steps.append(row)
    return {"ordinal": case["ordinal"], "id": case["id"],
            "native_scope": case["native_scope"],
            "status": "OBSERVED_TWO_COMPLETE_TRAINING_STEPS",
            "complete_steps": steps}


def collect_fixed_torch_cases(torch, population, complete_parent_environment_provenance):
    """Call only inside the existing admitted private fixed-wheel worker.

    The provenance argument is retained verbatim as evidence. This observer does
    not validate it or turn it into admission. Parent supervision remains required.
    """
    _require(sys.byteorder == "little", "fixed little-endian CPU byte observer")
    _require(torch.version.git_version == TORCH_GIT, "exact fixed Torch git version")
    _require(population["schema"] == POPULATION_SCHEMA
             and population["fixed_Torch_git_commit"] == TORCH_GIT,
             "fixed population identity fields")
    _require(population["case_count"] == 21 and len(population["cases"]) == 21,
             "complete 21-case population")
    _require([row["ordinal"] for row in population["cases"]] == list(range(21)),
             "exact complete population order")
    _require(len({row["id"] for row in population["cases"]}) == 21, "unique cases")
    observations = []
    fatal = None
    for case in population["cases"]:
        try:
            row = (_training(torch, case)
                   if case["operation"] == "linear_mse_adamw_two_steps"
                   else _single(torch, case))
        except Exception as error:
            fatal = {"ordinal": case["ordinal"], "id": case["id"],
                     "complete_error": _error(error)}
            break
        observations.append(row)
        if row["status"].startswith(("UNEXPECTED_", "MISSING_")):
            break
    expected_statuses = {"OBSERVED_FORWARD_ONLY", "OBSERVED_FORWARD_AND_BACKWARD",
                         "OBSERVED_SAVED_VERSION_ERROR",
                         "OBSERVED_TWO_COMPLETE_TRAINING_STEPS"}
    complete = (fatal is None and len(observations) == 21
                and all(row["status"] in expected_statuses for row in observations))
    return {
        "schema": "heptatorch.f64-mean-mse.fixed-torch-observations.v1",
        "status": ("COMPLETE_FIXED_TORCH_OBSERVATIONS_ONLY" if complete
                   else "FAILED_FIXED_TORCH_OBSERVATION"),
        "complete": complete, "torch_git_version": torch.version.git_version,
        "torch_version": str(torch.__version__),
        "CPU_capability": torch.backends.cpu.get_cpu_capability(),
        "num_threads": torch.get_num_threads(),
        "complete_Torch_configuration": torch.__config__.show(),
        "complete_parent_environment_provenance": complete_parent_environment_provenance,
        "complete_population": population, "complete_observations": observations,
        "fatal_error": fatal, "native_executed_by_observer": False,
        "numeric_qualified_by_observer": False,
        "wheel_or_environment_admitted_by_observer": False,
        "original_135_or_126_populations_replaced": False,
    }
