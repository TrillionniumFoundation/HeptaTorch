#!/usr/bin/env python3
"""Execute original63->14 whole-source derivation against the actual copied207 inputs."""
import argparse
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import source as B
assert sys.path.pop(0)==str(HERE)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("abi-repository","native-source","support","capsule","output"):
        p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--source-manifest-sha256",required=True)
    args=p.parse_args()
    for name in ("abi_repository","native_source","support","capsule"):
        setattr(args,name,getattr(args,name).resolve(strict=True))
    out=args.output.absolute()
    C,F=B.load_native(args.native_source);C.flags()
    C.need(not out.exists(),"fresh actual copy-lineage source stage");out.mkdir(parents=True)
    with C.abi(args.abi_repository) as modules:
        S=modules["support"];sys.addaudithook(S.pure_audit)
        inputs=S.Inputs();C.rebind(S,modules["admission_inputs"],inputs)
        producer=B.own(S,inputs,args.source_manifest_sha256)
        native_source=C.own_sources(S,inputs,B.NATIVE_INDEX)
        copy=S.module(HERE/"copy_capsule.py","complete_original_copy_admission",inputs,B.COPY_SOURCE)
        copy.install(S,inputs,args.capsule)
        capsule=S.capsule(args.capsule,inputs)
        with S.fixture_modules(args.support,inputs) as fixtures:
            fixture=fixtures["current_runtime_generator_fixtures"]
            parent=fixture.restore_qualifier740(args.support,out/"original740",inputs)
            original=fixture.verify_qualifier740(parent,inputs)
        files,proofs,modes=F.derive(S,modules["stage"],parent,args.support,inputs)
        for name,raw in files.items():
            path=out/"qualifier"/name;path.parent.mkdir(parents=True,exist_ok=True)
            with path.open("xb") as stream:stream.write(raw)
            path.chmod(modes[name]);inputs.bind(path)
            if name.endswith(".py"):compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
        report=dict(schema="heptatorch.generator131.complete14-source.exact2662-ordinary-copy.v1",
          status="PASS_COMPLETE_ORIGINAL14_SOURCE_AND_EXACT2662_CAPSULE",
          source_inverse=proofs,original_qualifier_proof=original,original_qualifier_files=63,derived_files=14,
          capsule=capsule,own_sources=native_source,new_copy_lineage_sources=producer,
          inputs=inputs.finish(),native_executed=False,Torch_executed=False,original131_qualified=False,
          original35_qualified=False,historical_full20_source_lineage_replayed=False,
          full_pytorch_rewrite_complete=False)
        S.save(out/"report.json",report)
        C.need(F.verify(S,modules["stage"],out,args.support,args.capsule,inputs)==report,
               "full original source verifier repeated on actual ordinary-copy lineage")
        inputs.finish()
        print(json.dumps({k:report[k] for k in ("status","derived_files","native_executed","original131_qualified")},sort_keys=True))
    return 0
if __name__=="__main__":raise SystemExit(main())
