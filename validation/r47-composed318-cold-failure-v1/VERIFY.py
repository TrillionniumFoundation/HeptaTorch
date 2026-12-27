"""Verify the preserved failed cold records. This program never runs a compiler or native image."""
import argparse,base64,hashlib,json,os,stat,struct,sys,zlib
from pathlib import Path
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def read(p,e=None):
 need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute ordinary file")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single-link file");b=f.read();z=os.fstat(f.fileno())
 need(all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable file")
 if e is not None:need(pin(b)==ident(e),"complete file identity: "+str(p))
 return b
def parse(b):
 def unique(rows):
  d={}
  for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
  return d
 return json.loads(b,object_pairs_hook=unique)
def encoding(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def rel(s):
 p=Path(s);need(not p.is_absolute()and ".."not in p.parts and p.as_posix()==s and s,"relative member");return p
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--verify-host",action="store_true",help="Additionally read all unchanged original host files and watched inputs");ap.add_argument("--output",type=Path);a=ap.parse_args()
 root=Path(__file__).absolute().parent;lock=parse(read(root/"LOCK.json"));mr=read(root/"MANIFEST.json",lock["manifest"]);m=parse(mr)
 read(Path(__file__).absolute(),lock["verifier"])
 expected=set(m["files"])|{"MANIFEST.json","LOCK.json","VERIFY.py"};actual=set()
 for p in root.rglob("*"):
  need(not p.is_symlink(),"no symlink");mode=p.lstat().st_mode;need(stat.S_ISDIR(mode)or stat.S_ISREG(mode),"ordinary member")
  if p.is_file():actual.add(p.relative_to(root).as_posix())
 need(actual==expected,"no missing or additional package files")
 for n,e in m["files"].items():read(root/rel(n),e)
 index=parse(read(root/"ARCHIVE_INDEX.json"));physical=parse(read(root/"PHYSICAL_FILES.json"));handoff=parse(read(root/"HANDOFF.json"));collection=parse(read(root/"REPORT.json"))
 need(physical["original_file_count"]==174 and len(physical["files"])==174,"all original files")
 transport=b""
 for i,e in enumerate(index["parts"]):
  need(Path(e["path"]).name=="%03d.zlib.b64"%i,"fixed ordered transport")
  transport+=read(root/"records/data"/Path(e["path"]).name,e)
 need(pin(transport)==index["transport"]and transport.endswith(b"\n")and b"\n"not in transport[:-1],"complete base64 transport")
 packed=base64.b64decode(transport[:-1],validate=True);need(pin(packed)==index["compressed"],"complete compressed identity")
 dec=zlib.decompressobj();raw=dec.decompress(packed)+dec.flush()
 need(dec.eof and not dec.unused_data and not dec.unconsumed_tail and pin(raw)==index["decoded"],"one complete lossless zlib stream")
 bundle=parse(raw);records=bundle["records"];excluded=bundle["excluded_raw_members"];files=physical["files"]
 need(set(records).isdisjoint(excluded)and set(records)|set(excluded)==set(files),"no omitted physical member")
 need(len(records)==index["record_count"]==78 and len(excluded)==index["excluded_raw_count"]==96,"coverage counts")
 for n,e in records.items():
  need(e["identity"]==files[n]and pin(e["whole_utf8"].encode())==ident(files[n]),"whole original text: "+n)
 for n,e in excluded.items():need(e["identity"]==files[n]and type(e["reason"])is str and e["reason"],"explicit host-retained raw member")
 need(sum(e["bytes"]for e in files.values())==physical["original_bytes"]==index["all_original_bytes"],"all original bytes")
 need(sum(e["identity"]["bytes"]for e in excluded.values())==index["excluded_raw_bytes"],"host-retained raw byte count")
 def rb(n):return records[n]["whole_utf8"].encode()
 def rj(n):return parse(rb(n))
 R=rj("original-cold-v1/REPORT.json");J=rj("original-cold-v1/cold/build.json");Q=rj("controls-v1/REQUEST.json")
 receipt=rj("operator-cold-v1/RECEIPT.json");request=rj("operator-cold-v1/REQUEST.json");launch=rj("operator-cold-v1/LAUNCH.json");obs=rj("operator-cold-v1/OBSERVED_CGROUP.json")
 need(pin(rb("original-cold-v1/REPORT.json"))==ident(handoff["original_report"]),"full original report")
 need(pin(rb("original-cold-v1/cold/build.json"))==ident(handoff["original_build"]),"full original build")
 need(R["status"]=="FAIL_CUMULATIVE_SOURCE_ORIGINAL64_COLD"and J["status"]=="FAIL"and J["error"]=="native tool refused: scan3920v1_28","actual original cold failure")
 need(receipt["exit_code"]==1 and receipt["timeout_seconds"]==600 and receipt["memory_max_bytes"]==4294967296,"original result and limits")
 need(receipt["output_complete"]and not receipt["supervisor_timeout"]and receipt["error"]is None and receipt["observation_check"]is True,"complete terminal disposition")
 for k in("request","launch","unit_before","unit_after","observed_cgroup","stdout","stderr","stdin"):
  e=receipt[k];n=Path(e["path"]).relative_to(Path(physical["root"])).as_posix();need(pin(rb(n))==ident(e),"complete original operator "+k)
 need(obs["actual_command"]==receipt["command"]==request["command"]and obs["unit"]==receipt["unit"]==request["unit"],"actual command and unit")
 need(obs["memory_max"]=="4294967296"and obs["runtime_max_seconds"]==600 and request["env"]=={},"unchanged actual cold limits/env")
 need(receipt["command"][1:5]==["-I","-S","-B","-c"]and receipt["command"][5].encode()==rb("controls-v1/COLD.py"),"complete original cold code")
 need(rb("operator-cold-v1/stdin.bin")==rb("controls-v1/REQUEST.json")==rb("original-cold-v1/REQUEST.raw.json"),"complete original stdin")
 procs=J["processes"];need(len(procs)==len(R["children"])==30 and len(J["units"])==29 and J["units_planned"]==64,"29 successful plus one refused")
 need([p["name"]for p in procs]==["rng03"]+["scan3920v1_%02d"%i for i in range(29)],"original compilation order")
 for i,p in enumerate(procs):
  need(p["started"]and p["stdout_EOF"]and p["stderr_EOF"]and p["exit_code"]==(0 if i<29 else 2),"original child result")
  n="original-cold-v1/cold/"+p["name"]
  need(ident(files[n+".hepta"])=={"bytes":p["input_bytes"],"sha256":p["input_sha256"]},"complete original child source")
  need(ident(files[n+".o"])=={"bytes":p["stdout_bytes"],"sha256":p["stdout_sha256"]},"complete original child output identity")
  need(rb(n+".stderr")==b""and p["stderr_bytes"]==0,"complete original empty child stderr")
  need(R["children"][i]["env"]=={"PATH":""}and R["children"][i]["argv"]==[R["children"][i]["executable"]],"original child ABI")
 need(procs[-1]["stdout_bytes"]==0 and pin(rb("original-cold-v1/cold/scan3920v1_28.hepta"))==handoff["failed_unit"]["source"],"full failed unit input")
 need("original-cold-v1/cold/heptatorch"not in files and "original-cold-v1/cold/link.request.bin"not in files,"no link or native")
 inv=parse(read(root/"COLLECTOR_REVISION.json"));a0=inv["whole_before_utf8"];a1=a0
 need(pin(a0.encode())==ident(inv["before"]),"collector before")
 for e in inv["edits"]:need(a1.count(e["before"])==1,"unique collector edit");a1=a1.replace(e["before"],e["after"],1)
 need(a1==inv["whole_after_utf8"]and pin(a1.encode())==ident(inv["after"])and a1.encode()==read(root/"COLLECT_FAILED_ORIGINAL64.py"),"collector whole forward")
 for e in reversed(inv["edits"]):need(a1.count(e["after"])==1,"unique collector inverse");a1=a1.replace(e["after"],e["before"],1)
 need(a1==a0,"collector whole reverse")
 prior=rj("failure-collection-actual-v1/ACTUAL.json");need(prior["exit_code"]==1 and rb("failure-collection-actual-v1/stderr.log"),"preserved original collector source-map failure")
 act=parse(read(root/"actual-collection/ACTUAL.json"));need(act["exit_code"]==0,"actual complete collection")
 for k in("request","stdout","stderr"):read(root/"actual-collection"/Path(act[k]["path"]).name,act[k])
 need(read(root/"actual-collection/stderr.log")==b"","successful collector complete stderr")
 host_files=0;host_watched=0
 if a.verify_host:
  for n,e in files.items():read(Path(e["path"]),e);host_files+=1
  for path,e in R["watched_inputs"].items():read(Path(path),e);host_watched+=1
 result={"schema":"r47.failed-cold.records-only-verification.v1","status":"PASS_ORIGINAL_FAILURE_RECORDS_ONLY","product_status":R["status"],
  "all_original_files":len(files),"complete_archived_text_records":len(records),"explicit_host_raw_members":len(excluded),
  "successful_compiles":29,"refused_compile":"scan3920v1_28","refused_exit_code":2,"unstarted_compiles":34,"link_started":False,
  "host_files_verified":host_files,"host_watched_inputs_verified":host_watched,"compiler_executed":False,"native_executed":False,"new318_qualification":None}
 out=encoding(result)
 if a.output:
  p=a.output.absolute();need(not p.exists()and not any(x.is_symlink()for x in(p,*p.parents)),"fresh output");p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:f.write(out)
 sys.stdout.buffer.write(out);return 0
if __name__=="__main__":raise SystemExit(main())
