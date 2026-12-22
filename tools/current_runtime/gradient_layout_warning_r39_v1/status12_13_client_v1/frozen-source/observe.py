#!/usr/bin/env python3
"""Independent no_grad view observations under actual Torch and native HIA."""
import argparse
import hashlib
import importlib
import json
from pathlib import Path
import struct
import sys
import warnings

TORCH_VERSION = "2.15.0+cpu"
TORCH_COMMIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(value if isinstance(value, bytes) else encode(value))


def cases():
    result = []
    for dtype in ("float32", "float64"):
        for source in ("leaf", "computed"):
            for view in ("reshape", "transpose", "as_strided", "double_transpose"):
                for target in ("view", "multiply"):
                    result.append({"id": "/".join((dtype, source, view, target)),
                                   "dtype": dtype, "source": source,
                                   "view": view, "target": target})
    return result


class Backend:
    def __init__(self, args, case, trace):
        self.native = args.backend == "native"
        self.api = importlib.import_module("heptatorch" if self.native else "torch")
        self.session = None
        self.owned = []
        self.baseline = None
        self.dtype = getattr(self.api, case["dtype"])
        if self.native:
            self.session = self.api.TensorSession(
                args.binary, expected_sha256=args.expected_sha256,
                trace_directory=trace, timeout=30)
            ordinary = self.session.tensor([0.0], dtype=self.dtype)
            ordinary.release()
            self.session.audit()
            self.baseline = self.counts()

    def hold(self, tensor):
        if tensor is not None and self.native:
            self.owned.append(tensor)
        return tensor

    def tensor(self, data, grad=False):
        factory = self.session.tensor if self.native else self.api.tensor
        return self.hold(factory(data, dtype=self.dtype, requires_grad=grad))

    def counts(self):
        response = self.session.native.command(54)
        assert response.value == 1 and len(response.payload) == 96
        words = list(struct.unpack("<12Q", response.payload))
        return {"words": words, "kind_counts": words[5:11], "payload_hex": response.payload.hex()}

    def describe(self, tensor):
        if tensor is None:
            return None
        self.hold(tensor)
        if self.native:
            metadata = tensor.metadata()
            return {"shape": list(metadata.shape), "stride": list(metadata.strides),
                    "offset": metadata.storage_offset_bytes // metadata.dtype.itemsize,
                    "storage_bytes": metadata.storage_bytes, "version": metadata.version,
                    "requires_grad": metadata.requires_grad, "is_leaf": metadata.is_leaf,
                    "data_hex": tensor.to_bytes().hex()}
        raw = bytes(tensor.detach().contiguous().reshape(-1).view(self.api.uint8).tolist())
        return {"shape": list(tensor.shape), "stride": list(tensor.stride()),
                "offset": tensor.storage_offset(), "storage_bytes": tensor.untyped_storage().nbytes(),
                "version": tensor._version, "requires_grad": tensor.requires_grad,
                "is_leaf": tensor.is_leaf, "data_hex": raw.hex()}

    def same_storage(self, left, right):
        if left is None or right is None:
            return False
        if self.native:
            return left.metadata().storage_id == right.metadata().storage_id
        return left.untyped_storage()._cdata == right.untyped_storage()._cdata

    def finish(self):
        if not self.native:
            return {"errors": []}
        errors, final = [], None
        try:
            seen = set()
            for tensor in reversed(self.owned):
                if id(tensor) in seen or tensor._released:
                    continue
                seen.add(id(tensor))
                try:
                    tensor.release()
                except Exception as error:
                    errors.append({"phase": "release", "class": type(error).__name__, "message": str(error)})
            try:
                self.session.audit()
                final = self.counts()
            except Exception as error:
                errors.append({"phase": "audit", "class": type(error).__name__, "message": str(error)})
        finally:
            self.session.close()
        clean = not errors and final is not None and final["kind_counts"] == self.baseline["kind_counts"]
        return {"errors": errors, "baseline": self.baseline, "final": final,
                "all_released_to_initialized_baseline": clean}


def run_case(backend, case, result):
    b = backend
    result["mode_before"] = b.api.is_grad_enabled()
    leaf = b.tensor([[1.25, -0.0, -2.5], [3.0, 4.25, -1.0]], True)
    source = b.hold(leaf * 2.0) if case["source"] == "computed" else leaf
    source.retain_grad()
    result["source_before"] = b.describe(source)
    with b.api.no_grad():
        result["mode_inside"] = b.api.is_grad_enabled()
        if case["view"] == "reshape":
            view = b.hold(source.reshape((3, 2)))
        elif case["view"] == "as_strided":
            view = b.hold(source.as_strided((3, 2), (1, 3), 0))
        else:
            view = b.hold(source.transpose(0, 1))
            if case["view"] == "double_transpose":
                view = b.hold(view.transpose(0, 1))
        result["view_inside"] = b.describe(view)
        result["source_inside"] = b.describe(source)
        result["storage_alias_inside"] = b.same_storage(source, view)
    result["mode_after"] = b.api.is_grad_enabled()
    result["view_after"] = b.describe(view)
    view.retain_grad()
    target = b.hold(view * 3.0) if case["target"] == "multiply" else view
    target.retain_grad()
    result["target_before"] = b.describe(target)
    shape = list(target.shape)
    values = [0.25, -0.5, 1.0, -1.5, 2.0, 0.75]
    seed = b.tensor([values[i * shape[1]:(i + 1) * shape[1]] for i in range(shape[0])])
    result["seed_before"] = b.describe(seed)
    result["backwards"] = []
    for index in range(3):
        if index == 2:
            leaf.grad = None
            source.grad = None
            view.grad = None
            target.grad = None
        target.backward(seed, retain_graph=index != 2)
        leaf_grad, source_grad, view_grad, target_grad = leaf.grad, source.grad, view.grad, target.grad
        result["backwards"].append({
            "leaf_grad": b.describe(leaf_grad), "source_grad": b.describe(source_grad),
            "view_grad": b.describe(view_grad), "target_grad": b.describe(target_grad),
            "seed": b.describe(seed), "view": b.describe(view), "source": b.describe(source),
            "target_grad_seed_storage": b.same_storage(target_grad, seed),
            "view_grad_seed_storage": b.same_storage(view_grad, seed),
            "mode": b.api.is_grad_enabled()})


