"""Execute the combined public interfaces on real candidate or real Torch Tensors."""
import math
import traceback

WIDTHS = {"float32": 4, "bool": 1, "int64": 8, "float64": 8, "float16": 2, "bfloat16": 2}
METADATA = ("dim", "ndimension", "ndim", "element_size", "itemsize", "nbytes", "storage_offset")


def need(ok, message):
    if not ok:
        raise AssertionError("combined actual public suite: " + message)


def values(dtype, count, updated=False):
    if dtype == "bool":
        return [bool((index + int(updated)) % 2) for index in range(count)]
    if dtype == "int64":
        return [index - 3 + (9 if updated else 0) for index in range(count)]
    return [(index + 1) / 4 + (2.0 if updated else 0.0) for index in range(count)]


def metadata(tensor):
    result = dict(dim=tensor.dim(), ndimension=tensor.ndimension(), ndim=tensor.ndim,
                  element_size=tensor.element_size(), itemsize=tensor.itemsize,
                  nbytes=tensor.nbytes, storage_offset=tensor.storage_offset(),
                  shape=list(tensor.shape), stride=list(tensor.stride()), numel=tensor.numel(),
                  requires_grad=bool(tensor.requires_grad), logical_values=tensor.tolist())
    need(all(type(result[name]) is int for name in METADATA), "each new metadata result is an actual int")
    need(result["dim"] == result["ndimension"] == result["ndim"] == len(result["shape"]),
         "three actual rank queries agree with complete actual shape")
    need(result["element_size"] == result["itemsize"]
         and result["nbytes"] == result["numel"] * result["itemsize"], "logical bytes use actual native dtype width")
    return result


def dimensions(spec):
    result = []
    for item in spec:
        if type(item) is int:
            result.append(item)
        else:
            kind, value = item["kind"], item["value"]
            if kind == "int":
                result.append(int(value))
            elif kind == "float":
                result.append(float(value))
            elif kind == "bool":
                need(type(value) is bool, "fixed actual bool argument")
                result.append(value)
            elif kind == "str":
                need(type(value) is str, "fixed actual string argument")
                result.append(value)
            else:
                raise AssertionError("unknown fixed argument kind")
    return result


def apply(tensor, method, dims):
    need(method in ("transpose", "swapaxes", "swapdims", "t"), "one actual new permutation interface")
    return getattr(tensor, method)(*dimensions(dims))


def owner_unchanged(api, before, after):
    if api.side == "native":
        left, right = before["owner"], after["owner"]
        need(left["identity"] == right["identity"] and left["length"] == right["length"]
             and left["live"] == right["live"] == 1,
             "whole original Owner bytes unchanged by a front-end refusal")
    else:
        need(before is None and after is None, "no invented Torch Owner snapshot")


def close_all(api, tensors):
    seen = set()
    for tensor in reversed(tensors):
        if id(tensor) not in seen:
            api.close(tensor)
            seen.add(id(tensor))

def checkpoint(api, report, name):
    receipt = api.checkpoint(name)
    report["checkpoints"].append(dict(name=name, receipt=receipt))
    return receipt


