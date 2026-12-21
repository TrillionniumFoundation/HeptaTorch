"""Frozen ordinary axis-movement observations; numeric work stays in Torch or HIA."""
import json
import math
import struct
import warnings


def canonical(value):
    return json.loads(json.dumps(value, sort_keys=True, allow_nan=False))


def axis_argument(specification):
    value = specification["value"]
    if specification["kind"] == "tuple":
        return tuple(value)
    if specification["kind"] == "list":
        return list(value)
    assert specification["kind"] == "scalar"
    return value


def observe_body(api, session, case):
    native = session is not None
    dtype_name = case["dtype"]
    dtype = getattr(api, dtype_name)
    held = []
    diagnostics = []
    audits = []
    result = {"case_id": case["id"], "semantic": {}}
    semantic = result["semantic"]

    def own(label, tensor):
        if not any(tensor is item for _, item in held):
            held.append((label, tensor))
        return tensor

    def error(error, stage):
        diagnostics.append({"stage": stage, "exception_type": type(error).__name__,
                            "message": str(error),
                            "native_status": getattr(error, "status", None)})
        return {"status": "RAISED", "exception_type": type(error).__name__}

    def audit(stage):
        if native:
            try:
                audits.append({"stage": stage, "status": "RETURNED",
                               "value": session.audit()})
            except Exception as exc:
                audits.append({"stage": stage, **error(exc, "audit_" + stage)})

    def make(shape):
        count = math.prod(shape)
        real = [(i % 13 - 6) / 4 for i in range(count)]
        if real:
            real[0] = -0.0
        if dtype_name.startswith("complex"):
            values = [complex(r, (i % 7 - 3) / 2) for i, r in enumerate(real)]
        else:
            values = real
        if native:
            scalars = [part for z in values for part in (z.real, z.imag)] \
                if dtype_name.startswith("complex") else values
            code = "f" if dtype_name in ("float32", "complex64") else "d"
            raw = struct.pack("<" + str(len(scalars)) + code, *scalars)
            return session.from_bytes(raw, tuple(shape), dtype=dtype, requires_grad=False)
        return api.tensor(values, dtype=dtype).reshape(shape)

    def snapshot(tensor):
        if native:
            metadata = tensor.metadata()
            raw = tensor.to_bytes()
            return {"shape": list(metadata.shape), "strides": list(metadata.strides),
                    "dtype": dtype_name, "raw_hex": raw.hex(),
                    "storage_offset": metadata.storage_offset_bytes // metadata.dtype.itemsize,
                    "storage_bytes": metadata.storage_bytes, "version": metadata.version,
                    "requires_grad": metadata.requires_grad, "is_leaf": metadata.is_leaf}
        raw = bytes(tensor.detach().contiguous().reshape(-1).view(api.uint8).tolist())
        return {"shape": list(tensor.shape), "strides": list(tensor.stride()),
                "dtype": dtype_name, "raw_hex": raw.hex(),
                "storage_offset": tensor.storage_offset(),
                "storage_bytes": tensor.untyped_storage().nbytes(), "version": tensor._version,
                "requires_grad": tensor.requires_grad, "is_leaf": tensor.is_leaf}

    def storage(tensor):
        return tensor.metadata().storage_id if native else tensor.untyped_storage()._cdata

    def release(tensor):
        index = next(i for i, (_, item) in enumerate(held) if item is tensor)
        label, _ = held[index]
        if native:
            tensor.release()
        del held[index]
        return label

    root = x = y = None
    try:
        layout = case["layout"]
        if layout == "gapped":
            root = own("root", make([16]))
            x = own("input_view", root.as_strided(case["shape"], (7, 2), 1))
        elif layout == "overlap":
            root = own("root", make([5]))
            x = own("input_view", root.as_strided(case["shape"], (0, 1), 1))
        else:
            root = own("root", make(case["shape"]))
            x = own("input_view", root.transpose(0, 1)) if layout == "transpose" else root
        semantic["root_before"] = snapshot(root)
        semantic["input_before"] = snapshot(x)
        arguments = [axis_argument(item) for item in case["arguments"]]
        try:
            if case["surface"] == "property":
                assert not arguments
                y = getattr(x, case["operation"])
            elif case["surface"] == "method":
                y = getattr(x, case["operation"])(*arguments)
            else:
                y = getattr(api, case["operation"])(x, *arguments)
            own("output", y)
        except Exception as exc:
            semantic["operation"] = error(exc, "operation")
            semantic["root_after_error"] = snapshot(root)
            semantic["input_after_error"] = snapshot(x)
            audit("after_error")
            return result
        semantic["operation"] = {"status": "RETURNED"}
        semantic["output"] = snapshot(y)
        semantic["same_object"] = y is x
        semantic["shared_storage"] = {"root_input": storage(root) == storage(x),
                                      "input_output": storage(x) == storage(y)}
        first = complex(1.5, -2.0) if dtype_name.startswith("complex") else 1.5
        second = complex(-2.5, 0.5) if dtype_name.startswith("complex") else -2.5
        third = complex(0.25, 1.0) if dtype_name.startswith("complex") else 0.25
        semantic["fill_output_returns_self"] = y.fill_(first) is y
        semantic["after_output_fill"] = {"root": snapshot(root), "input": snapshot(x),
                                         "output": snapshot(y)}
        semantic["fill_root_returns_self"] = root.fill_(second) is root
        semantic["after_root_fill"] = snapshot(y)
        audit("after_mutations")
        released = []
        if x is not root and x is not y:
            released.append(release(x))
        x = None
        if root is not y:
            released.append(release(root))
        root = None
        semantic["release_order"] = released
        semantic["after_parents_released"] = snapshot(y)
        semantic["fill_survivor_returns_self"] = y.fill_(third) is y
        semantic["after_survivor_fill"] = snapshot(y)
        audit("after_parents_released")
    except Exception as exc:
        semantic["body_failure"] = error(exc, "body")
    finally:
        cleanup = []
        for label, tensor in list(reversed(held)):
            try:
                release(tensor)
                cleanup.append({"label": label, "status": "RELEASED"})
            except Exception as exc:
                cleanup.append({"label": label, **error(exc, "cleanup")})
        held.clear()
        semantic["cleanup"] = cleanup
        audit("after_cleanup")
        result["diagnostics"] = diagnostics
        result["native_audits"] = audits
    return canonical(result)


def observe(api, session, case):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        result = observe_body(api, session, case)
    result["semantic"]["warnings"] = [
        {"category": warning.category.__name__,
         "message": str(warning.message).split("(Triggered internally at", 1)[0].rstrip()}
        for warning in caught]
    result["warning_diagnostics"] = [
        {"category": warning.category.__name__, "message": str(warning.message),
         "filename": warning.filename, "lineno": warning.lineno}
        for warning in caught]
    return canonical(result)
