#!/usr/bin/env python3
"""Compare checkpoint hooks around real native parameters and buffers."""
from collections import OrderedDict
from contextlib import nullcontext
import argparse
import hashlib
import importlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from observe import attempt, compare, incompatible


def identity(tensor, backend):
    if backend == "torch":
        return (id(tensor), tensor.untyped_storage().data_ptr())
    meta = tensor.metadata()
    return (tensor._handle, meta.storage_id, meta.version_id)


def version(tensor, backend):
    return tensor._version if backend == "torch" else tensor.metadata().version


def tensor_state(tensor):
    return {"shape": list(tensor.shape), "values": tensor.tolist(),
            "requires_grad": tensor.requires_grad, "is_leaf": tensor.is_leaf}


def run_case(package, session, dtype_name, operation, keep_vars=False):
    nn, backend = package.nn, package.__name__
    dtype = getattr(package, dtype_name)
    def tensor(values):
        return package.tensor(values, dtype=dtype) if session is None else session.tensor(values, dtype=dtype)

    class State(nn.Module):
        def __init__(self):
            super().__init__()
            self.weight = nn.Parameter(tensor([1.0, 2.0]))
            self.register_buffer("running", tensor([3.0, 4.0]))
            self.register_buffer("scratch", tensor([5.0, 6.0]), persistent=False)
            self.register_parameter("optional", None)
            self.extra = {"step": 7}

        def get_extra_state(self):
            return self.extra

        def set_extra_state(self, value):
            self.extra = value

    module, events = State(), []
    original = [module.weight, module.running]
    before = [identity(t, backend) for t in original]
    versions = [version(t, backend) for t in original]

    if operation == "save_alias":
        module.child = nn.Module()
        module.child.tied = module.weight
        module.register_state_dict_pre_hook(lambda m, p, k: events.append(["pre", p, k]))
        def child_post(m, state, prefix, metadata):
            state[prefix + "renamed"] = state.pop(prefix + "tied")
            events.append(["child-post", prefix, list(state)])
        def post(m, state, prefix, metadata):
            metadata["custom"] = 8
            events.append(["root-post", prefix, list(state)])
        module.child.register_state_dict_post_hook(child_post)
        module.register_state_dict_post_hook(post)
        state = module.state_dict(keep_vars=keep_vars)
        answer = {"keys": list(state), "metadata": list(state._metadata.items()),
                  "weight": tensor_state(state["weight"]), "running": tensor_state(state["running"]),
                  "tied": tensor_state(state["child.renamed"]), "events": events,
                  "same_objects": [state["weight"] is module.weight, state["child.renamed"] is module.weight],
                  "shared_storage": [identity(state[key], backend)[1] == before[0][1]
                                     for key in ("weight", "child.renamed")],
                  "extra_shared": state["_extra_state"] is module.extra}
        module.load_state_dict({"weight": tensor([8.0, 9.0]), "running": tensor([10.0, 11.0]),
                                "_extra_state": {"step": 12}, "child.tied": tensor([8.0, 9.0])})
        answer["aliases_after_load"] = [state[key].tolist() for key in ("weight", "running", "child.renamed")]
        answer["extra_after_load"] = [state["_extra_state"], module.extra]
        return answer

    module.weight.grad = tensor([0.5, -0.25])
    gradient_identity = identity(module.weight.grad, backend)
    source_weight, source_running = tensor([9.0, -3.0]), tensor([-5.0, 2.0])
    source = {"weight": source_weight, "running": source_running, "_extra_state": {"step": 21}}
    if operation == "load_migrate":
        source = OrderedDict([("old_weight", source_weight), ("old_running", source_running),
                              ("_extra_state", {"step": 21})])
        source._metadata = OrderedDict([("", {"version": 4})])
        def pre(m, state, prefix, metadata, strict, missing, unexpected, errors):
            events.append(["pre", state is source, prefix, dict(metadata), strict])
            for key in ("weight", "running"):
                state[prefix + key] = state.pop(prefix + "old_" + key)
        module.register_load_state_dict_pre_hook(pre)
        module.register_load_state_dict_post_hook(lambda m, keys: events.append(
            ["post", m.weight.tolist(), list(keys.missing_keys), list(keys.unexpected_keys)]))
    elif operation == "load_pre_exception":
        def pre(*args):
            events.append("pre")
            raise ValueError("native pre-hook refusal")
        module.register_load_state_dict_pre_hook(pre)
        module.register_load_state_dict_post_hook(lambda *args: events.append("post"))
    elif operation == "load_post_exception":
        def post(*args):
            events.append("post")
            raise ValueError("native post-hook refusal")
        module.register_load_state_dict_post_hook(post)
    elif operation == "load_missing_cleared":
        source = {"weight": source_weight}
        def post(m, keys):
            events.append([list(keys.missing_keys), list(keys.unexpected_keys)])
            keys.missing_keys.clear()
        module.register_load_state_dict_post_hook(post)
    elif operation == "save_failure_keeps_alias":
        held, destination = [], OrderedDict()
        def post(m, state, prefix, metadata):
            held.append(state["weight"])
            raise ValueError("native export hook failure")
        module.register_state_dict_post_hook(post)
        return {"outcome": attempt(lambda: module.state_dict(destination=destination)),
                "keys": list(destination), "retained_alias": tensor_state(held[0]),
                "shared_storage": identity(held[0], backend)[1] == before[0][1]}
    else:
        raise AssertionError(operation)

    outcome = attempt(lambda: incompatible(module.load_state_dict(source)))
    return {"outcome": outcome, "events": events, "weight": tensor_state(module.weight),
            "running": tensor_state(module.running), "extra": module.extra, "scratch": module.scratch.tolist(),
            "source_keys": list(source), "source_values": [source_weight.tolist(), source_running.tolist()],
            "same_objects": [module.weight is original[0], module.running is original[1]],
            "same_identities": [identity(t, backend) == before[i] for i, t in enumerate(original)],
            "version_deltas": [version(t, backend) - versions[i] for i, t in enumerate(original)],
            "gradient": module.weight.grad.tolist(),
            "same_gradient_identity": identity(module.weight.grad, backend) == gradient_identity}