def run_case(api, case, report):
    held, primary = [], None
    def make(shape, dtype, updated=False, tracked=False):
        tensor = api.make(shape, values(dtype, math.prod(shape), updated), dtype, tracked)
        held.append(tensor)
        return tensor
    try:
        name, kind, dtype = case["name"], case["kind"], case["dtype"]
        checkpoint(api, report, name + "/before")
        base = make(case["shape"], dtype, tracked=kind == "backward")
        if kind == "metadata":
            observed = metadata(base)
            need(observed["shape"] == case["shape"] and observed["numel"] == math.prod(case["shape"])
                 and observed["element_size"] == WIDTHS[dtype] and observed["storage_offset"] == 0,
                 "complete actual dense metadata agrees with declared shape and dtype")
        elif kind == "offset_alias":
            view = base.as_strided([2], [2], storage_offset=1)
            held.append(view)
            before = metadata(view)
            need(before["shape"] == [2] and before["stride"] == [2]
                 and before["storage_offset"] == 1 and before["nbytes"] == 2 * WIDTHS[dtype],
                 "offset and logical byte queries use element units")
            base_version, view_version = int(base._version), int(view._version)
            source = make(case["shape"], dtype, updated=True)
            api.copy_into(base, source)
            after = metadata(view)
            delta = dict(base=int(base._version) - base_version, view=int(view._version) - view_version)
            need(delta == dict(base=1, view=1), "actual offset aliases share one Version bump")
            api.close(base)
            alive = metadata(view)
            need(alive == after, "offset alias remains complete after closing its original public base")
            observed = dict(before=before, after=after, version_delta=delta, after_base_close=alive)
        elif kind == "transpose":
            intermediate = None
            if case["method"] == "double":
                intermediate = base.transpose(0, 1)
                held.append(intermediate)
                view = intermediate.swapaxes(0, 1)
            else:
                view = apply(base, case["method"], case["dims"])
            held.append(view)
            before = metadata(view)
            base_version, view_version = int(base._version), int(view._version)
            source = make(case["shape"], dtype, updated=True)
            api.copy_into(base, source)
            after = metadata(view)
            delta = dict(base=int(base._version) - base_version, view=int(view._version) - view_version)
            need(delta == dict(base=1, view=1), "actual permutation aliases share the original Version")
            api.close(base)
            if intermediate is not None:
                api.close(intermediate)
            alive = metadata(view)
            need(alive == after, "permutation view survives closing all earlier public alias wrappers")
            observed = dict(before=before, after=after, version_delta=delta, after_base_close=alive)
        elif kind == "refusal":
            before = checkpoint(api, report, name + "/before-refusal")
            caught = None
            try:
                unexpected = apply(base, case["method"], case["dims"])
            except BaseException as error:
                caught = error
            else:
                held.append(unexpected)
            need(caught is not None, "the explicit invalid public call refuses")
            report["diagnostics"].append(dict(name=name, exception_type=type(caught).__name__,
                                              message=str(caught)))
            need(type(caught).__name__ == case["expected_error"], "exact public refusal exception class")
            after = checkpoint(api, report, name + "/after-refusal")
            owner_unchanged(api, before, after)
            observed = dict(exception_type=type(caught).__name__, unchanged_tensor=metadata(base))
        elif kind == "backward":
            view = apply(base, case["method"], case["dims"])
            held.append(view)
            view.retain_grad()
            seed_shape = list(view.shape)
            seed = api.make(seed_shape, [(index + 1) / 2 for index in range(math.prod(seed_shape))],
                            dtype, False)
            held.append(seed)
            before = metadata(view)
            view.backward(seed, retain_graph=False)
            leaf_gradient, retained_gradient = base.grad, view.grad
            need(leaf_gradient is not None and retained_gradient is not None,
                 "actual leaf and retained view gradients were published")
            held.extend((leaf_gradient, retained_gradient))
            observed = dict(view=before, seed=metadata(seed), leaf_gradient=metadata(leaf_gradient),
                            retained_gradient=metadata(retained_gradient))
            need(observed["leaf_gradient"]["shape"] == case["shape"]
                 and observed["retained_gradient"]["shape"] == seed_shape
                 and observed["retained_gradient"]["logical_values"] == observed["seed"]["logical_values"],
                 "actual retained view seed and first-order leaf shape")
        else:
            raise AssertionError("unknown fixed real-Tensor case kind")
        return dict(name=name, status="PASS", observed=observed)
    except BaseException as error:
        primary = error
        raise
    finally:
        try:
            close_all(api, held)
            checkpoint(api, report, case["name"] + "/after-release")
        except BaseException as cleanup:
            if primary is not None:
                primary.add_note("complete public case release/checkpoint failed: " + repr(cleanup))
            else:
                raise

