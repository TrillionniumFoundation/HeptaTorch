#!/usr/bin/env python3
"""Run the frozen end-to-end native matrix on one explicitly pinned paired image."""
import argparse,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete input")
    b=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
    return b
def save(p,j):p.write_text(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+"\n")
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--binding",type=Path,required=True);ap.add_argument("--binding-sha256",required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and "torch" not in sys.modules,"original isolated native-only controller")
    bound={}
    def get(p):
        p=Path(p).resolve(strict=True);d=read(p);v=pin(d);need(str(p) not in bound or bound[str(p)]==v,"one stable input identity");bound[str(p)]=v;return d
    raw=get(a.binding);need(pin(raw)["sha256"]==a.binding_sha256,"external exact image binding");binding=json.loads(raw)
    need(binding["schema"]=="heptatorch.ce-optimizer-e2e.image-binding.v1","explicit image binding schema")
    values={}
    for name in ("source","native","paired","ce_acceptance"):
        row=binding[name];d=get(row["path"]);need(pin(d)==row["pin"],"complete bound "+name);values[name]=d
    paired=json.loads(values["paired"]);ce=json.loads(values["ce_acceptance"])
    need(paired["status"]==binding["paired_status"] and paired["status"].startswith("PASS") and paired["source"]==binding["source"]["pin"] and paired["native"]==binding["native"]["pin"] and paired["complete_products_identical"] and paired["inputs_unchanged"],"actual exact paired candidate image")
    need(ce["status"]==binding["ce_acceptance_status"] and ce["status"].startswith("PASS"),"actual externally pinned prior CE-domain acceptance, not a source-only record")
    need(binding["ce_acceptance_numerical"] is True,"operator declares this exact prior CE report as numerical acceptance")
    index_raw=get(HERE/"source-index.json");index=json.loads(index_raw)
    need({p.name for p in HERE.iterdir()}==set(index["files"])|{"source-index.json"},"whole frozen native source population")
    for name,want in index["files"].items():need(pin(get(HERE/name))==want,"complete native source "+name)
    case_raw=get(HERE/"cases.json");plan=json.loads(case_raw);need(plan["expected_case_count"]==len(plan["cases"])==12,"all twelve literal cases")
    prerequisite_spec=importlib.util.spec_from_file_location("exact_image_CE_prerequisite",HERE/"ce_prerequisite.py")
    prerequisite_module=importlib.util.module_from_spec(prerequisite_spec);prerequisite_spec.loader.exec_module(prerequisite_module)
    ce_prerequisite=prerequisite_module.admit(ce,binding["source"]["pin"],binding["native"]["pin"],binding["paired"]["pin"],Path(binding["ce_acceptance"]["path"]).parent,get,pin)
    spec=importlib.util.spec_from_file_location("frozen_ce_owned_optimizer_driver",HERE/"driver.py");D=importlib.util.module_from_spec(spec);spec.loader.exec_module(D)
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);rows=[]
    report=dict(schema="heptatorch.ce-optimizer-e2e.actual-native.v1",status="RUNNING",source=binding["source"]["pin"],native=binding["native"]["pin"],paired=binding["paired"]["pin"],binding=pin(raw),case_source=pin(case_raw),source_manifest=pin(index_raw),ce_numerical_prerequisite=ce_prerequisite,Torch_executed=False,native_executed=False,numerically_qualified=False,full_pytorch_rewrite_complete=False,rows=rows)
    save(out/"report.json",report)
    for i,case in enumerate(plan["cases"]):
        row=D.observe(Path(binding["native"]["path"]),out/("%02d"%i),case);rows.append(row);report["native_executed"]=True
        save(out/"report.json",report);print(json.dumps(dict(index=i,name=case["name"],status=row["status"],frames=row["frames"])),flush=True)
    failed=[r["name"] for r in rows if r["status"]!="PASS_COMPLETE_OBSERVATION_ONLY" or r["native_exit_code"]!=0]
    for p,want in bound.items():need(pin(read(Path(p)))==want,"all complete inputs reread unchanged")
    report.update(status="FAIL_NATIVE_E2E_OBSERVATION" if failed else "PASS_NATIVE_E2E_OBSERVATION_ONLY",cases=len(rows),cycles=sum(len(r["cycles"]) for r in rows),snapshots=sum(r["snapshot_count"] for r in rows),frames=sum(r["frames"] for r in rows),complete_Owner_endpoints=sum(r["complete_Owner_endpoints"] for r in rows),failed=failed,inputs=bound,all_inputs_unchanged=True)
    if not failed:need(report["cycles"]==plan["expected_cycle_count"]==96 and report["snapshots"]==plan["expected_snapshot_count"]==1044,"all exact frozen cycles and snapshots")
    report["artifact_manifest"]={str(p.relative_to(out)):pin(read(p)) for p in sorted(out.rglob("*")) if p.is_file() and p!=out/"report.json"}
    save(out/"report.json",report);print(json.dumps({k:report[k] for k in ("status","cases","cycles","snapshots","frames","failed")}),flush=True)
    return int(bool(failed))
if __name__=="__main__":raise SystemExit(main())
