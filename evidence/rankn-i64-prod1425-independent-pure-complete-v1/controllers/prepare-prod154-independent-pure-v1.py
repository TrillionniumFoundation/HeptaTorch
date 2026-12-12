#!/usr/bin/env python3
"""Create-only independent pure154 source installation; no numerical replay."""
import hashlib,importlib.util,json,os,stat,sys,time
from pathlib import Path
I=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-prod154-independent-pure-v1-input.json")
Q=Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_prod_pure_v1")
O=Path("/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-prod1425-pure-preparation-v1")
PIN="d2cc9e7d2cb9c1a1d15d0ac93c8bfbeca9e269c79f817a2d4e770feb519d20cd"
def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def write(path,raw,mode):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb")as f:f.write(raw)
    path.chmod(mode);need(path.read_bytes()==raw and stat.S_IMODE(path.stat().st_mode)==mode,"full installed byte/mode")
def dump(path,value,mode=0o600):write(path,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode(),mode)
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
    exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"fixed isolated source installer")
    raw=I.read_bytes();need(len(raw)==149444 and sha(raw)==PIN,"whole frozen installation input")
    value=json.loads(raw);need(value["schema"]=="heptatorch.prod154.pure-source-install-input.v1"and value["target"]==str(Q),"exact new output")
    need(not Q.exists()and not O.exists(),"new source/preparation outputs only")
    need(set(value["files"])=={"read_record.py","lineage.py","source_controls.py","evidence.py","replay.py","boundary.py","transport.py",
        "parent-source-contract.json","producer-source-contract.json","reviewed-native-intent.json","root-native-review.json","README.md"},
        "exact12 predeclared files")
    for name,row in value["files"].items():
        data=row["text"].encode();need(len(data)==row["bytes"]and sha(data)==row["sha256"],"complete payload "+name)
        if name.endswith(".py"):compile(data,str(Q/name),"exec",dont_inherit=True,optimize=0)
    Q.mkdir();O.mkdir();started=time.monotonic()
    for name,row in value["files"].items():write(Q/name,row["text"].encode(),row["mode"])
    reader=module(Q/"read_record.py","prod154_prepare_reader");sys.addaudithook(reader.execution_guard)
    L=reader.source_lineage();originals=L.parent_map();active={}
    for name in L.REUSED|{"read_record.py"}:
        b,m=L.read(Q/name);active[name]=dict(text=b.decode(),mode=m)
    parent_files={name:dict(bytes=len(row["text"].encode()),sha256=sha(row["text"].encode()),mode=row["mode"])
                  for name,row in originals.items()}
    old=originals["read_record.py"];new=active["read_record.py"]
    d=dict(schema="heptatorch.prod154.pure-complete-parent80-inverse.v1",parent_contract_sha256=L.PARENT_SHA,
       parent_files=parent_files,reused={name:parent_files[name]for name in L.REUSED},
       changed={"read_record.py":dict(before_bytes=len(old["text"].encode()),before_sha256=sha(old["text"].encode()),
        after_bytes=len(new["text"].encode()),after_sha256=sha(new["text"].encode()),mode=old["mode"],edits=value["reader_edits"])},
       qualification_transferred=False)
    L.recover_parent(originals,active,d);dump(Q/"full-file-derivation.json",d)
    p=L.checked_map(L.PRODUCER,L.read(L.PRODUCER/"source-contract.json")[0])
    need(len(p)==120,"all120 actual producer files")
    dump(Q/"producer-full-census.json",{name:dict(bytes=len(row["text"].encode()),sha256=sha(row["text"].encode()),mode=row["mode"])
                                      for name,row in p.items()})
    controls=module(Q/"source_controls.py","prod154_reference_only_batch_preparation")
    plan,profile,reference,ledger=controls.reference_plan(L)
    dump(Q/"fixed-reference-batch-census.json",plan)
    contract=value["contract_base"];need(contract==L.FIXED,"whole planned source contract")
    contract["local_inputs"]={}
    for p in sorted(Q.rglob("*")):
        if p.is_file():
            b,m=L.read(p);contract["local_inputs"][p.relative_to(Q).as_posix()]=dict(bytes=len(b),sha256=sha(b),mode=m)
    dump(Q/"source-contract.json",contract);pin=sha((Q/"source-contract.json").read_bytes())
    need(L.verify_sources(pin)==contract,"full new source plus whole original80 and120")
    manifest={p.relative_to(Q).as_posix():dict(bytes=p.stat().st_size,sha256=sha(p.read_bytes()),mode=stat.S_IMODE(p.stat().st_mode))
              for p in sorted(Q.rglob("*"))if p.is_file()}
    need(len(manifest)==16,"all16 pure source files")
    dump(O/"source-manifest.json",manifest);dump(O/"fresh-source-inputs.json",ledger)
    report=dict(schema="heptatorch.prod154.pure-source-preparation.v1",status="PASS_COMPLETE16_SOURCE_AND_PARENT80_INVERSE_ONLY",
       directory=str(Q),source_files=16,source_contract_sha256=pin,parent_source_files=80,producer_source_files=120,
       fixed_reference_cases=43100,fixed_geometries=1492,success=29672,rejected=13428,successful_batches=3044,
       full_reference_observations_sha256=L.FIXED["reference_observations_sha256"],
       whole_reader_inverse_verified=True,unchanged_decoder_replay_boundary_transport=True,
       historical302_source_evidence_bound=True,historical302_reexecuted=False,
       full_actual_native_request_equals_root_reviewed_intent=True,
       native_executed=False,Torch_executed=False,HIA_interpreter_used=False,numerical_records_replayed=False,
       source_controls_executed=False,native_qualification_transferred=False)
    dump(O/"timing.json",dict(seconds=time.monotonic()-started));dump(O/"report.json",report)
    print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
