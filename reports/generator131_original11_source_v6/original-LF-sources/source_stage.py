#!/usr/bin/env python3
"""Derive all original Generator sources with fixed exact2662 profile identity."""
import argparse
import json
from pathlib import Path
import stat
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common as C
assert sys.path.pop(0)==str(HERE)

EXTRA=("qualify.py","reference.py","reference.cpp","pytorch_cpu_generator_oracle.py","frozen/owner_integral.py")

def derive(S,base,parent,support,inputs):
    files,proofs,modes=base.derive(parent,inputs)
    changes=[
      ("functions == 740","functions == 2662",1),
      ("generator740-dispatch-UNBOUND","generator2662-dispatch-UNBOUND",1),
      ("heptatorch.generator740-dispatch-tensor-owner.v1","heptatorch.generator2662-dispatch-tensor-owner.v1",1),
      ("module.bind_profile(SOURCE,IMAGE,740)","module.bind_profile(SOURCE,IMAGE,2662)",1)]
    files["run.py"],proof= S.edited(files["run.py"],changes,{"tensor_owner"})
    proofs["run.py"]=dict(original_ABI59_derivation=proofs["run.py"],complete_tensor_owner_profile_successor=proof)
    manifest=json.loads(inputs.bind(parent/"package-manifest.json",S.ORIGINAL_QUALIFIER))
    for name in EXTRA:
        row=manifest["files"][name]
        raw=inputs.bind(parent/name,row["sha256"])
        C.need(len(raw)==row["bytes"] and stat.S_IMODE((parent/name).stat().st_mode)==row["mode"],"complete unchanged original extra source")
        files[name]=raw;modes[name]=row["mode"]
        proofs[name]=dict(original=S.pin(raw),derived=S.pin(raw),whole_original_inverse=True,all_bytes_unchanged=True)
    raw=inputs.bind(support/"tests/current_runtime_generator131.py",S.ORIGINAL_READER)
    edits=[
      ("aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c",S.SOURCE,1),
      ("083a92ad78977396f6d2cacff7b7f559cec4871dfcfb67624db48b6f8d64c3d5",S.IMAGE,1),
      ("functions == 800","functions == 2662",1),
      ("generator800-dispatch-UNBOUND","generator2662-dispatch-UNBOUND",1),
      ("heptatorch.generator800-dispatch-tensor-owner.v1","heptatorch.generator2662-dispatch-tensor-owner.v1",1),
      ("module.bind_profile(SOURCE, IMAGE, 800)","module.bind_profile(SOURCE, IMAGE, 2662)",1),
      ("heptatorch.generator800-current-native-qualification.v1","heptatorch.generator2662-current-native-qualification.v1",1),
      ("PASS_CURRENT800_GENERATOR131","PASS_CURRENT2662_GENERATOR131",1),
      ("current15","current51",10),
      ("len(objects) == 15","len(objects) == 51",1)]
    files["qualification-raw-reader.py"],proofs["qualification-raw-reader.py"]=S.edited(
       raw,edits,{"tensor_owner","audit_generator_reports","verify_current_object_links"})
    modes["qualification-raw-reader.py"]=420
    C.need(len(files)==14 and set(files)==set(proofs)==set(modes),"all14 complete sources")
    return files,proofs,modes

def verify(S,base,root,support,capsule,inputs):
    with S.fixture_modules(support,inputs) as modules:
        original=modules["current_runtime_generator_fixtures"].verify_qualifier740(root/"original740",inputs)
    files,proofs,modes=derive(S,base,root/"original740",support,inputs)
    members={name:dict(S.pin(raw),mode=modes[name]) for name,raw in files.items()}
    S.fixed_members(root/"qualifier",members,inputs)
    for name,raw in files.items():
        C.need(inputs.bind(root/"qualifier"/name)==raw,"whole executed original successor")
    report=json.loads(inputs.bind(root/"report.json"))
    C.need(report["status"]=="PASS_COMPLETE_ORIGINAL14_SOURCE_AND_EXACT2662_CAPSULE"
       and report["source_inverse"]==proofs and report["original_qualifier_proof"]==original
       and report["capsule"]==S.capsule(capsule,inputs)
       and report["native_executed"] is False and report["original131_qualified"] is False,"complete exact source stage")
    return report

def main():
    C.flags()
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("abi-repository","support","capsule","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--source-manifest-sha256",required=True)
    args=parser.parse_args()
    for name in ("abi_repository","support","capsule"):
        setattr(args,name,getattr(args,name).resolve(strict=True))
    out=args.output.absolute();C.need(not out.exists(),"fresh actual source stage");out.mkdir(parents=True)
    with C.abi(args.abi_repository) as modules:
        S=modules["support"];sys.addaudithook(S.pure_audit)
        inputs=S.Inputs();C.rebind(S,modules["admission_inputs"],inputs)
        own=C.own_sources(S,inputs,args.source_manifest_sha256)
        capsule=S.capsule(args.capsule,inputs)
        with S.fixture_modules(args.support,inputs) as fixtures:
            fixture=fixtures["current_runtime_generator_fixtures"]
            parent=fixture.restore_qualifier740(args.support,out/"original740",inputs)
            original=fixture.verify_qualifier740(parent,inputs)
        files,proofs,modes=derive(S,modules["stage"],parent,args.support,inputs)
        for name,raw in files.items():
            path=out/"qualifier"/name;path.parent.mkdir(parents=True,exist_ok=True)
            with path.open("xb") as stream:stream.write(raw)
            path.chmod(modes[name]);inputs.bind(path)
            if name.endswith(".py"):compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
        report=dict(schema="heptatorch.generator131.complete14-source.exact2662.v1",
          status="PASS_COMPLETE_ORIGINAL14_SOURCE_AND_EXACT2662_CAPSULE",source_inverse=proofs,
          original_qualifier_proof=original,original_qualifier_files=63,derived_files=14,
          capsule=capsule,own_sources=own,inputs=inputs.finish(),
          native_executed=False,Torch_executed=False,original131_qualified=False,
          original35_qualified=False,historical_full20_source_lineage_replayed=False,
          full_pytorch_rewrite_complete=False)
        S.save(out/"report.json",report)
        print(json.dumps({key:report[key] for key in ("status","derived_files","native_executed","original131_qualified")},sort_keys=True))
    return 0

if __name__=="__main__":raise SystemExit(main())

