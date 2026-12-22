#!/usr/bin/env python3
"""Capture actual Torch/native L1 behavior or compare the two saved captures."""

import argparse
import hashlib
import importlib
import json
import math
import os
from pathlib import Path
import struct
import sys
import traceback
import warnings

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cases import NATIVE_SHA256, UPSTREAM, encoded_cases

ORACLE_VERSION = "2.15.0+cpu"
ORACLE_COMMIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def pin(path):
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


class Backend:
    def __init__(self, args, case, trace):
        self.native = args.backend == "native"
        self.case = case
        self.owned = []
        self.session = None
        if self.native:
            sys.path.insert(0, str(args.bindings.resolve()))
            self.api = importlib.import_module("heptatorch")
            self.functional = self.api.nn.functional
            self.session = self.api.TensorSession(
                args.binary, expected_sha256=args.expected_binary_sha256,
                trace_directory=trace, timeout=30)
        else:
            self.api = importlib.import_module("torch")
            self.functional = self.api.nn.functional
            self.api.set_num_threads(1)
        self.dtype = getattr(self.api, case["dtype"])

    def hold(self, value):
        self.owned.append(value)
        return value

    def create(self, spec, grad=False):
        raw = bytes.fromhex(spec["data_hex"])
        shape = tuple(spec["shape"])
        if self.native:
            base = self.hold(self.session.from_bytes(raw, shape, dtype=self.dtype,
                                                     requires_grad=grad))
        elif raw:
            base = self.api.frombuffer(bytearray(raw), dtype=self.dtype).clone().reshape(shape)
            base.requires_grad_(grad)
        else:
            base = self.api.empty(shape, dtype=self.dtype, requires_grad=grad)
        value = base
        view = spec.get("view")
        if view:
            if view["kind"] == "transpose":
                value = self.hold(base.transpose(*view["dims"]))
            else:
                value = self.hold(base.as_strided(view["size"], view["stride"], view["offset"]))
        if grad and not value.is_leaf:
            value.retain_grad()
        return base, value

    def observe(self, value):
        if value is None:
            return None
        if self.native:
            m = value.metadata()
            raw = value.to_bytes()
            result = {"shape": list(m.shape), "strides": list(m.strides),
                      "requires_grad": m.requires_grad, "is_leaf": m.is_leaf,
                      "storage_offset": m.storage_offset_bytes // m.dtype.itemsize,
                      "storage_bytes": m.storage_bytes, "version": m.version}
        else:
            raw = bytes(value.detach().contiguous().reshape(-1).view(self.api.uint8).tolist())
            result = {"shape": list(value.shape), "strides": list(value.stride()),
                      "requires_grad": value.requires_grad, "is_leaf": value.is_leaf,
                      "storage_offset": value.storage_offset(),
                      "storage_bytes": value.untyped_storage().nbytes(), "version": value._version}
        result["data_hex"] = raw.hex()
        return result

    def observe_grad(self, value):
        grad = value.grad
        if self.native and grad is not None:
            self.hold(grad)
        return self.observe(grad)

    def full(self, shape, value):
        if self.native:
            return self.hold(self.session.full(shape, value, dtype=self.dtype))
        return self.api.full(shape, value, dtype=self.dtype)

    def close(self):
        if self.native:
            try:
                seen = set()
                for value in reversed(self.owned):
                    if id(value) not in seen:
                        seen.add(id(value))
                        value.release()
                self.session.audit()
            finally:
                self.session.close()


