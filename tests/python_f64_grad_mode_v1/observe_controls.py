#!/usr/bin/env python3
"""Observe explicit gradient-edge changes and both public backward routes."""
import argparse
from contextlib import nullcontext
import importlib
import importlib.util
import json
from pathlib import Path
import sys
import warnings

OBSERVER = {"bytes": 12734, "sha256": "871e25b275505d1abc12ff3bb3a936dfd9a286df25c38b133163205e8f9be7ce"}


def matrix():
    return [{"id": "/".join(("float32", "source_requires_" + str(requires).lower(), mode, change, route)),
             "dtype": "float32", "source_requires": requires, "mode": mode,
             "change": change, "route": route}
            for requires in (False, True)
            for mode in ("enabled", "no_grad")
            for change in ("none", "enable", "disable_enable")
            for route in ("ordinary", "after_inplace_silu")]


def observe(b, case, out):
    out["mode_before"] = b.api.is_grad_enabled()
    if case["route"] == "after_inplace_silu":
        trigger = b.tensor([0.0])
        b.api.nn.functional.silu(trigger, inplace=True)
        out["trigger"] = b.describe(trigger)
        if b.native:
            assert b.session._requires_partial_backward
    leaf = b.tensor([[1.25, -0.0, -2.5], [3.0, 4.25, -1.0]], case["source_requires"])
    out["leaf_before"] = b.describe(leaf)
    with b.api.no_grad() if case["mode"] == "no_grad" else nullcontext():
        view = b.hold(leaf.reshape((3, 2)))
        out["view_inside"] = b.describe(view)
    out["view_outside"] = b.describe(view)
    if case["change"] == "disable_enable":
        view.requires_grad_(False)
        out["view_disabled"] = b.describe(view)
    if case["change"] != "none":
        view.requires_grad_(True)
        out["view_enabled"] = b.describe(view)
    if view.requires_grad:
        view.retain_grad()
    seed = b.tensor([[0.25, -0.5], [1.0, -1.5], [2.0, 0.75]])
    out["seed_before"] = b.describe(seed)
    out["backward_started"] = True
    view.backward(seed)
    out["backward_returned"] = True
    out["leaf_grad"] = b.describe(leaf.grad)
    out["view_grad"] = b.describe(view.grad)
    out["view_final"] = b.describe(view)
    out["leaf_final"] = b.describe(leaf)
    out["seed_final"] = b.describe(seed)


def main():
    p = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    p.add_argument("--observer", type=Path, required=True)
    p.add_argument("--backend", choices=("torch", "native"))
    p.add_argument("--bindings", type=Path)
    p.add_argument("--binary", type=Path)
    p.add_argument("--expected-sha256")
    p.add_argument("--reference", type=Path)
    p.add_argument("--candidate", type=Path)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode and sys.version_info[:2] == (3, 12)
    assert not args.output.exists()
    spec = importlib.util.spec_from_file_location("frozen_no_grad_view_observer", args.observer)
    base = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(base)
    assert base.pin(args.observer.read_bytes()) == OBSERVER
    source = base.pin(Path(__file__).read_bytes())
    cases = matrix()
    assert len(cases) == 24
    if args.reference:
        assert args.candidate
        expected, actual = (json.loads(path.read_bytes()) for path in (args.reference, args.candidate))
        assert expected["backend"] == "torch" and actual["backend"] == "native"
        assert expected["source"] == actual["source"] == source
        assert expected["observer"] == actual["observer"] == OBSERVER
        assert expected["matrix"] == actual["matrix"] == cases
        assert expected["torch_version"] == base.TORCH_VERSION and expected["torch_commit"] == base.TORCH_COMMIT
        differences = []
        for left, right in zip(expected["results"], actual["results"], strict=True):
            assert left["id"] == right["id"]
            if left["observation"] != right["observation"]:
                differences.append({"id": left["id"], "reference": left["observation"], "candidate": right["observation"]})
        leaks = [row["id"] for row in actual["results"] if not row["lifecycle"].get("all_released_to_initialized_baseline")]
        result = {"schema": "heptatorch.no-grad-edge-controls.comparison.v1", "cases": len(cases),
                  "status": "FAIL" if differences or leaks else "PASS", "source": source, "observer": OBSERVER,
                  "matching_observations": len(cases) - len(differences), "differences": differences,
                  "lifecycle_failures": leaks, "matrix": cases,
                  "reference": base.pin(args.reference.read_bytes()), "candidate": base.pin(args.candidate.read_bytes()),
                  "original_32_case_population_changed": False, "full_pytorch_rewrite_complete": False}
        base.save(args.output / "report.json", result)
        print(json.dumps({k: result[k] for k in ("status", "cases", "matching_observations", "lifecycle_failures")}))
        return 0 if result["status"] == "PASS" else 1
    if args.backend == "native":
        assert args.bindings and args.binary and args.expected_sha256 and sys.flags.no_site
        sys.path.insert(0, str(args.bindings.resolve(strict=True)))
        modules = {path.name: base.pin(path.read_bytes()) for path in sorted((args.bindings / "heptatorch").glob("*.py"))}
        assert len(modules) == 13
        assert base.pin(args.binary.read_bytes())["sha256"] == args.expected_sha256
    elif args.backend == "torch":
        torch = importlib.import_module("torch")
        assert torch.__version__ == base.TORCH_VERSION and torch.version.git_version == base.TORCH_COMMIT
    else:
        p.error("choose a backend or a comparison")
    base.save(args.output / "source" / "observe_controls.py", Path(__file__).read_bytes())
    base.save(args.output / "source" / "observe.py", args.observer.read_bytes())
    base.save(args.output / "matrix.json", cases)
    rows = []
    for index, case in enumerate(cases):
        backend, observation = None, {}
        lifecycle = {"errors": []}
        with warnings.catch_warnings(record=True) as captured:
            warnings.simplefilter("always")
            try:
                backend = base.Backend(args, case, args.output / "wire" / f"{index:03d}")
                observe(backend, case, observation)
            except Exception as error:
                observation["error"] = {"class": type(error).__name__, "message": str(error)}
            finally:
                if backend is not None:
                    lifecycle = backend.finish()
            observation["warnings"] = [{"class": type(w.message).__name__, "message": str(w.message)} for w in captured]
        row = {"id": case["id"], "observation": observation, "lifecycle": lifecycle}
        rows.append(row)
        base.save(args.output / "cases" / f"{index:03d}.json", row)
        print(json.dumps({"id": case["id"], "returned": "error" not in observation,
                          "clean": lifecycle.get("all_released_to_initialized_baseline")}), flush=True)
    result = {"schema": "heptatorch.no-grad-edge-controls.observation.v1", "backend": args.backend,
              "source": source, "observer": OBSERVER, "matrix": cases, "results": rows,
              "python": sys.version, "executable": sys.executable,
              "original_32_case_population_changed": False, "full_pytorch_rewrite_complete": False}
    if args.backend == "torch":
        result.update(torch_version=torch.__version__, torch_commit=torch.version.git_version)
    else:
        assert modules == {path.name: base.pin(path.read_bytes()) for path in sorted((args.bindings / "heptatorch").glob("*.py"))}
        result.update(modules=modules, native=base.pin(args.binary.read_bytes()))
        assert result["native"]["sha256"] == args.expected_sha256
    assert base.pin(Path(__file__).read_bytes()) == source and base.pin(args.observer.read_bytes()) == OBSERVER
    base.save(args.output / "results.json", result)
    print(json.dumps({"cases": len(rows), "backend": args.backend, "source": source}), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