def observe(backend, binary, trace_root):
    package = importlib.import_module(backend)
    result = OrderedDict()
    for dtype in ("float32", "float64"):
        for operation in ("save_alias", "load_migrate", "load_pre_exception", "load_post_exception",
                          "load_missing_cleared", "save_failure_keeps_alias"):
            for keep_vars in ((False, True) if operation == "save_alias" else (False,)):
                name = f"{dtype}_{operation}" + (f"_keep{int(keep_vars)}" if operation == "save_alias" else "")
                def run():
                    context = nullcontext(None) if backend == "torch" else package.TensorSession(
                        binary, **({"trace_directory": trace_root / name} if trace_root else {}))
                    with context as session:
                        return run_case(package, session, dtype, operation, keep_vars)
                result[name] = attempt(run)
    return {"format": "heptatorch.module-state-hooks.native-observations.v1", "backend": backend,
            "backend_version": getattr(package, "__version__", None),
            "observer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "native_image_sha256": hashlib.sha256(binary.read_bytes()).hexdigest() if binary else None,
            "cases": result}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--backend", choices=("torch", "heptatorch"))
    parser.add_argument("--bindings", type=Path)
    parser.add_argument("--binary", type=Path)
    parser.add_argument("--trace-root", type=Path)
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--candidate", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("output already exists; preserve earlier observations")
    if args.backend:
        if args.backend == "heptatorch" and args.binary is None:
            parser.error("native observations require --binary")
        if args.bindings:
            sys.path.insert(0, str(args.bindings.resolve()))
        report = observe(args.backend, args.binary, args.trace_root)
    else:
        if args.reference is None or args.candidate is None:
            parser.error("choose a backend or two observations to compare")
        report = compare(json.loads(args.reference.read_text()), json.loads(args.candidate.read_text()))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key not in ("cases", "differences")}))
    if "pass" in report:
        return 0 if report["pass"] else 1
    print(f"recorded {len(report['cases'])} cases")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
