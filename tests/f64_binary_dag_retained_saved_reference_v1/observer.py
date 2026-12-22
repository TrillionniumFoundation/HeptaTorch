"""Two fixed-Torch retained-root/deep-Saved observations.

SOURCE only until collect_reference is called inside the existing private
reference worker. The caller owns actual wheel/environment/process custody,
the original eleven provenance predicates, complete output persistence, EOF,
and timeout enforcement. This module creates no installation or qualification.
It neither imports torch nor runs an experiment at import time.
"""
import os
import traceback

FIXED_GIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
EXPECTED_SEED_WORD = "3ff0000000000000"
VERSION_ERROR_PREFIX = (
    "one of the variables needed for gradient computation has been "
    "modified by an inplace operation"
)


def _need(condition, label):
    if not condition:
        raise ValueError(label)


def _error(error):
    return dict(
        type=type(error).__qualname__,
        message=str(error),
        complete_traceback="".join(traceback.format_exception(
            type(error), error, error.__traceback__)),
    )


def _value(torch, value):
    if value is None:
        return None
    _need(value.dtype is torch.float64 and value.device.type == "cpu",
          "complete CPU F64 observation")
    words = value.detach().contiguous().reshape(-1).view(torch.int64).tolist()
    return dict(
        shape=list(value.shape),
        strides=list(value.stride()),
        storage_offset=int(value.storage_offset()),
        dtype=str(value.dtype),
        device=str(value.device),
        words=[format(int(word) & ((1 << 64) - 1), "016x") for word in words],
        version=int(value._version),
        storage_identity_process_local=int(value.untyped_storage()._cdata),
    )


def _tensor(torch, value):
    fact = _value(torch, value)
    fact.update(
        requires_grad=bool(value.requires_grad),
        is_leaf=bool(value.is_leaf),
        retains_grad=bool(value.retains_grad),
    )
    # Do not read non-retained intermediate .grad and manufacture a warning.
    observe_grad = value.is_leaf or value.retains_grad
    fact["gradient_observed"] = bool(observe_grad)
    fact["gradient"] = _value(torch, value.grad) if observe_grad else None
    return fact


def _snapshot(torch, tensors, row, stage):
    answer = {}
    for name, tensor in tensors.items():
        try:
            answer[name] = _tensor(torch, tensor)
        except BaseException as error:
            complete = _error(error)
            answer[name] = dict(observation_failed=True, complete_error=complete)
            row["secondary"].append(dict(
                stage=stage + ":" + name, complete_error=complete))
    return answer


