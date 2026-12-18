"""Run all 203 frozen cases and 12 complete rollback cases on one fully admitted image."""
import argparse,gzip,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"complete ordinary physical input")
    b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable full input");return b
def save(p,v):
    raw=(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with Path(p).open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
    need(read(p)==raw,"complete create-only report")
def module(name):
    s=importlib.util.spec_from_file_location("class_index_native_"+name,HERE/(name+".py"))
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"complete isolated actual native observer")
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    preflight=module("source_check").verify(HERE)
    save(out/"source-preflight.json",preflight)
    before={str(x):pin(read(x)) for x in sorted(HERE.iterdir())}
    config=json.loads(read(HERE/"config.json"));plan=json.loads(read(HERE/"cases.json"))
    paired=module("paired_admission")
    prior=paired.admit(Path(config["paired"]),config["native"],read,pin,need,expected_pair=config["pair"])
    need(prior["source"]==config["source"] and prior["native"]==config["native"] and prior["functions"]==3432,
         "complete actual class-index source and new paired identity")
    save(out/"paired-before.json",prior)
    ownership=module("ownership_source").verify(read(Path(config["paired"])/"build/composed/aggregate.hepta"))
    save(out/"original-public-ownership-source.json",ownership)
    protocol_contract=module("protocol_contract").verify(read(Path(config["paired"])/"build/composed/aggregate.hepta"))
    save(out/"complete-source-protocol-contract.json",protocol_contract)
    binary=Path(config["binary"]);need(pin(read(binary))==config["native"],"whole admitted native ELF")
    driver=module("driver");rows=[];rejections=[]
    for i,spec in enumerate(plan["cases"]):
        row=driver.observe(binary,out/("case-%03d"%i),spec,plan["fixtures"][spec["fixture"]]);rows.append(row)
        print(json.dumps(dict(index=i,name=row["name"],status=row["status"],frames=row["frames"],snapshot_count=row["snapshot_count"],
            error=row.get("error"),contract_failures=row.get("contract_failures")),sort_keys=True),flush=True)
    for i,spec in enumerate(plan["native_rejections"]):
        row=driver.rejection(binary,out/("rejection-%02d"%i),spec,plan["fixtures"][spec["fixture"]]);rejections.append(row)
        print(json.dumps(dict(rejection=i,name=row["name"],status=row["status"],frames=row["frames"],error=row.get("error")),sort_keys=True),flush=True)
    post=paired.admit(Path(config["paired"]),config["native"],read,pin,need,expected_pair=config["pair"])
    save(out/"paired-after.json",post);need(prior==post,"complete actual paired source, inputs, processes and two-product inventory unchanged")
    for path,wanted in before.items():need(pin(read(path))==wanted,"all exact observation and source-check inputs unchanged")
    need(pin(read(binary))==config["native"],"whole actual native unchanged after every case")
    failures=[r["name"] for r in rows if r["status"]!="PASS_COMPLETE_OBSERVATION_ONLY"]
    rejects=[r["name"] for r in rejections if r["status"]!="PASS_COMPLETE_REJECTION_AND_OWNER_ROLLBACK"]
    need(len(rows)==203 and len(rejections)==12,"full frozen case and rollback population")
    report=dict(schema="heptatorch.class-index-ce.complete-native-observation.v1",
        status="PASS_COMPLETE_NATIVE_OBSERVATION_ONLY" if not failures+rejects else "FAIL_COMPLETE_NATIVE_OBSERVATION",
        cases=203,rejection_cases=12,rows=rows,rejections=rejections,failed_cases=failures,failed_rejections=rejects,
        snapshots=sum(r["snapshot_count"] for r in rows),backward_cycles=sum(len(r["cycles"]) for r in rows),
        frames=sum(r["frames"] for r in rows+rejections),complete_Owner_endpoints=sum(r["complete_Owner_endpoints"] for r in rows+rejections),
        source=config["source"],native=config["native"],pair=config["pair"],complete_paired_before=pin(read(out/"paired-before.json")),
        complete_paired_after=pin(read(out/"paired-after.json")),complete_source_inputs=before,native_executed=True,Torch_executed=False,
        whole_original_physical_Owner_frame_and_lifetime_checks=True,independent_pure_replay_completed=False,
        independent_fixed_Torch_fourteen_field_join=False,host_expected_numeric_values_computed=False,
        parent_numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    save(out/"report.json",report)
    raw=read(out/"report.json");packed=gzip.compress(raw,compresslevel=9,mtime=0)
    need(gzip.decompress(packed)==raw,"complete deterministic observation transport")
    with (out/"report.json.gz").open("xb") as f:f.write(packed)
    summary={k:report[k] for k in ("schema","status","cases","rejection_cases","failed_cases","failed_rejections","snapshots","backward_cycles","frames","complete_Owner_endpoints","source","native","pair")}
    summary.update(report=pin(raw),gzip=pin(packed),independent_fixed_Torch_fourteen_field_join=False)
    save(out/"summary.json",summary);print(json.dumps(summary,sort_keys=True),flush=True)
    return int(bool(failures+rejects))
if __name__=="__main__":raise SystemExit(main())
