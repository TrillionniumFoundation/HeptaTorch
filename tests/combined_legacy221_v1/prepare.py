#!/usr/bin/env python3
"""Stage the entire original legacy221 corpus with explicit current2345 build custody."""
import argparse
import ast
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SUPPORT_SHA = "9fde9342e5a4d8f3ba60618bd59b8a0a0333f0ec20dd6cb644007a60a19b1e0d"
BRIDGE_SHA = "304c5511b09950c3b5b95b1147ce7f7488611a27d1865712969407c210c3899c"


def helper():
    path = HERE / "support.py"
    import hashlib
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SUPPORT_SHA
    spec = importlib.util.spec_from_file_location("combined_legacy221_complete_source_support", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def derive_sources(originals):
    h = helper()
    bridge = h.read(HERE / "build_bridge.py")
    h.need(h.identity(bridge)["sha256"] == BRIDGE_SHA, "whole current-image bridge")
    edits = {
        "build_binding.py": [(originals["build_binding.py"], bridge, 1)],
        "read_record.py": [('report["build"]["functions"]==2069',
                            'report["build"]["functions"]==2345', 1)],
        "execution_support.py": [
            ('"validate_reference.py")\n',
             '"validate_reference.py","README.md","run_original136.py",'
             '"frozen/original-build_binding.py","frozen/original-read_record.py",'
             '"frozen/original-execution_support.py","current-context.json",'
             '"original-source-lock.json","source-admission.json")\n', 1)]
    }
    derived = dict(originals)
    proofs = {}
    for name, replacements in edits.items():
        derived[name], proofs[name] = h.derive(originals[name], replacements)
        derived["frozen/original-" + name] = originals[name]
    for name, raw in originals.items():
        if name not in edits:
            h.need(derived[name] == raw, "every original numerical, IEEE, reference, graph and Owner byte unchanged")
    for name, raw in derived.items():
        if name.endswith(".py"):
            ast.parse(raw, filename=name)
    h.need(len(originals) == 19 and len(proofs) == 3 and len(derived) == 22,
           "whole original19 and exact three source adapters")
    return derived, proofs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-only", action="store_true")
    parser.add_argument("--application", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    h = helper()
    h.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "isolated asserted Python -I -S -B")
    lock, originals = h.original_sources()
    derived, proofs = derive_sources(originals)
    binding = h.binding()
    if args.source_only:
        h.need(args.application is None and args.output is None, "source-only preflight has no runtime arguments")
        print(json.dumps(dict(status="PASS_COMPLETE_LEGACY148_SOURCE_ADAPTERS_ONLY",
            original_files=19, source_adapters=3, immutable_numerical_gate=True,
            immutable_reference=True, immutable_graph_observer_and_IEEE_model=True,
            functions=h.FUNCTIONS, native_executed=False, actual_Torch_executed=False,
            original_qualification_transferred=False, source_inverses=proofs), sort_keys=True))
        return
    h.need(args.application is not None and args.output is not None, "explicit application and new output required")
    inputs = binding.Inputs()
    for path in (Path(__file__).resolve(), HERE / "support.py", HERE / "build_bridge.py",
                 HERE / "source-lock.json", h.ROOT / h.BINDING_PATH):
        inputs.read(path)
    checked_lock, checked = h.original_sources(inputs)
    h.need(checked_lock == lock and checked == originals, "whole original19 inputs unchanged")
    application = args.application.resolve(strict=True)
    before, inverse, binary, cold = binding.admit_application(application, inputs)
    h.need(before["functions"] == h.FUNCTIONS and binary == application / "native/heptatorch",
           "one exact current2345 native image")
    out = args.output.absolute()
    h.need(out == out.resolve() and not out.exists(), "fresh canonical complete preparation output")
    out.mkdir(parents=True)
    gate = out / "gate"
    gate.mkdir()
    context = dict(schema="heptatorch.combined-legacy221.current-context.v1",
        repository=str(h.ROOT), application=str(application), binary=str(binary),
        binding_path=h.BINDING_PATH, binding_sha256=h.BINDING_SHA,
        functions=h.FUNCTIONS, profile=h.PROFILE, source_sha256=before["source_sha256"],
        native_sha256=before["native_sha256"], units=before["units"],
        original2069_runtime_qualification_transferred=False)
    admission = dict(schema="heptatorch.combined-legacy221.source-admission.v1",
        status="PASS_COMPLETE_ORIGINAL148_SOURCE_INVERSES_ONLY",
        original_files=lock["files"], original_source_commit=lock["source_commit"],
        source_adapters=proofs, complete_original_source_inverses=True,
        original_numerical_graph_IEEE_input_owner_lifetime_and_rollback_predicates_unchanged=True,
        all_original148_cases_retained=True, expected_static_counts=lock["expected_static_counts"],
        original2069_runtime_qualification_transferred=False, native_executed=False,
        full_pytorch_rewrite_complete=False)
    derived["current-context.json"] = (json.dumps(context, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    derived["original-source-lock.json"] = h.read(HERE / "source-lock.json")
    derived["source-admission.json"] = (json.dumps(admission, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    h.need(len(derived) == 25, "exact complete staged25 source and context population")
    for relative, raw in derived.items():
        path = gate / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(raw)
        path.chmod(0o400)
    h.need({p.relative_to(gate).as_posix() for p in gate.rglob("*") if p.is_file()} == set(derived),
           "no omitted or unexplained staged producer")
    for relative, raw in derived.items():
        h.need(h.read(gate / relative) == raw, "whole source staging reread")
    after, inverse_after, _, cold_after = binding.admit_application(application, inputs)
    h.need(after == before and inverse_after == inverse and cold_after == cold,
           "complete current ancestry, source inverses and both cold artifact sets unchanged")
    report = dict(schema="heptatorch.combined-legacy221.preparation.v1",
        status="PASS_CURRENT2345_COMPLETE_LEGACY148_GATE_PREPARATION_ONLY",
        application=str(application), gate=str(gate), functions=h.FUNCTIONS, profile=h.PROFILE,
        source_sha256=before["source_sha256"], native_sha256=before["native_sha256"],
        original_files=19, staged_files=25, source_adapters=3,
        complete_original_source_inverses=True, original_numerical_predicates_unchanged=True,
        original_reference_unchanged=True, original_source_admission=admission,
        staged={str(gate / relative):h.identity(raw) for relative,raw in sorted(derived.items())},
        complete_inputs=inputs.recheck(), source_preparation_only=True,
        native_executed=False, actual_Torch_executed=False,
        original2069_runtime_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    h.dump(out / "report.json", report)
    print(json.dumps({k:report[k] for k in ("status","functions","original_files","staged_files","source_adapters")}))


if __name__ == "__main__":
    main()
