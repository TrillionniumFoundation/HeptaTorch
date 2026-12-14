#!/usr/bin/env python3
"""Fresh complete original24 Torch observations through the unchanged VJP observer."""
import argparse
import json
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import support

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    support.need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode
                 and not sys.flags.no_site and sys.version_info[:2]==(3,12),
                 "fresh isolated dedicated CPython3.12")
    inventory=support.original_inventory()
    framework=support.reference_framework()
    core=framework.records
    recipes_raw=(HERE/"original/frozen-recipes24.jsonl").read_bytes()
    specs=core.frozen_recipes(recipes_raw)
    support.need(b"".join(core.canonical(row)+b"\n" for row in framework.recipes.rows())==recipes_raw,
                 "all24 unchanged original recipes and exact Python integer semantics")
    import torch
    support.need(torch.__version__=="2.15.0+cpu" and torch.version.cuda is None,
                 "fixed official CPU reference")
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    output=args.output.resolve()
    output.mkdir(parents=True,exist_ok=False)
    rows=[]
    snapshots=0
    try:
        with (output/"observations.jsonl").open("xb") as stream:
            for spec in specs:
                observed=framework.observer.observe_one(torch,spec)
                raw=core.canonical(observed)+b"\n"
                stream.write(raw)
                stream.flush()
                support.need(core.canonical(observed["spec"])==core.canonical(spec)
                             and observed["implementation_domain"]==spec["implementation_domain"]
                             and observed["forward_reference_credit"] is False,
                             "whole original recipe and observation retained")
                snapshots+=len(core.snapshot_tree(observed,"case-"+str(spec["index"])))
                rows.append(dict(index=spec["index"],status=observed["status"],stage=observed["stage"],
                    implementation_domain=spec["implementation_domain"],record=core.source_identity(raw)))
        raw=(output/"observations.jsonl").read_bytes()
        support.need(len(rows)==24 and [row["index"] for row in rows]==list(range(24)),
                     "entire fixed24 denominator")
        counts=dict(cases=24,supported=12,unsupported=12,
                    success=sum(row["status"]=="ok" for row in rows),
                    errors=sum(row["status"]=="error" for row in rows),
                    snapshots=snapshots,fields=snapshots*17)
        report=dict(schema="heptatorch.typed-vjp166.fixed24-reference-report.v2",
            status="PASS_REFERENCE_CAPTURE_FIXED24",recipes=core.source_identity(recipes_raw),
            observations=core.source_identity(raw),rows=rows,cases=24,
            observed_successes=counts["success"],observed_errors=counts["errors"],
            snapshot_count=snapshots,observed_fields=snapshots*17,counts=counts,
            torch_version=torch.__version__,python=str(Path(sys.executable).resolve()),
            original_inputs=inventory,full_original_case_denominator=24,
            original_observer_and_recipes_unmodified=True,
            raw_gradient_and_export_metadata_observed_separately=True,
            implementation_labels_never_filter_reference=True,
            current_complete_private_custody_provided_by_collector=True,
            old_forward_credit=False,native_executed=False,full_pytorch_rewrite_complete=False)
        validation=core.inspect_reference(raw,report,recipes_raw)
        support.need(validation["all12_math_and_export_consistent"]
                     and validation["all_complete_input_images_unchanged"],
                     "all supported raw-gradient math and all17 normalized output fields")
        support.need(support.original_inventory()==inventory,"all original producers unchanged")
        support.dump(output/"report.json",report)
        support.dump(output/"validation.json",validation)
        print(json.dumps(dict(status=report["status"],counts=counts),sort_keys=True))
    except BaseException as error:
        support.dump(output/"failure.json",dict(status="FAIL",error_type=type(error).__name__,
            error=str(error),traceback=traceback.format_exc(),completed_rows=rows,
            all_partial_observations_preserved=True,automatic_retry=False))
        raise

if __name__=="__main__":
    main()