def capture_case(args, case, index):
    result = {"id": case["id"], "dtype": case["dtype"]}
    backend = None
    with warnings.catch_warnings(record=True) as captured:
        warnings.simplefilter("always")
        try:
            backend = Backend(args, case, args.output / "traces" / f"{index:04d}")
            grad = case["grad"]
            input_base, input = backend.create(case["input"], grad)
            if case.get("computed"):
                input = backend.hold(input * 2.0)
                input.retain_grad()
            if case["target"] == "same":
                target_base, target = input_base, input
            else:
                target_base, target = backend.create(case["target"], grad)
            tracked = {"input_base": input_base, "input": input,
                       "target_base": target_base, "target": target}
            weight = None
            if "weight" in case:
                weight_base, weight = backend.create(case["weight"], grad)
                tracked.update(weight_base=weight_base, weight=weight)
            result["before"] = {k: backend.observe(v) for k, v in tracked.items()}
            options = {"reduction": case["reduction"]}
            for key in ("size_average", "reduce"):
                if key in case:
                    options[key] = case[key]
            if case["entry"] == "module":
                module = backend.api.nn.L1Loss(**options)
                result["module"] = {"repr": repr(module), "training": module.training,
                                    "state_keys": list(module.state_dict())}
                output = backend.hold(module(input, target))
            else:
                if weight is not None:
                    options["weight"] = weight
                output = backend.hold(backend.functional.l1_loss(input, target, **options))
            result["output"] = backend.observe(output)
            result["backward"] = []
            if grad:
                seed = backend.full(output.shape, 1.0)
                for iteration in range(3):
                    if iteration == 2:
                        seen = set()
                        for value in tracked.values():
                            if id(value) not in seen:
                                seen.add(id(value))
                                value.grad = None
                    output.backward(seed, retain_graph=iteration < 2)
                    result["backward"].append({k: backend.observe_grad(v) for k, v in tracked.items()})
            result["after"] = {k: backend.observe(v) for k, v in tracked.items()}
            result["status"] = "RETURNED"
        except Exception as error:
            result["status"] = "RAISED"
            result["exception"] = {"type": type(error).__name__, "message": str(error)}
            result["traceback"] = traceback.format_exc()
        finally:
            if backend is not None:
                try:
                    backend.close()
                except Exception as error:
                    result["cleanup_error"] = {"type": type(error).__name__, "message": str(error)}
            result["warnings"] = [{"type": type(row.message).__name__, "message": str(row.message)}
                                  for row in captured]
    return result


def float_words_equal(left, right, dtype):
    if left == right:
        return True
    width, code = (8, "d") if dtype == "float64" else (4, "f")
    a, b = bytes.fromhex(left), bytes.fromhex(right)
    if len(a) != len(b) or len(a) % width:
        return False
    for offset in range(0, len(a), width):
        x, y = a[offset:offset + width], b[offset:offset + width]
        if x != y and not (math.isnan(struct.unpack("<" + code, x)[0])
                           and math.isnan(struct.unpack("<" + code, y)[0])):
            return False
    return True