def closed_interfaces(api, dtype, report):
    name = "closed-interface-" + dtype
    held, primary = [], None
    try:
        base = api.make([2, 3], values(dtype, 6), dtype, False)
        held.append(base)
        view = base.transpose(0, 1)
        held.append(view)
        expected_live = metadata(view)
        api.close(base)
        before = checkpoint(api, report, name + "/before-closed-access")
        accesses = {
            "dim": lambda: base.dim(), "ndimension": lambda: base.ndimension(),
            "ndim": lambda: base.ndim, "element_size": lambda: base.element_size(),
            "itemsize": lambda: base.itemsize, "nbytes": lambda: base.nbytes,
            "storage_offset": lambda: base.storage_offset(),
            "transpose": lambda: base.transpose(0, 1), "swapaxes": lambda: base.swapaxes(0, 1),
            "swapdims": lambda: base.swapdims(0, 1), "t": lambda: base.t()
        }
        errors = {}
        for interface, access in accesses.items():
            caught = None
            try:
                access()
            except BaseException as error:
                caught = error
            need(caught is not None and type(caught).__name__ == "RuntimeError",
                 "each new interface preserves the real closed native handle guard")
            errors[interface] = dict(type=type(caught).__name__, message=str(caught))
        after = checkpoint(api, report, name + "/after-closed-access")
        owner_unchanged(api, before, after)
        actual_live = metadata(view)
        need(actual_live == expected_live, "closing the base preserves the complete live alias")
    except BaseException as error:
        primary = error
        raise
    finally:
        try:
            close_all(api, held)
        except BaseException as cleanup:
            if primary is not None:
                primary.add_note("native lifetime fixture release failed: " + repr(cleanup))
            else:
                raise
    empty = api.assert_empty(name + "/complete-empty-Owner")
    return dict(name=name, status="PASS", complete_closed_interface_errors=errors,
                surviving_alias=actual_live, actual_original_empty_Owner=empty,
                Torch_close_equivalence_claimed=False)


def run_suite(api, plan):
    need(api.side in ("native", "torch"), "explicit real backend")
    need(plan["schema"] == "heptatorch.public-interfaces.combined-actual-cases.v1"
         and len(plan["paired_cases"]) == 76
         and len({r["name"] for r in plan["paired_cases"]}) == 76
         and plan["native_only_controls"] == ["closed-interface-float32", "closed-interface-float64"]
         and plan["metadata_dtype_widths"] == WIDTHS, "fixed complete actual case population")
    required = ["dim", "ndimension", "ndim", "element_size", "itemsize", "nbytes", "storage_offset",
                "transpose", "swapaxes", "swapdims", "t"]
    need(plan["required_interfaces"] == required, "exact eleven new public interfaces")
    report = dict(schema="heptatorch.public-interfaces.combined-actual-suite.v1", status="ENTERED",
                  backend=api.side, paired_cases=[], native_only_controls=[], checkpoints=[],
                  diagnostics=[], error=None, Tensor_methods_simulated=False,
                  full_PyTorch_qualification=False)
    try:
        for case in plan["paired_cases"]:
            report["paired_cases"].append(run_case(api, case, report))
            if hasattr(api, "save_progress"):
                api.save_progress(report)
        need([r["name"] for r in report["paired_cases"]] == [r["name"] for r in plan["paired_cases"]]
             and all(r["status"] == "PASS" for r in report["paired_cases"]), "every actual paired case completed")
        if api.side == "native":
            report["empty_after_all_paired_cases"] = api.assert_empty("paired76/complete-empty-Owner")
            for dtype in ("float32", "float64"):
                report["native_only_controls"].append(closed_interfaces(api, dtype, report))
                if hasattr(api, "save_progress"):
                    api.save_progress(report)
            need([r["name"] for r in report["native_only_controls"]] == plan["native_only_controls"],
                 "both actual closed-handle and complete lifetime controls")
        else:
            need(not report["native_only_controls"], "no invented native lifecycle claim in Torch reference")
        report["status"] = "PASS_ACTUAL_COMBINED_PUBLIC_INTERFACES_ONLY"
        return report
    except BaseException as error:
        report["status"] = "FAIL_ACTUAL_COMBINED_PUBLIC_INTERFACES"
        report["error"] = traceback.format_exc()
        error.complete_suite_report = report
        if hasattr(api, "save_progress"):
            try:
                api.save_progress(report)
            except BaseException as retention:
                error.add_note("complete partial suite retention failed: " + repr(retention))
        raise