def compare(args, source, matrix):
    reference = json.loads(args.reference.read_bytes())
    candidate = json.loads(args.candidate.read_bytes())
    assert reference["source"] == candidate["source"] == source
    assert reference["matrix"] == candidate["matrix"] == matrix
    assert reference["backend"] == "torch" and candidate["backend"] == "native"
    assert reference["torch_version"] == TORCH_VERSION and reference["torch_commit"] == TORCH_COMMIT
    differences = []
    for expected, actual in zip(reference["results"], candidate["results"], strict=True):
        assert expected["id"] == actual["id"]
        if expected["observation"] != actual["observation"]:
            differences.append({"id": expected["id"], "reference": expected["observation"],
                                "candidate": actual["observation"]})
    lifecycle = [r["id"] for r in candidate["results"]
                 if not r["lifecycle"].get("all_released_to_initialized_baseline", False)]
    report = {"schema": "heptatorch.no-grad-view.comparison.v1",
              "status": "PASS" if not differences and not lifecycle else "FAIL",
              "cases": len(matrix), "matching_observations": len(matrix) - len(differences),
              "differences": differences, "lifecycle_failures": lifecycle,
              "source": source, "matrix": matrix,
              "reference": pin(args.reference.read_bytes()), "candidate": pin(args.candidate.read_bytes()),
              "old_counterexample_0016_identity_recovered": False,
              "full_pytorch_rewrite_complete": False}
    save(args.output / "report.json", report)
    print(json.dumps({k: report[k] for k in ("status", "cases", "matching_observations", "lifecycle_failures")}))
    return 0 if report["status"] == "PASS" else 1


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--backend", choices=("torch", "native"))
    parser.add_argument("--bindings", type=Path)
    parser.add_argument("--binary", type=Path)
    parser.add_argument("--expected-sha256")
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--candidate", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert sys.version_info[:2] == (3, 12) and __debug__ and sys.flags.isolated and sys.dont_write_bytecode
    assert not args.output.exists()
    source_raw = Path(__file__).read_bytes()
    source = pin(source_raw)
    matrix = cases()
    if args.reference:
        assert args.candidate
        return compare(args, source, matrix)
    if args.backend == "native":
        assert args.bindings and args.binary and args.expected_sha256 and sys.flags.no_site
        sys.path.insert(0, str(args.bindings.resolve(strict=True)))
        assert pin(args.binary.read_bytes())["sha256"] == args.expected_sha256
        modules = {p.name: pin(p.read_bytes()) for p in sorted((args.bindings / "heptatorch").glob("*.py"))}
        assert len(modules) == 13
    elif args.backend == "torch":
        torch = importlib.import_module("torch")
        assert torch.__version__ == TORCH_VERSION and torch.version.git_version == TORCH_COMMIT
    else:
        parser.error("choose a backend or reference/candidate comparison")
    save(args.output / "source" / "observe.py", source_raw)
    save(args.output / "matrix.json", matrix)
    rows = []
    for index, case in enumerate(matrix):
        backend, observation = None, {}
        lifecycle = {"errors": []}
        with warnings.catch_warnings(record=True) as captured:
            warnings.simplefilter("always")
            try:
                backend = Backend(args, case, args.output / "wire" / f"{index:03d}")
                run_case(backend, case, observation)
            except Exception as error:
                observation["error"] = {"class": type(error).__name__, "message": str(error)}
            finally:
                if backend is not None:
                    lifecycle = backend.finish()
            observation["warnings"] = [{"class": type(w.message).__name__, "message": str(w.message)}
                                       for w in captured]
        row = {"id": case["id"], "observation": observation, "lifecycle": lifecycle}
        rows.append(row)
        save(args.output / "cases" / f"{index:03d}.json", row)
        print(json.dumps({"id": case["id"], "returned": "error" not in observation,
                          "clean": lifecycle.get("all_released_to_initialized_baseline")}), flush=True)
    assert pin(Path(__file__).read_bytes()) == source
    report = {"schema": "heptatorch.no-grad-view.observation.v1", "backend": args.backend,
              "source": source, "matrix": matrix, "results": rows,
              "python": sys.version, "executable": sys.executable,
              "fixed_reference_population_changed": False,
              "old_counterexample_0016_identity_recovered": False}
    if args.backend == "torch":
        report.update(torch_version=torch.__version__, torch_commit=torch.version.git_version)
    else:
        assert modules == {p.name: pin(p.read_bytes()) for p in sorted((args.bindings / "heptatorch").glob("*.py"))}
        report.update(modules=modules, native=pin(args.binary.read_bytes()))
        assert report["native"]["sha256"] == args.expected_sha256
    save(args.output / "results.json", report)
    print(json.dumps({"cases": len(rows), "backend": args.backend, "source": source}), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
