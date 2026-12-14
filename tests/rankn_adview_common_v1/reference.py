#!/usr/bin/env python3
"""Execute all 48 original frozen fill recipes with their unmodified semantic observer."""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import support


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    support.need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode,
                 "isolated private interpreter with original assertions")
    inventory = support.original_inventory()
    root = HERE / "original/reference"
    module = support.load(root / "runtime-rankn-fill163-semantic-diagnostic-v1.py",
                          "original_rankn_fill163_semantic_observer")
    inputs = json.loads((root / "runtime-rankn-fill163-semantic-inputs-v1.json").read_bytes())
    old_raw = (root / "observations.jsonl").read_bytes()
    old = [json.loads(row) for row in old_raw.splitlines()]
    support.need(len(old) == inputs["case_count"] == len(inputs["cases"]) == 48
                 and [row["spec"] for row in old] == inputs["cases"],
                 "entire original ordered 48-case denominator")
    import torch
    support.need(torch.__version__ == "2.15.0+cpu" and torch.version.cuda is None,
                 "fixed official CPU reference")
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    counts = dict(cases=0, success=0, rejected=0, fill_calls=0,
                  successful_fill_calls=0, rejected_fill_calls=0, construction_rejections=0)
    selected = []
    with (output / "observations.jsonl").open("xb") as stream:
        for index, recipe in enumerate(inputs["cases"]):
            observed = module.observe(torch, recipe)
            raw = (json.dumps(observed, sort_keys=True, allow_nan=False) + "\n").encode()
            stream.write(raw)
            stream.flush()
            support.need(observed == old[index], ("complete unchanged independent observation", index))
            counts["cases"] += 1
            counts["success" if observed["status"] == "SUCCESS" else "rejected"] += 1
            counts["fill_calls"] += len(observed["fill_steps"])
            counts["successful_fill_calls"] += sum(x["status"] == "SUCCESS" for x in observed["fill_steps"])
            counts["rejected_fill_calls"] += sum(x["status"] == "REJECTED" for x in observed["fill_steps"])
            counts["construction_rejections"] += observed["stage"] == "construction"
            if 36 <= index <= 39:
                selected.append(dict(index=index, status=observed["status"], original_line_sha256=support.sha(raw)))
    raw = (output / "observations.jsonl").read_bytes()
    support.need(raw == old_raw, "all complete 48 original observations byte-identical")
    support.need(counts["cases"] == 48 and len(selected) == 4, "no narrowed reference denominator")
    support.need(support.original_inventory() == inventory, "all executed original inputs unchanged")
    report = dict(schema="heptatorch.rankn-adview-common.fresh-reference.v1",
                  status="PASS_ALL48_ORIGINAL_SEMANTIC_OBSERVATIONS",
                  torch_version=torch.__version__, python=str(Path(sys.executable).resolve()),
                  counts=counts, planned_fill_calls=inputs["planned_fill_calls"],
                  observations=support.identity(output / "observations.jsonl"), original_inputs=inventory,
                  selected_AD_view_cases=selected, full_original_case_denominator=48,
                  original_observe_and_all_semantic_functions_unmodified=True,
                  complete_original_historical_observations_equal=True,
                  original_historical_main_custody_wrapper_executed=False,
                  current_complete_private_custody_provided_by_collector=True,
                  native_executed=False, full_pytorch_rewrite_complete=False)
    support.dump(output / "report.json", report)
    print(json.dumps(dict(status=report["status"], counts=counts), sort_keys=True))


if __name__ == "__main__":
    main()
