#!/usr/bin/env python3
"""Closed whole source and inverse checks only; no Torch import or native execution."""
import argparse,ast,hashlib,json,stat,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def verify_inverse(raw,base,record):
    need(pin(raw)==record["derived"] and pin(base)==record["basis"],"whole source identity")
    text=raw.decode()
    for e in reversed(record["edits"]):
        need(text.count(e["after"])==e["count"],"complete reverse edit count")
        text=text.replace(e["after"],e["before"])
    need(text.encode()==base,"entire original source reverse")
    for e in record["edits"]:
        need(text.count(e["before"])==e["count"],"complete forward edit count")
        text=text.replace(e["before"],e["after"])
    need(text.encode()==raw,"entire derived source forward")
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated actual source check")
    index_raw=(HERE/"source-index.json").read_bytes();index=json.loads(index_raw)["files"]
    paths=list(HERE.iterdir());need({p.name for p in paths}==set(index)|{"source-index.json"},"closed complete source package")
    before={};raws={}
    for name,wanted in index.items():
        p=HERE/name;s=p.lstat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,"ordinary0644 source")
        raw=p.read_bytes();need(pin(raw)==wanted,"whole frozen source");before[name]=(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_mode);raws[name]=raw
        if name.endswith(".py"):compile(raw,str(p),"exec")
    inverses=[]
    for stem in ("run","collect","check_source"):
        rec=json.loads(raws[stem+"-inverse.json"]);verify_inverse(raws[stem+".py"],raws["basis-"+stem+".py"],rec)
        inverses.append(dict(name=stem,whole_forward_and_reverse=True,edits=len(rec["edits"]),basis=rec["basis"],derived=rec["derived"]))
    need(pin(raws["observer.py"])=={"bytes":6809,"sha256":"c180410d44809098c83f6cc2aabe368675092b0d355839e644a4a54f65c1bbf7"},"whole original fourteen-field observer")
    need(pin(raws["environment-identity.json"])=={"bytes":1837,"sha256":"b239fe224759fa0ebd8c2974e856ef0810df6f146a3af00b0aaee3310265d241"},"whole actual fixed generation3 environment")
    binding=json.loads(raws["generation3-binding.json"]);env=json.loads(raws["environment-identity.json"])
    need(binding["environment"]==pin(raws["environment-identity.json"]) and binding["environment_path"]==env["root"]+"/environment.json" and binding["existing_lock"]==env["private_prefix"]+"/strict-oracle.lock","explicit unchanged generation3 identity and original lock")
    plan=json.loads(raws["cases.json"]);cs=plan["cases"]
    need(len(cs)==plan["expected_case_count"]==16 and sum(c["expected_snapshot_count"] for c in cs)==plan["expected_snapshot_count"]==56,"entire declared population")
    need({(c["dtype"],len(c["shape"]),c["requires_grad"]) for c in cs}=={(d,r,g) for d in (0,4) for r in (0,1,2,4) for g in (False,True)},"full independent leaf coverage")
    need(len(plan["original_tensor_fields"])==14,"original field census")
    for i,c in enumerate(cs):
        need(c["index"]==i and c["node_order"]==["input","clone1","clone2"]+([] if c["requires_grad"] else ["view"]) and c["expected_snapshot_count"]==len(c["node_order"]),"declared graph ordering")
    controls=[]
    for name,old,new in (("run","before=custody.verify","before=custody.SKIPPED"),("run","T.unchanged(inputs)","T.SKIPPED(inputs)"),("collect","AUDIT==O.AUDIT","AUDIT==SKIPPED"),("collect","torch.equal(before_rng","torch.SKIPPED(before_rng")):
        bad=raws[name+".py"].replace(old.encode(),new.encode(),1);need(bad!=raws[name+".py"],"negative mutation is real")
        try:verify_inverse(bad,raws["basis-"+name+".py"],json.loads(raws[name+"-inverse.json"]))
        except ValueError:controls.append(dict(target=name,mutation=old,rejected=True))
        else:raise ValueError("damaged original predicate accepted")
    helps=[]
    for name in ("run.py","collect.py"):
        argv=[sys.executable,"-I","-S","-B",str(HERE/name),"--help"];p=subprocess.run(argv,capture_output=True,timeout=30)
        need(p.returncode==0 and p.stderr==b"","complete actual source CLI")
        helps.append(dict(argv=argv,exit_code=p.returncode,stdout=pin(p.stdout),stderr=pin(p.stderr)))
    for name,identity in before.items():
        p=HERE/name;s=p.lstat();need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_mode)==identity and p.read_bytes()==raws[name],"full source unchanged")
    need("torch" not in sys.modules,"source-only no Torch")
    out=dict(schema="heptatorch.independent-torch-leaf16.source-check.v1",status="PASS_COMPLETE_LEAF16_SOURCE_ONLY",source_index=pin(index_raw),inputs=index,source_count=len(index)+1,inverses=inverses,negative_controls=controls,cli=helps,cases=16,snapshots=56,Torch_executed=False,native_executed=False,Owner_capture_executed=False)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open("x") as f:json.dump(out,f,sort_keys=True,indent=2);f.write("\n")
    print(json.dumps({k:out[k] for k in ("status","source_count","cases","snapshots")}),flush=True)
if __name__=="__main__":main()
