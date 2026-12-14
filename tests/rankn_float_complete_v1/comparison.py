#!/usr/bin/env python3
"""Execute/replay the unchanged original 916-case comparison controller."""
import argparse
import importlib.util
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("float_complete_adapters", HERE / "adapters.py")
a = importlib.util.module_from_spec(spec)
exec(compile((HERE / "adapters.py").read_bytes(), str(HERE / "adapters.py"), "exec"), a.__dict__)

import sys

def context(profile,build_report,binary):
    q=a.core(profile)
    sources=q.inputs("f32_div")[2]
    native=a.load(a.COMPARE/"native.py","unchanged_comparison_native")
    native.s.pin_helpers()
    return q,native,sources,a.binding(profile).bind_build(build_report,binary)

def route_build(module,profile):
    original=module.module
    binder=a.binding(profile)
    module.module=lambda path,name: binder if Path(path).resolve()==a.COMPARE/"check_build.py" else original(path,name)

def run(profile,binary,build_report,reference,output):
    q,native,sources,bound=context(profile,build_report,binary)
    fixed=a.fixed_reference("comparison",reference)
    route_build(native,profile)
    original_argv=sys.argv
    sys.argv=[str(a.COMPARE/"native.py"),"--binary",str(binary),"--build-report",str(build_report),
              "--reference",str(reference),"--output",str(output)]
    try:
        native.main()
    finally:
        sys.argv=original_argv
    report=json.loads((output/"report.json").read_bytes())
    inputs=json.loads((output/"inputs.json").read_bytes())
    a.need((report["cases"],report["calls"],report["frames"],report["owner_observations"])==(916,5496,9218,9160),
           "all original comparison recipes, operations, frames and Owners")
    for relative,digest in inputs["sources"].items():
        a.need(sources.get(relative)==digest,"every original comparison source was already pinned")

    a.need(report["build"]==inputs["build"]==bound and context(profile,build_report,binary)[2:]==(sources,bound)
           and fixed==a.fixed_reference("comparison",reference),"all build/source/reference inputs unchanged")
    q.retain_sources(output,sources)
    inputs.update(sources=sources,fixed_actual_reference_files=fixed,successor_adapter=a.scope(profile,"comparison"))
    report["successor_adapter"]=a.scope(profile,"comparison")
    a.write(output/"inputs.json",inputs,exclusive=False)
    a.write(output/"report.json",report,exclusive=False)
    return report

def replay(profile,execution,build_report,reference):
    q,native,sources,bound=context(profile,build_report,build_report.parent/"heptatorch")
    fixed=a.fixed_reference("comparison",reference)
    inputs=json.loads((execution/"inputs.json").read_bytes())
    a.need(inputs["sources"]==sources and inputs["fixed_actual_reference_files"]==fixed,"complete source/reference inventory")
    original=a.load(a.COMPARE/"replay.py","unchanged_comparison_physical_replay")
    route_build(original,profile)
    result=original.verify(execution,build_report,reference)

    a.need(context(profile,build_report,build_report.parent/"heptatorch")[2:]==(sources,bound)
           and fixed==a.fixed_reference("comparison",reference),"all replay inputs unchanged")
    result.update(successor_adapter=a.scope(profile,"comparison"),fixed_actual_reference_files=fixed,build=bound)
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile",required=True)
    for name in ("build-report","reference","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--binary",type=Path)
    parser.add_argument("--replay",type=Path)
    args=parser.parse_args()
    a.need(__debug__ and ((args.binary is None)!=(args.replay is None)),"choose execution or replay")
    if args.binary:
        result=run(args.profile,args.binary.resolve(),args.build_report.resolve(),args.reference.resolve(),args.output.resolve())
    else:
        result=replay(args.profile,args.replay.resolve(),args.build_report.resolve(),args.reference.resolve())
        a.write(args.output,result)
    print(json.dumps({k:v for k,v in result.items() if k not in ("sessions","owner_cas")},sort_keys=True))

if __name__=="__main__":
    main()
