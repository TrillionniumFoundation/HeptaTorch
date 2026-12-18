#!/usr/bin/env python3
"""Complete repaired-image source inverses and original206 preparation contracts."""
import ast,hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(value,message):
    if not value: raise ValueError("full35 FMA source: "+message)
def pin(raw): return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def inverse(before,actual,proof):
    current=before
    for row in proof["edits"]:
        left,right,at=row["before"].encode(),row["after"].encode(),row["offset"]
        need(current[at:at+len(left)]==left,"complete forward context")
        current=current[:at]+right+current[at+len(left):]
    need(current==actual,"whole source forward equality")
    for row in reversed(proof["edits"]):
        left,right,at=row["before"].encode(),row["after"].encode(),row["offset"]
        need(current[at:at+len(right)]==right,"complete reverse context")
        current=current[:at]+left+current[at+len(right):]
    need(current==before,"whole source inverse equality")
    return dict(original=pin(before),actual=pin(actual),whole_original_inverse=True,edits=len(proof["edits"]))
def check():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "original isolated assertions-enabled interpreter")
    lock=json.loads((HERE/"source-lock.json").read_bytes())
    actual={}
    for name,want in lock["files"].items():
        raw=(HERE/name).read_bytes()
        need(pin(raw)==want,"complete source input: "+name)
        actual[name]=raw
        if name.endswith(".py"): compile(raw,str(HERE/name),"exec",dont_inherit=True,optimize=0)
    pairs=(
       ("basis-builder_bridge3395.py","builder_bridge.py","builder-bridge-inverse.json"),
       ("basis-profile3395.py","profile.py","profile-inverse.json"),
       ("basis-source_inverse3395.py","source_inverse.py","source-inverse-derivation.json"),
       ("basis-prepare_execution3395.py","prepare_execution.py","preparation-successor-inverse.json"),
       ("basis-prepare_execution.py","basis-prepare_execution3395.py","original-preparation-inverse.json"))
    proofs=[];controls=[]
    for old,new,p in pairs:
        proof=json.loads(actual[p]);row=inverse(actual[old],actual[new],proof)
        decl=lambda raw:[x.name for x in ast.parse(raw).body if isinstance(x,(ast.FunctionDef,ast.ClassDef))]
        need(decl(actual[old])==decl(actual[new]),"whole original top-level declaration census")
        row["original_top_level_declarations_unchanged"]=True;proofs.append(row)
        corrupt=actual[new]+b"# explicit corruption control\n"
        try: inverse(actual[old],corrupt,proof)
        except ValueError as error: controls.append(dict(file=new,rejected=True,reason=str(error)))
        else: raise ValueError("actual changed complete source incorrectly accepted")
    policy=json.loads(actual["policy.json"])
    need(policy["schema"]=="heptatorch.original35.actual3395fma.full-cold-policy.v1"
         and (policy["functions"],policy["units"],policy["products_per_build"])==(3395,29,94)
         and len(policy["shared_files"])==21,"real repaired cold/source cardinalities")
    need(policy["source"]["sha256"]=="b5a45c8d53ca2ea04921664b6dd9fc2b1338662ea25311f143753ee909f02dc9"
         and policy["native"]["sha256"]=="c203122e7e0fe2e89b0035336a2f52c228d99f4a8c5a02eb1a6460d7994938f7",
         "actual complete repaired candidate")
    need(len(controls)==5,"all whole-source corruption controls")
    for name,raw in actual.items(): need((HERE/name).read_bytes()==raw,"entire declared source unchanged")
    return dict(status="PASS_COMPLETE_FMA_FULL35_SOURCE_INVERSES_ONLY",sources=len(actual),inverses=proofs,
                corruption_controls=controls,original_registered_observers=206,
                original_groups=35,original_cases=16365,additional_f64_cases=1124,
                additional_f64_sessions=1175,original_source33_executed=False,
                native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
if __name__=="__main__": print(json.dumps(check(),sort_keys=True))
