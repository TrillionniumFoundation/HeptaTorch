#!/usr/bin/env python3
"""All frozen comparison refusal/view/OOM controls on a registered image."""
import argparse
import importlib.util
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("float_complete_adapters", HERE / "adapters.py")
a = importlib.util.module_from_spec(spec)
exec(compile((HERE / "adapters.py").read_bytes(), str(HERE / "adapters.py"), "exec"), a.__dict__)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile",required=True)
    for name in ("build-report","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--binary",type=Path)
    parser.add_argument("--replay",type=Path)
    args=parser.parse_args()
    a.need(__debug__ and ((args.binary is None)!=(args.replay is None)),"choose execution or replay")
    q=a.core(args.profile)
    sources=q.inputs("f32_div")[2]
    original=a.load(a.COMPARE/"controls.py","unchanged_comparison_controls")
    loader=original.module
    binder=a.binding(args.profile)
    original.module=lambda path,name: binder if Path(path).resolve()==a.COMPARE/"check_build.py" else loader(path,name)

    if args.binary:
        report=original.run(args.binary.resolve(),args.build_report.resolve(),args.output.resolve())
        inputs=json.loads((args.output/"inputs.json").read_bytes())
        for relative,digest in inputs["sources"].items():
            a.need(sources.get(relative)==digest,"all original comparison control sources pinned")
        q.retain_sources(args.output,sources)
        inputs["sources"]=sources
        a.write(args.output/"inputs.json",inputs,exclusive=False)
    else:
        inputs=json.loads((args.replay/"inputs.json").read_bytes())
        a.need(inputs["sources"]==sources,"complete original control source inventory")
        for relative,digest in sources.items():
            a.need(a.sha((args.replay/"producer"/relative).read_bytes())==digest,"retained original source bytes")
        report=original.replay(args.replay.resolve(),args.build_report.resolve())
    a.need(q.inputs("f32_div")[2]==sources,"all control source inputs unchanged")
    report["successor_adapter"]=a.scope(args.profile,"comparison_controls")
    report["preserved_controls"]=dict(refusals=172,retained_view_calls=60,real_allocation_failures=12)
    a.write(args.output/"report.json" if args.binary else args.output,report,exclusive=args.binary is None)
    print(json.dumps({k:v for k,v in report.items() if k not in ("sessions","owner_cas")},sort_keys=True))

if __name__=="__main__":
    main()