def _case(torch, case_id, instrumented, retained):
    row = dict(
        case_id=case_id, instrumented=instrumented, status="ENTERED",
        before=None, after_mutation=None, after_backward=None,
        backward_returned=False, backward_exception=None,
        events=[], secondary=[], hook_handles_removed=False,
    )
    retained["observations"].append(row)
    handles = []
    tensors = {}
    primary = None
    try:
        # Values, shape, dtype, and construction order are identical in both
        # experiments. The MSE experiment adds only the explicit target/root.
        a = torch.tensor(2.0, dtype=torch.float64, device="cpu",
                         requires_grad=True)
        b = torch.tensor(3.0, dtype=torch.float64, device="cpu",
                         requires_grad=True)
        c = torch.tensor(5.0, dtype=torch.float64, device="cpu",
                         requires_grad=True)
        u = a * b
        y = u + c
        tensors.update(a=a, b=b, c=c, u=u, y=y)
        if case_id == "direct_binary_root":
            root = y
        else:
            _need(case_id == "mse_root_over_same_binary_graph", "exact case")
            target = torch.tensor(4.0, dtype=torch.float64, device="cpu",
                                  requires_grad=True)
            root = torch.nn.functional.mse_loss(y, target, reduction="mean")
            tensors["target"] = target
        tensors["root"] = root
        seed = torch.tensor(1.0, dtype=torch.float64, device="cpu")
        tensors["seed"] = seed
        root.retain_grad()
        row["before"] = _snapshot(torch, tensors, row, "before")
        with torch.no_grad():
            a.copy_(torch.tensor(9.0, dtype=torch.float64, device="cpu"))
        row["after_mutation"] = _snapshot(torch, tensors, row, "after-mutation")
        _need(row["after_mutation"]["a"]["version"]
              == row["before"]["a"]["version"] + 1,
              "exactly one real version increment")
        _need(all(tensors[name].grad is None
                  for name in ("a", "b", "c", "root")),
              "fresh leaf and retained-root gradients")

        def event(stage, **payload):
            entry = dict(index=len(row["events"]), stage=stage, **payload)
            row["events"].append(entry)
            entry["complete_state"] = _snapshot(torch, tensors, row, stage)
            return entry

        if instrumented:
            # Hooks return None and never replace a gradient. The uninstrumented
            # run remains the primary observation; this is a tracing companion.
            node_objects = []
            for label, tensor in (("root", root), ("y", y), ("u", u)):
                node = tensor.grad_fn
                if any(node is previous for previous in node_objects):
                    continue
                node_objects.append(node)

                def pre_hook(grad_outputs, label=label):
                    entry = event("node-pre:" + label)
                    try:
                        entry["incoming"] = [
                            _value(torch, grad) for grad in grad_outputs]
                    except BaseException as error:
                        row["secondary"].append(dict(
                            stage="trace-node-pre:" + label,
                            complete_error=_error(error)))
                    return None

                def post_hook(grad_inputs, grad_outputs, label=label):
                    entry = event("node-post:" + label)
                    try:
                        entry["outgoing"] = [
                            _value(torch, grad) for grad in grad_inputs]
                        entry["incoming"] = [
                            _value(torch, grad) for grad in grad_outputs]
                    except BaseException as error:
                        row["secondary"].append(dict(
                            stage="trace-node-post:" + label,
                            complete_error=_error(error)))
                    return None

                handles.append(node.register_prehook(pre_hook))
                handles.append(node.register_hook(post_hook))

            for label in ("a", "b", "c", "target"):
                if label not in tensors:
                    continue

                def leaf_hook(gradient, label=label):
                    entry = event("leaf-gradient:" + label)
                    try:
                        entry["incoming"] = _value(torch, gradient)
                    except BaseException as error:
                        row["secondary"].append(dict(
                            stage="trace-leaf:" + label,
                            complete_error=_error(error)))
                    return None

                def post_accumulate(tensor, label=label):
                    event("leaf-post-accumulate:" + label)
                    return None

                handles.append(tensors[label].register_hook(leaf_hook))
                handles.append(tensors[label].register_post_accumulate_grad_hook(
                    post_accumulate))
        event("before-backward")
        try:
            root.backward(gradient=seed, retain_graph=False, create_graph=False)
            row["backward_returned"] = True
            event("backward-return")
        except BaseException as error:
            # Preserve every exception; only classify after full observations.
            row["backward_exception"] = _error(error)
            event("backward-exception", complete_error=row["backward_exception"])
        finally:
            row["after_backward"] = _snapshot(
                torch, tensors, row, "after-backward")
        row["status"] = "COMPLETE_REFERENCE_OBSERVATION"
    except BaseException as error:
        primary = error
        row["status"] = "FAILED_SETUP_OR_OBSERVATION"
        row["primary"] = _error(error)
    finally:
        if tensors and row["after_backward"] is None:
            row["after_backward"] = _snapshot(
                torch, tensors, row, "failure-final-observation")
        for handle in reversed(handles):
            try:
                handle.remove()
            except BaseException as error:
                row["secondary"].append(dict(
                    stage="remove-trace-hook", complete_error=_error(error)))
        row["hook_handles_removed"] = not any(
            item["stage"] == "remove-trace-hook" for item in row["secondary"])
    if primary is not None:
        raise primary.with_traceback(primary.__traceback__)
    error = row["backward_exception"]
    root_fact = row["after_backward"].get("root", {})
    gradient = root_fact.get("gradient")
    row["source_derived_expectation"] = dict(
        origin="fixed-source derivation, not a prior executed Torch result",
        expected_error_observed=bool(
            error and error["type"] == "RuntimeError"
            and VERSION_ERROR_PREFIX in error["message"]),
        retained_root_seed_observed=bool(
            gradient and gradient.get("shape") == []
            and gradient.get("words") == [EXPECTED_SEED_WORD]),
        leaf_gradients_are_complete_observations_without_assumed_order=True,
        exact_exception_and_trace_preserved=True,
    )
    row["diagnostic_complete"] = not row["secondary"]
    return row


def _numeric_projection(row):
    result = {}
    for name, fact in row["after_backward"].items():
        if fact.get("observation_failed"):
            result[name] = fact
            continue
        gradient = fact["gradient"]
        result[name] = dict(
            shape=fact["shape"], words=fact["words"], version=fact["version"],
            gradient_observed=fact["gradient_observed"],
            gradient=None if gradient is None else dict(
                shape=gradient["shape"], words=gradient["words"]),
        )
    error = row["backward_exception"]
    return dict(
        tensors=result,
        exception=None if error is None else dict(
            type=error["type"], message=error["message"]),
        backward_returned=row["backward_returned"],
    )


