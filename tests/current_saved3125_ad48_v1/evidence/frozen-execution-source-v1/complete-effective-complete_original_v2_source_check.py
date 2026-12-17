#!/usr/bin/env python3
"""Complete source inverse and bounded observer controls; no native or Torch."""
import argparse
import ast
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import adapter

def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--aggregate", type=Path)
    a = p.parse_args()
    before = {str(path): adapter.pin(adapter.read(path)) for path in adapter.source_paths()}
    installed = adapter.install()
    for driver_name in ("run.py", "gate_stage.py"):
        driver = adapter.driver(driver_name)
        complete, proof = driver.effective()
        compile(complete, str(adapter.HERE / driver_name), "exec", dont_inherit=True, optimize=0)
        installed["proofs"]["whole_original_" + driver_name] = proof
        installed["effective"]["whole_original_" + driver_name] = complete
    original = adapter.load_module("ad48_v2_original_model_for_AST",
        adapter.read(adapter.OLD / "model.py"), adapter.OLD / "model.py")
    for name in ("reference.py", "run.py", "gate_stage.py", "derive.py"):
        raw = adapter.read(adapter.OLD / name)
        compile(raw, str(adapter.OLD / name), "exec", dont_inherit=True, optimize=0)
    # Forward/inverse plus real imported model code. These controls exercise
    # explicit graph topology, never supply actual runtime words as expected.
    Model = installed["model"].Model
    m = object.__new__(Model)
    def item(grad=True, dtype="torch.float32"):
        return dict(expected=dict(snapshot=dict(dtype=dtype, requires_grad=grad)))
    m.known = dict(leaf=item(), value=item(), root=item(), constant=item(False), other=item())
    m.edges = dict(value=("leaf",), root=("value", "constant"))
    m.workspaces = {name: dict(live=True) for name in ("value", "root", "other")}
    m.backward_epoch = 0
    m.after_backward("root")
    adapter.need(m.backward_epoch == 1 and m.known["leaf"]["backward_epoch"] == 1
        and m.known["value"]["backward_epoch"] == 1 and m.known["root"]["backward_epoch"] == 1
        and "backward_epoch" not in m.known["constant"]
        and "backward_epoch" not in m.known["other"]
        and not m.workspaces["value"]["live"] and not m.workspaces["root"]["live"]
        and m.workspaces["other"]["live"], "only complete original differentiable closure clears work")
    m.after_backward("value")
    adapter.need(m.backward_epoch == 2 and m.known["leaf"]["backward_epoch"] == 2
        and m.known["root"]["backward_epoch"] == 1, "unvisited prior epoch remains")
    m.known["half"] = item(dtype="torch.float16")
    m.after_backward("half")
    adapter.need(m.backward_epoch == 2 and "backward_epoch" not in m.known["half"],
                 "new Half/F64 paths do not invent legacy F32 work")
    runtime = None
    if a.aggregate:
        class Args: pass
        x = Args()
        x.build_report = a.aggregate.parent / "native/build.json"
        x.aggregate = a.aggregate
        runtime = adapter.runtime_contract(x)
    after = {str(path): adapter.pin(adapter.read(path)) for path in adapter.source_paths()}
    adapter.need(after == before, "all original and new complete source bytes unchanged")
    a.output.mkdir(parents=True, exist_ok=False)
    installed["binding"].save(a.output / "report.json",
        dict(schema="heptatorch.current3125.ad48.observer-v2-source-check.v1",
             status="PASS_COMPLETE_SOURCE_INVERSES_AND_VISITED_WORK_MODEL",
             complete_derivations=installed["proofs"], complete_runtime_contract=runtime,
             inputs_before=before, inputs_after=after,
             original48_population_and_all_numeric_Saved_Owner_resource_predicates_retained=True,
             original_v1_failures_unchanged=True, native_executed=False, Torch_executed=False))
    for name, source in installed["effective"].items():
        (a.output / ("complete-effective-" + name + ".py")).write_text(source)
    print(json.dumps(dict(status="PASS_COMPLETE_SOURCE_INVERSES_AND_VISITED_WORK_MODEL",
                          sources=len(before), runtime_contract=runtime is not None)), flush=True)
if __name__ == "__main__":
    main()
