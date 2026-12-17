#!/usr/bin/env python3
"""Execute the exact typed matmul94 observer on the separately cold-built native image."""
import ast,hashlib,importlib.util,json,stat,sys
from pathlib import Path
ROOT=Path("/data/heptatorch-root-typed-matmul94-v1")
PACKET=Path("/data/heptatorch-root-typed-matmul94-v1-source.json")
PACKET_SHA="17867340d13233bd741a7943398ce0a33c4eebe575d2757802f65fef973f1998"
SOURCE="d1bccbec4311f08cbc1ee7de4878379479da92611d1b42aa8c6e2bcdbf2bd8f8"
ELF="b7917529d37d49de54adacab6bdd4f377d738f74e50098a2e764869854c2a539"
BUILD=Path("/data/heptatorch-root-half-matmul2789-v1/paired/native-first")
SUPERVISOR=Path("/data/heptatorch-native2774-v12-retained160-candidate-v1/supervisor/process.py")
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),blob=hashlib.sha1(("blob "+str(len(raw))+"\0").encode()+raw).hexdigest())
def save(path,value):
    with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2)+"\n")
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated observer launcher")
    raw=PACKET.read_bytes();need(pin(raw)["sha256"]==PACKET_SHA,"whole frozen observer packet")
    packet=json.loads(raw);need(len(packet["files"])==11,"all original and successor observer sources")
    need(hashlib.sha256((BUILD/"runtime.hepta").read_bytes()).hexdigest()==SOURCE and hashlib.sha256((BUILD/"heptatorch").read_bytes()).hexdigest()==ELF,"actual original complete image and source")
    need(hashlib.sha256(SUPERVISOR.read_bytes()).hexdigest()=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523","whole original supervisor")
    ROOT.mkdir(parents=True,exist_ok=False);source=ROOT/"source";source.mkdir()
    identities={}
    for name,row in packet["files"].items():
        need(Path(name).name==name and name not in (".",".."),"contained source")
        b=row["text"].encode();need(pin(b)=={k:row[k] for k in ("bytes","sha256","blob")},"complete supplied bytes")
        if name.endswith(".py"):ast.parse(b,filename=name)
        p=source/name;p.write_bytes(b);p.chmod(row["mode"])
        need(p.read_bytes()==b and stat.S_IMODE(p.stat().st_mode)==row["mode"],"whole materialized bytes and mode")
        identities[name]={**pin(b),"mode":row["mode"]}
    inverse=json.loads((source/"probe-inverse.json").read_bytes());body=(source/"probe.py").read_text()
    for e in reversed(inverse["edits"]):
        need(body.count(e["after"])==e["count"],"all observer inverse occurrences")
        body=body.replace(e["after"],e["before"])
    need(body.encode()==(source/"basis-probe-f64-v2.py").read_bytes(),"whole original observer restored")
    save(ROOT/"source-materialization.json",dict(status="PASS_COMPLETE_TYPED_MATMUL94_OBSERVER_SOURCE",files=identities,packet=pin(raw),whole_original_observer_inverse=True))
    spec=importlib.util.spec_from_file_location("typed_matmul94_original_supervisor",SUPERVISOR)
    process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
    (ROOT/"process").mkdir()
    argv=[sys.executable,"-I","-S","-B",str(source/"probe.py"),"--build-directory",str(BUILD),"--expected-source-sha256",SOURCE,"--output",str(ROOT/"native94")]
    receipt=process.execute(argv,ROOT/"process",1800,cwd=ROOT,mirror_stderr=True)
    save(ROOT/"actual-receipt.json",receipt)
    need(receipt.get("started") is True and receipt.get("stdout_EOF") is True and receipt.get("stderr_EOF") is True and not receipt.get("forced_cleanup") and not any(receipt.get(k) for k in ("timed_out","execution_error","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"complete actual observer process")
    raw_report=(ROOT/"native94/report.json").read_bytes();report=json.loads(raw_report)
    summary=dict(status="PASS_ACTUAL_TYPED_MATMUL94_NORMAL_AND_OWNER" if receipt["exit_code"]==0 and not report["failed_cases"] else "FAIL_ACTUAL_TYPED_MATMUL94_NORMAL_AND_OWNER",
        cases=report["cases"],failed_cases=report["failed_cases"],frames=report["frames"],complete_Owner_endpoints=report["complete_Owner_endpoints"],
        source_sha256=SOURCE,native_sha256=ELF,native_report=pin(raw_report),actual_receipt=receipt,
        native_executed=True,Torch_executed=False,numeric_qualification=False,full_pytorch_rewrite_complete=False)
    save(ROOT/"report.json",summary)
    print(json.dumps({k:summary[k] for k in ("status","cases","failed_cases","frames","complete_Owner_endpoints","native_report")},sort_keys=True),flush=True)
    return 0 if summary["status"].startswith("PASS_") else 1
if __name__=="__main__":raise SystemExit(main())