def collect_reference(torch, provenance, retained):
    """Execute inside the original admitted fixed-wheel process.

    retained must be a fresh caller-owned dict. The caller must save it even if
    this function raises and must run the original private finish/read checks.
    No unverified provenance file or replacement wheel is accepted here.
    """
    _need(type(retained) is dict and not retained,
          "fresh caller-owned complete reference retention")
    retained.update(
        schema="heptatorch.f64-binary-dag.retained-deep-saved-reference.v1",
        status="ENTERED", observations=[], comparisons=[], secondary=[],
        complete_original_provenance=provenance,
        fixed_torch_git=FIXED_GIT, actual_torch_executed=False,
        native_executed=False, numerical_qualification=False,
    )
    before_dtype = before_threads = None
    primary = None
    try:
        checks = provenance.get("checks")
        _need(provenance.get("status") == "PASS"
              and type(checks) is dict and len(checks) == 11
              and all(type(value) is bool and value
                      for value in checks.values()),
              "complete original eleven private provenance predicates")
        _need(torch.version.git_version == FIXED_GIT,
              "exact admitted fixed-wheel source commit")
        _need(os.environ.get("ATEN_CPU_CAPABILITY") == "avx2",
              "unchanged original custody AVX2 initialization")
        capability = torch.backends.cpu.get_cpu_capability()
        _need(capability == torch._C._get_cpu_capability() == "AVX2",
              "public/private AVX2 capability")
        _need(torch.is_grad_enabled(), "ordinary autograd enabled")
        before_dtype = torch.get_default_dtype()
        before_threads = torch.get_num_threads()
        torch.set_num_threads(1)
        torch.set_default_dtype(torch.float32)
        _need(torch.get_num_threads() == 1
              and torch.get_default_dtype() is torch.float32,
              "fixed single-thread and F32 defaults")
        retained["profile"] = dict(
            num_threads=1, default_dtype="torch.float32",
            capability=capability,
            multithreading_enabled=bool(
                torch.autograd.is_multithreading_enabled()),
            complete_torch_configuration=torch.__config__.show(),
            wheel_and_process_admission_owned_by_original_caller=True,
        )
        for case_id in (
                "direct_binary_root", "mse_root_over_same_binary_graph"):
            retained["actual_torch_executed"] = True
            plain = _case(torch, case_id, False, retained)
            traced = _case(torch, case_id, True, retained)
            retained["comparisons"].append(dict(
                case_id=case_id,
                only_numeric_and_error_type_message_projection=True,
                full_original_observations_retained=True,
                trace_companion_matches_uninstrumented=(
                    _numeric_projection(plain) == _numeric_projection(traced)),
            ))
        retained["status"] = "COMPLETE_REFERENCE_DIAGNOSTIC_PENDING_RESTORATION"
    except BaseException as error:
        primary = error
        retained["primary"] = _error(error)
        retained["status"] = "FAILED_REFERENCE_DIAGNOSTIC"
    finally:
        restores = []
        if before_dtype is not None:
            restores.append(("default-dtype",
                             lambda: torch.set_default_dtype(before_dtype)))
        if before_threads is not None:
            restores.append(("threads",
                             lambda: torch.set_num_threads(before_threads)))
        for stage, restore in restores:
            try:
                restore()
            except BaseException as error:
                retained["secondary"].append(dict(
                    stage=stage, complete_error=_error(error)))
        try:
            retained["defaults_restored"] = (
                not retained["secondary"]
                and (before_dtype is None
                     or torch.get_default_dtype() is before_dtype)
                and (before_threads is None
                     or torch.get_num_threads() == before_threads))
        except BaseException as error:
            retained["defaults_restored"] = False
            retained["secondary"].append(dict(
                stage="verify-restoration", complete_error=_error(error)))
    if primary is not None:
        raise primary.with_traceback(primary.__traceback__)
    if not retained["defaults_restored"]:
        error = RuntimeError("complete original defaults were not restored")
        retained["primary"] = _error(error)
        retained["status"] = "FAILED_REFERENCE_DIAGNOSTIC_RESTORATION"
        raise error
    retained["status"] = "COMPLETE_FIXED_TORCH_DIAGNOSTIC_ONLY"
    retained["case_count"] = 2
    retained["observation_count"] = len(retained["observations"])
    retained["trace_companion_count"] = 2
    retained["all_source_expectations_observed"] = all(
        row["source_derived_expectation"]["expected_error_observed"]
        and row["source_derived_expectation"]["retained_root_seed_observed"]
        and row["diagnostic_complete"] for row in retained["observations"]) and all(
            item["trace_companion_matches_uninstrumented"]
            for item in retained["comparisons"])
    return retained
