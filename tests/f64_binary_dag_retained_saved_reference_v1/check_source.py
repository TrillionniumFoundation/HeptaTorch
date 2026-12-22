#!/usr/bin/env python3
"""Load the real oracle worker and driver without Torch, processes, or an image."""
import argparse
import ast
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
