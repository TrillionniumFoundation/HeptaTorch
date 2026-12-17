#!/usr/bin/env python3
"""Observe the new complete cold build, then require the entire seven-build admission."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
def load(name):
    spec=importlib.util.spec_from_file_location("layout_observe_"+name,HERE/(name+".py"))
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument("--execution-root",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    if not(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):p.error("use Python -I -S -B")
    b=load("binding");root=a.execution_root.absolute();out=a.output.absolute()
    b.need(not out.exists() and out.parent.is_dir() and not (HERE/"execution-lock.json").exists(),"fresh actual2763 observation and output")
    out.mkdir();build=root/"common2763-build";module,derivation=load("admission").load()
    result=module.reader.bind(build/"native/build.json",build/"native/heptatorch",b.SOURCE)
    native=json.loads((build/"native/build.json").read_bytes())
    b.need(result["source_sha256"]==b.SOURCE and result["functions"]==2763,"actual full2763 source, ELF and unit readback")
    observed=dict(status="OBSERVED_COMPLETE_COLD_BUILD",functions=2763,source_sha256=b.SOURCE,
        native_sha256=result["native_sha256"],units=result["objects"],portable_inputs=len(native["inputs"]))
    b.need(len(native["processes"])==observed["units"]+1,"all actual compile/link streams before emitting execution identity")
    b.save(HERE/"execution-lock.json",observed);b.save(out/"observed-execution-lock.json",observed)
    from types import SimpleNamespace
    args=SimpleNamespace(binary=build/"native/heptatorch",build_report=build/"native/build.json",
        parent_source=root/"common2712-build/aggregate.hepta",parent_build_report=root/"common2712-build/native/build.json",
        seed_parent_source=root/"common2711-build/aggregate.hepta",seed_parent_build_report=root/"common2711-build/native/build.json",
        ancestor_source=root/"common2699-build/aggregate.hepta",ancestor_build_report=root/"common2699-build/native/build.json",
        base_build_report=root/"common2678-build/native/build.json",common_build_report=root/"common2671-build/native/build.json",
        donor_parent_source=root/"donor2553/aggregate.hepta",
        layout_build_report=root/"common2713-build/native/build.json")
    before=b.bind(args);after=b.bind(args)
    b.need(before==after and json.loads((HERE/"execution-lock.json").read_bytes())==observed,
        "all seven actual builds and every source/object/input/stream identical across complete recheck")
    b.save(out/"complete-build-before.json",before);b.save(out/"complete-build-after.json",after)
    report=dict(status="PASS_OBSERVED_COMPLETE_COLD2763_AND_ALL_SIX_BASE_BUILDS",observed_execution=observed,
        complete_seven_build_admission=before,admission_inverse=derivation,native_executed=False,
        numerical_qualification=False,whole_input_source_process_object_readback=True)
    b.save(out/"report.json",report)
    print(json.dumps(dict(status=report["status"],functions=2763,units=observed["units"],native_sha256=observed["native_sha256"])))
if __name__=="__main__":main()
