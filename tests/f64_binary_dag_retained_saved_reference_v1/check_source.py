#!/usr/bin/env python3
"""Load the real oracle worker and driver without Torch, processes, or an image."""
import argparse
import ast
import os
import tempfile
from pathlib import Path
import sys

DENIED = []
def audit(event, arguments):
    if event in ("subprocess.Popen", "os.system", "os.posix_spawn", "socket.connect", "ctypes.dlopen"):
        DENIED.append(event)
        raise RuntimeError("reference SOURCE preflight forbids execution: " + event)

sys.addaudithook(audit)
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C


def cache_role_controls(private, output):
    rows = []
    environment_before = dict(os.environ)
    with tempfile.TemporaryDirectory(prefix="private-cache-controls-", dir=output) as tmp:
        root = Path(tmp)
        good = root / "good"
        good.mkdir()
        folder = good / "private-reference-custody"
        folder.mkdir()
        expected = dict(ATEN_CPU_CAPABILITY="avx2", OMP_NUM_THREADS="1",
                        MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
                        TORCHINDUCTOR_CACHE_DIR=str(folder / "torchinductor-cache"))
        C.need(private.declared_environment_updates(good) == expected,
               "one exact private cache update before directory creation")
        rows.append(dict(name="exact-before-cache", accepted=True,
                         classification="SOURCE_FILESYSTEM_CONTROL"))
        (folder / "torchinductor-cache").mkdir()
        C.need(private.declared_environment_updates(good) == expected,
               "same exact cache update for pure readback")
        rows.append(dict(name="exact-existing-cache", accepted=True,
                         classification="SOURCE_FILESYSTEM_CONTROL"))
        def reject(name, argument):
            try:
                private.declared_environment_updates(argument)
            except (ValueError, FileNotFoundError, NotADirectoryError):
                rows.append(dict(name=name, rejected=True,
                                 classification="SOURCE_FILESYSTEM_CONTROL"))
            else:
                raise ValueError("private cache source control accepted: " + name)
        reject("relative-output", Path("relative-output"))
        reject("missing-output", root / "missing")
        regular = root / "regular-output"
        regular.write_bytes(b"source-only")
        reject("regular-file-output", regular)
        no_custody = root / "no-custody"
        no_custody.mkdir()
        reject("missing-custody", no_custody)
        linked_output = root / "linked-output"
        linked_output.symlink_to(good, target_is_directory=True)
        reject("symlink-output", linked_output)
        linked_custody = root / "linked-custody"
        linked_custody.mkdir()
        (linked_custody / "private-reference-custody").symlink_to(folder, target_is_directory=True)
        reject("symlink-custody", linked_custody)
        linked_cache = root / "linked-cache"
        linked_cache.mkdir()
        (linked_cache / "private-reference-custody").mkdir()
        (linked_cache / "private-reference-custody" / "torchinductor-cache").symlink_to(
            folder / "torchinductor-cache", target_is_directory=True)
        reject("symlink-cache", linked_cache)
        file_cache = root / "file-cache"
        file_cache.mkdir()
        (file_cache / "private-reference-custody").mkdir()
        (file_cache / "private-reference-custody" / "torchinductor-cache").write_bytes(b"source-only")
        reject("regular-file-cache", file_cache)
    C.need(dict(os.environ) == environment_before and len(rows) == 10,
           "cache SOURCE controls did not initialize or alter the environment")
    return rows


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--contract-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    C.environment(torch=False)
    output = args.output.absolute()
    C.need(output.resolve() == output and not output.exists(), "fresh SOURCE-only evidence")
    output.mkdir(parents=True)
    report = dict(schema="heptatorch.f64-binary-deep-saved.source-preflight.v1",
                  status="FAIL", CPython_source_executed=True, Torch_executed=False,
                  native_executed=False, HIA_qualification_granted=False,
                  compiled_sources=[], loader_contexts=[])
    env = primary = None
    try:
        env = C.sources(args.contract_sha256)
        d = env["declaration"]
        C.need(C.ROOT / d["entry_points"]["source_checker"] == Path(__file__).resolve(),
               "actual complete SOURCE checker body")
        for field, root in (("basis_files", C.BASIS), ("production_files", C.ROOT)):
            for pin in d[field]:
                path, raw = C.bind_source(env["inputs"], root, pin)
                if path.suffix == ".py":
                    compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
                    report["compiled_sources"].append(pin)
        for role in ("worker", "runner"):
            actual = C.module(env, C.ROOT / d["entry_points"][role], "deep_saved_preflight_" + role)
            loaded, modules = actual.source_inputs(args.contract_sha256)
            C.need(loaded["contract"] == env["contract"] and loaded["producer"] == C.BASIS
                   and set(modules) == {"observer", "private", "supervisor", "verifier"},
                   "actual immutable reference source loader context")
            C.need(callable(modules["observer"].collect_reference)
                   and callable(modules["private"].begin) and callable(modules["private"].finish)
                   and callable(modules["private"].read) and callable(modules["supervisor"].execute),
                   "unchanged original execution interfaces are real callables")
            loaded["inputs"].recheck()
            report["loader_contexts"].append(dict(role=role, contract=loaded["contract"],
                                                  complete_inputs=loaded["inputs"].rows))
        report["private_cache_source_controls"] = cache_role_controls(modules["private"], output)
        observer_pin = next(pin for pin in d["production_files"]
                            if pin["path"] == d["entry_points"]["observer"])
        _, raw = C.bind_source(env["inputs"], C.ROOT, observer_pin)
        tree = ast.parse(raw)
        entry = [node for node in tree.body
                 if isinstance(node, ast.FunctionDef) and node.name == "collect_reference"]
        C.need(len(entry) == 1 and [a.arg for a in entry[0].args.args]
               == ["torch", "provenance", "retained"], "actual complete observer caller-owned API")
        C.need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules)
               and DENIED == [], "SOURCE has not imported Torch or invoked a process")
        report.update(status="PASS_COMPLETE_REFERENCE_SOURCE_LOADERS_ONLY",
                      contract=env["contract"], full_worker_and_runner_loaders=2,
                      actual_reference_pending=True)
    except BaseException as exc:
        primary = exc
        report["complete_failure"] = C.error(exc)
    finally:
        if env is not None:
            report["complete_inputs"] = env["inputs"].rows
        report["denied_execution_events"] = list(DENIED)
        try:
            C.save_exact(output / "report.json", report)
        except BaseException as exc:
            if primary is None:
                primary = exc
            else:
                primary.add_note("SOURCE report persistence also failed: " + repr(C.error(exc)))
        if primary is not None:
            raise primary.with_traceback(primary.__traceback__)
    print(report["status"], flush=True)


if __name__ == "__main__":
    main()
