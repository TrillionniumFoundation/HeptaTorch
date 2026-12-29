#!/usr/bin/env python3
"""Run the complete frozen Module source on an explicitly identified existing CPU backend."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import sysconfig
import traceback
import warnings

HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[2]


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def need(value, message):
    if not value:
        raise AssertionError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--torch-site", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh reference output")
    source = HERE / "upstream/pytorch/torch/nn/modules/module.py"
    need(pin(source.read_bytes()) == dict(bytes=128621, sha256="6e1d498b3b1997725aae48fcda347149d2fa093f4f5854490268bb4af75b1b81"), "complete frozen Module source")
    sys.path.insert(0, sysconfig.get_paths()["purelib"])
    sys.path.insert(0, str(args.torch_site.resolve()))
    import torch
    need(Path(torch.__file__).resolve().is_relative_to(args.torch_site.resolve()), "selected existing backend")
    need(torch.__version__ == "2.10.0+cpu" and torch.version.git_version == "449b1768410104d3ed79d3bcfe4ba1d65c7f22c0", "identified CPU backend")
    torch.set_num_threads(1)
    spec = importlib.util.spec_from_file_location("_heptatorch_frozen_module_r54", source)
    upstream = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = upstream
    spec.loader.exec_module(upstream)
    testroot = REPOSITORY / "tests/integrated_module_gradient_r54_v1"
    sys.path.insert(0, str(testroot))
    from plan import plan
    from cases import REPLICA_WARNING
    population = plan()

    def tensor(case, values=(2.0, 3.0), requires=False):
        dims = () if case["rank"] == 0 else (2,) + (1,) * (case["rank"] - 1)
        values = values[:1] if not dims else values
        return torch.tensor(values, dtype=getattr(torch, case["dtype"])).reshape(dims).requires_grad_(requires)

    def snapshot(t):
        return dict(values=t.detach().reshape(-1).tolist(), shape=list(t.shape), strides=list(t.stride()),
                    storage=t.untyped_storage()._cdata, version=t._version,
                    requires_grad=t.requires_grad, is_leaf=t.is_leaf)

    def tree(parameters):
        m, left, right = upstream.Module(), upstream.Module(), upstream.Module()
        m.left, m.right, m.alias = left, right, parameters[0]
        left.weight = right.weight = parameters[0]
        if len(parameters) > 1:
            left.bias = right.bias = parameters[1]
        m.register_parameter("absent", None)
        m.empty = upstream.Module()
        need([id(p) for p in m.parameters()] == [id(p) for p in parameters], "upstream shared Parameter deduplication")
        return m

    def execute(case):
        p = torch.nn.Parameter(tensor(case))
        parameters = [p]
        if case.get("shared"):
            parameters.append(torch.nn.Parameter(tensor(case, (4.0, 5.0))))
        m = tree(parameters)
        kind = case["kind"]
        if kind in ("bound", "tracked_leaf", "tracked_nonleaf"):
            if kind == "tracked_nonleaf":
                g = tensor(case, requires=True) * tensor(case, (2.0, 2.0))
            else:
                g = tensor(case, (4.0, 6.0), requires=kind == "tracked_leaf")
            before = snapshot(g)
            p_before = [snapshot(value) for value in parameters]
            retained = case.get("retained", kind.startswith("tracked_"))
            for parameter in parameters:
                parameter.grad = g
            if not retained:
                g = None
            for step in range(3):
                if step == 1:
                    for parameter in parameters:
                        parameter.requires_grad_(False)
                need(m.zero_grad(set_to_none=case["set_to_none"]) is None, "upstream return None")
            for old, parameter in zip(p_before, parameters):
                now = snapshot(parameter)
                need(now["values"] == old["values"] and now["version"] == old["version"], "parameter mutation exclusion")
            if case["set_to_none"]:
                need(all(parameter.grad is None for parameter in parameters), "None removes bindings")
                if retained:
                    need(snapshot(g) == before, "caller gradient retained unchanged")
                after = None
            else:
                after = snapshot(p.grad)
                need(after["values"] == [0.0] * len(before["values"])
                     and after["storage"] == before["storage"]
                     and after["version"] == before["version"] + 3 * len(parameters)
                     and after["is_leaf"] and not after["requires_grad"], "upstream in-place gradient lifecycle")
                if retained:
                    need(p.grad is g, "caller gradient identity")
            return dict(before=before, after=after, caller_held=retained,
                        public_handle_after_release_not_a_pytorch_api_contract=True)
        if kind == "missing":
            b = tensor(case, requires=True)
            g = tensor(case, (4.0, 6.0))
            b.grad = g
            m.register_buffer("buffer", b)
            before = snapshot(g)
            for _ in range(3):
                need(m.zero_grad(case["set_to_none"]) is None and p.grad is None, "missing gradient remains missing")
            need(b.grad is g and snapshot(g) == before, "buffer gradient untouched")
            return dict(buffer_unchanged=True, no_gradient_allocated=True)
        if kind == "pipeline":
            options = dict(lr=0.125)
            if case["optimizer"] == "Adam":
                options.update(betas=(0.0, 0.0), eps=4.0)
            optimizer = getattr(torch.optim, case["optimizer"])(m.parameters(), **options)
            seed = tensor(case, (4.0, 4.0))
            p.backward(seed)
            g = p.grad if case["retained"] else None
            initial = None if g is None else snapshot(g)
            before = snapshot(p)
            m.zero_grad(case["set_to_none"])
            optimizer.step()
            need(snapshot(p)["values"] == before["values"], "zero step numerical no-op")
            first_version = before["version"] + (0 if case["set_to_none"] else 1)
            need(p._version == first_version, "missing versus zero gradient version distinction")
            p.backward(seed)
            need(p.grad.detach().tolist() == [4.0, 4.0], "next backward gradient")
            if g is not None:
                need((p.grad is not g and snapshot(g) == initial) if case["set_to_none"] else p.grad is g,
                     "caller gradient across next backward")
            optimizer.step()
            expected = [1.5, 2.5] if case["optimizer"] == "SGD" else [1.9375, 2.9375]
            need(p.detach().tolist() == expected and p._version == first_version + 1, "exact native CPU optimizer outcome")
            return dict(parameter=snapshot(p), expected=expected)
        g = tensor(case, (4.0, 6.0))
        before = snapshot(g)
        if kind == "truthiness":
            name, calls = case["value"], []
            sentinel = RuntimeError("caller truth conversion failed")

            class Raising:
                def __bool__(self):
                    calls.append("bool")
                    raise sentinel

            if name != "raising_missing":
                p.grad = g
            values = dict(zero=0, one=1, none=None, empty_list=[], list=[1], empty_string="", string="x",
                          zero_float=0.0, one_float=1.0, native_zero=torch.tensor(0.), native_one=torch.tensor(1.),
                          native_ambiguous=torch.tensor([1., 0.]), raising=Raising(), raising_missing=Raising())
            try:
                result = m.zero_grad(values[name])
            except RuntimeError as error:
                need((name == "raising" and error is sentinel and calls == ["bool"])
                     or (name == "native_ambiguous" and "ambiguous" in str(error)), "upstream truth exception")
                need(p.grad is g and snapshot(g) == before, "truth exception before mutation")
                return dict(error=type(error).__name__, message=str(error), calls=calls)
            need(name not in ("raising", "native_ambiguous") and result is None, "upstream truth acceptance")
            if name == "raising_missing":
                need(calls == [] and p.grad is None and snapshot(g) == before, "lazy missing truth")
            elif name in ("one", "list", "string", "one_float", "native_one"):
                need(p.grad is None and snapshot(g) == before, "truthy clears binding")
            else:
                need(p.grad is g and g.tolist() == [0.0, 0.0], "falsey in-place zero")
            return dict(accepted=True, grad_none=p.grad is None, calls=calls)
        if kind == "replica":
            m._is_replica = case["replica"]
            if case["bound"]:
                p.grad = g
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("error" if case["warning_error"] else "always")
                try:
                    m.zero_grad()
                except UserWarning as error:
                    need(case["warning_error"] and str(error) == REPLICA_WARNING and p.grad is g,
                         "replica warning failure precedes mutation")
                else:
                    need(not case["warning_error"] and p.grad is None
                         and len(caught) == int(case["replica"]), "replica warning count and clear")
                    for item in caught:
                        need(item.category is UserWarning and str(item.message) == REPLICA_WARNING
                             and item.filename == __file__, "replica warning exact contract")
            need(snapshot(g) == before, "replica preserves caller gradient")
            return dict(warnings=[str(item.message) for item in caught], warning_error=case["warning_error"])
        raise AssertionError("unknown fixed case")

    rows = []
    for case in population:
        try:
            row = dict(case=case, status="PASS", observation=execute(case))
        except BaseException:
            row = dict(case=case, status="FAIL", error=traceback.format_exc())
        rows.append(row)
    report = dict(schema="heptatorch.module-gradient.upstream-reference.r54.v1",
                  status="PASS" if all(row["status"] == "PASS" for row in rows) else "FAIL",
                  passed=sum(row["status"] == "PASS" for row in rows), total=187, cases=rows,
                  complete_module_source=pin(source.read_bytes()), full_module_executed_unchanged=True,
                  python_module_revision="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457",
                  backend_version=torch.__version__, backend_git=torch.version.git_version,
                  backend_path=str(Path(torch.__file__).resolve()),
                  frozen_revision_native_wheel_executed=False, source_plan=pin((testroot / "FIXED_PLAN.json").read_bytes()),
                  scope="complete frozen Module Python source; identified 2.10 CPU Tensor/optimizer backend",
                  no_claim_of_native_215_equivalence=True, hia_native_processes_started=0)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "passed", "total", "backend_version")}))
    for row in rows:
        if row["status"] != "PASS":
            print(json.dumps(row))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