def differences(expected, actual, dtype, path=""):
    result = []
    if isinstance(expected, dict) and isinstance(actual, dict):
        # Full native traceback is diagnostic only; errors retain their messages.
        keys = (set(expected) | set(actual)) - {"traceback"}
        for key in sorted(keys):
            here = path + "/" + key
            if key not in expected or key not in actual:
                result.append({"path": here, "reference": expected.get(key), "native": actual.get(key)})
            elif key == "data_hex":
                if not float_words_equal(expected[key], actual[key], dtype):
                    result.append({"path": here, "reference": expected[key], "native": actual[key]})
            else:
                result.extend(differences(expected[key], actual[key], dtype, here))
    elif isinstance(expected, list) and isinstance(actual, list):
        if len(expected) != len(actual):
            result.append({"path": path + "/length", "reference": len(expected), "native": len(actual)})
        for index, (a, b) in enumerate(zip(expected, actual)):
            result.extend(differences(a, b, dtype, path + "/" + str(index)))
    elif type(expected) is not type(actual) or expected != actual:
        result.append({"path": path, "reference": expected, "native": actual})
    return result


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--backend", choices=("native", "torch"))
    parser.add_argument("--binary", type=Path)
    parser.add_argument("--expected-binary-sha256", default=NATIVE_SHA256)
    parser.add_argument("--bindings", type=Path,
                        default=Path(__file__).resolve().parents[2] / "bindings/python")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--native-results", type=Path)
    parser.add_argument("--cases-manifest", type=Path,
                        help="an independently frozen additional input matrix")
    parser.add_argument("--filter", default="")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("output directory must be new")
    args.output.mkdir(parents=True)
    matrix_bytes = args.cases_manifest.read_bytes() if args.cases_manifest else encoded_cases()
    manifest = json.loads(matrix_bytes)
    matrix_sha256 = hashlib.sha256(matrix_bytes).hexdigest()
    assert manifest["upstream_commit"] == UPSTREAM
    assert len({row["id"] for row in manifest["cases"]}) == len(manifest["cases"])
    (args.output / "cases.json").write_bytes(matrix_bytes)
    if args.native_results:
        if not args.reference:
            parser.error("comparison needs --reference")
        expected = json.loads(args.reference.read_text())
        actual = json.loads(args.native_results.read_text())
        assert expected["case_sha256"] == actual["case_sha256"] == matrix_sha256
        assert expected["backend"] == "torch" and actual["backend"] == "native"
        assert expected["torch_version"] == ORACLE_VERSION
        assert expected["torch_git_version"] == ORACLE_COMMIT
        assert [r["id"] for r in expected["results"]] == [r["id"] for r in actual["results"]]
        rows = []
        for reference, native in zip(expected["results"], actual["results"]):
            diff = differences(reference, native, reference["dtype"])
            rows.append({"id": reference["id"], "passed": not diff, "differences": diff})
        report = {"schema": "heptatorch.l1-f64.comparison.v1",
                  "case_sha256": matrix_sha256, "cases": len(rows),
                  "passed": sum(row["passed"] for row in rows),
                  "reference": pin(args.reference), "native": pin(args.native_results),
                  "policy": manifest["comparison_policy"],
                  "rows": rows}
        write(args.output / "report.json", report)
        print(json.dumps({k: report[k] for k in ("cases", "passed", "case_sha256")}))
        return 0 if all(row["passed"] for row in rows) else 1
    if not args.backend:
        parser.error("capture needs --backend")
    if args.backend == "native" and not args.binary:
        parser.error("native capture needs --binary")
    if args.backend == "torch":
        torch = importlib.import_module("torch")
        assert torch.__version__ == ORACLE_VERSION
        assert torch.version.git_version == ORACLE_COMMIT
        assert torch.backends.cpu.get_cpu_capability() == "AVX512"
    cases = [row for row in manifest["cases"] if args.filter in row["id"]]
    results = []
    for index, case in enumerate(cases):
        row = capture_case(args, case, index)
        results.append(row)
        write(args.output / "cases" / f"{index:04d}.json", row)
        print(json.dumps({"case": case["id"], "status": row["status"],
                          "cleanup_error": row.get("cleanup_error")}), flush=True)
    metadata = {"schema": "heptatorch.l1-f64.capture.v1", "backend": args.backend,
                "case_sha256": matrix_sha256, "upstream_commit": UPSTREAM,
                "cases": len(results), "results": results,
                "python": sys.version, "executable": sys.executable,
                "source": {name: pin(Path(__file__).parent / name) for name in ("cases.py", "run.py")}}
    if args.backend == "torch":
        torch = importlib.import_module("torch")
        metadata["torch_version"] = torch.__version__
        metadata["torch_git_version"] = torch.version.git_version
        metadata["torch_file"] = torch.__file__
        metadata["cpu_capability"] = torch.backends.cpu.get_cpu_capability()
        metadata["cpu_capability_environment"] = os.environ.get("ATEN_CPU_CAPABILITY")
        metadata["torch_num_threads"] = torch.get_num_threads()
    else:
        metadata["native_image"] = pin(args.binary)
        metadata["bindings"] = {p.name: pin(p) for p in sorted((args.bindings / "heptatorch").glob("*.py"))}
    write(args.output / "results.json", metadata)
    return 1 if any("cleanup_error" in row for row in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
