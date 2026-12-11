#!/usr/bin/env python3
import collections,hashlib,json,stat,sys
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");T=B/"HeptaTorch/tools/current_runtime";O=B/"exact1247-rrelu-rsqrt-completion-publication-inputs-v1"
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,pin=None):
 a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1
 r=p.read_bytes();b=p.lstat();assert (a.st_dev,a.st_ino,a.st_mode,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_mode,b.st_size,b.st_mtime_ns,b.st_ctime_ns)
 assert len(r)==a.st_size and (pin is None or sha(r)==pin);return r
def census(p):
 out=[]
 for f in sorted(p.rglob("*")):
  s=f.lstat();assert not stat.S_ISLNK(s.st_mode)
  if stat.S_ISDIR(s.st_mode):continue
  assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
  out.append({"name":f.relative_to(p).as_posix(),"bytes":s.st_size,"mode":stat.S_IMODE(s.st_mode)})
 return out
def decode(r):
 assert r.get("isError",False) is False and len(r["content"])==1 and r["content"][0]["type"]=="text"
 return json.loads(r["content"][0]["text"])
def dump(p,x):
 with p.open("xb") as f:f.write((json.dumps(x,sort_keys=True,indent=2)+"\n").encode())
cases=[
("rrelu",B/"exact1247-rrelu-original-source-binding-recovery-v2","7ebf1d324e0d8770f91d3a0fd068400ef44751412dd93dc1eda73394821fa23d","7edc7f7ac5454ddcc54a2c40fd3e71b022a6947c450c664f56cac0cb56e86b6d","1a265c70643-10ced-99d9"),
("rsqrt",B/"exact1247-rsqrt-original-gates-recovery-v2","8535826de75460fe8c5f3f6fd9398abf7c44ad412e517800dedc1c4848909699","08a9fd1f99aa9e5c2acbc66d893df25882e70dd7e9badaaf5da7047571f94d08","1a265c70c75-10ced-99da")]
dirs=[("rrelu",T/"rrelu_f32_qualification_exact1247_recovery_v2","47b60ed6401da03ce31c197a3a8586bd91846ebd75eff28f109fc76d606ca742"),
("rsqrt-main",T/"softmax_exact1247_rsqrt_qualification_recovery_v2","0165be19c22bd94022e94709f8b56b09f937e989a70fe81d108e251f88312771"),
("rsqrt-resources",T/"softmax_exact1247_rsqrt_resources_recovery_v2","0493dcbc234db1f0d3c8c482c40ed4090d5843cccf808fc465d106f95a8af604")]
O.mkdir(mode=0o700,exist_ok=False);data={"source_outputs":{},"production":{},"native_executed":False,"source_rerun":False}
for role,root,rpin,apin,job in cases:
 rr=read(root/"report.json",rpin);report=json.loads(rr);ar=read(root/"root-actual-terminal-and-output-v1.json",apin);authority=json.loads(ar)
 assert authority["job_id"]==job and authority["source_only"] is True and authority["native_numerical_or_resource_acceptance"] is False
 assert authority["complete_report"]["text"].encode()==rr
 term=decode(authority["status_result"]);out=decode(authority["output_result"])
 assert term["state"]=="succeeded" and term["exit_code"]==0 and term["job_id"]==out["job_id"]==job
 assert all(term[k] is True for k in ("output_complete","output_durable","terminal_publication_confirmed")) and all(term[k] is False for k in ("timed_out","cancelled"))
 for channel in ("stdout","stderr"):
  row=out[channel];raw=bytes.fromhex(row["bytes_hex"])
  assert raw==row["text"].encode() and row["offset"]==0 and row["eof"] is True and row["next_offset"]==row["size"]==len(raw)
  assert term["log_bytes"][channel]=={"seen":len(raw),"stored":len(raw)}
 assert out["stderr"]["size"]==0
 rows=census(root);groups=collections.Counter();totals=collections.Counter()
 for row in rows:
  prefix=row["name"].split("/",1)[0];groups[prefix]+=1;totals[prefix]+=row["bytes"]
 data["source_outputs"][role]={"directory":str(root),"report_sha256":rpin,"authority_sha256":apin,"job_id":job,"files":rows,"prefix_counts":dict(groups),"prefix_bytes":dict(totals)}
for role,root,pin in dirs:
 cr=read(root/"source-contract.json",pin);c=json.loads(cr);names=set(c["local_inputs"])|{"source-contract.json"};rows=census(root)
 assert {r["name"] for r in rows}==names,(role,"complete source census")
 for row in rows:
  raw=read(root/row["name"]);row["sha256"]=sha(raw)
  if row["name"]!="source-contract.json":assert c["local_inputs"][row["name"]]==sha(raw),(role,row["name"])
 data["production"][role]={"directory":str(root),"contract_sha256":pin,"files":rows}
dump(O/"inventory.json",data)
summary={"status":"VERIFIED_BOTH_ACTUAL_SOURCE_COMPLETIONS_AND_COMPLETE_PRODUCTION_CENSUS_ONLY","production_files":sum(len(x["files"]) for x in data["production"].values()),"directories":{k:len(v["files"]) for k,v in data["production"].items()},"source_outputs":{k:{z:v[z] for z in ("prefix_counts","prefix_bytes")} for k,v in data["source_outputs"].items()},"inventory_sha256":sha(read(O/"inventory.json")),"native_executed":False,"source_rerun":False}
dump(O/"report.json",summary);print(json.dumps(summary,sort_keys=True),flush=True)
