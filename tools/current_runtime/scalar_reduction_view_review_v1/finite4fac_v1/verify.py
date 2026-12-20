"""Recover all three finite-run records and replay their unchanged assertions."""
import argparse,base64,gzip,hashlib,json,stat,struct,subprocess,sys,tarfile
from pathlib import Path,PurePosixPath
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def safe(x):
 p=PurePosixPath(x);assert not p.is_absolute() and p.parts and all(x not in ("",".","..") for x in p.parts) and p.as_posix()==x
 return p
def physical(row):
 v=row["physical"]
 if isinstance(v,dict):return v
 return dict(device=v[0],inode=v[1],mode=v[2],links=v[3],bytes=v[4],mtime_ns=v[5],ctime_ns=v[6])
def normal(x):
 if x.get("structuredContent") is not None:return x["structuredContent"]
 return json.loads(next(v["text"] for v in x["content"] if v["type"]=="text"))
def recover(root,output,item):
 output.mkdir(parents=True,exist_ok=False);archive=output/"originals.tar.gz"
 with archive.open("xb") as stream:
  for r in item["parts"]:
   b=(root/safe(r["path"])).read_bytes();assert pin(b)=={k:r[k] for k in ("bytes","sha256")}
   raw=base64.b64decode(b,validate=False);assert base64.b64encode(raw)+b"\n"==b and pin(raw)==r["decoded"];stream.write(raw)
 assert pin(archive.read_bytes())==item["archive"]
 h=hashlib.sha256();n=0
 with gzip.open(archive,"rb") as stream:
  for b in iter(lambda:stream.read(65536),b""):h.update(b);n+=len(b)
 assert dict(bytes=n,sha256=h.hexdigest())==item["tar"]
 restored=output/"originals";restored.mkdir();rows={};seen=set()
 with tarfile.open(archive,"r|gz") as tf:
  it=iter(tf);first=next(it);assert first.isreg() and first.name=="manifest.json";mr=tf.extractfile(first).read();assert pin(mr)==item["manifest"];m=json.loads(mr)
  for r in m["files"]:
   name=safe(r["path"]).as_posix();assert name not in rows;rows[name]=r
  for t in it:
   assert t.isreg() and t.name.startswith("originals/");name=safe(t.name[10:]).as_posix();assert name in rows and name not in seen
   r=rows[name];assert t.size==r["bytes"] and t.mode==r["mode"];b=tf.extractfile(t).read();assert pin(b)=={k:r[k] for k in ("bytes","sha256")}
   p=restored/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);p.chmod(r["mode"])
   assert p.read_bytes()==b and stat.S_IMODE(p.stat().st_mode)==r["mode"];seen.add(name)
 assert seen==set(rows) and len(rows)==item["logical_files"] and sum(x["bytes"] for x in rows.values())==item["logical_bytes"]
 report_bytes=(restored/item["actual"]/"report.json").read_bytes();assert pin(report_bytes)==item["report"];report=json.loads(report_bytes)
 assert report["inputs_before"]==report["inputs_after"] and report["status"]==item["expected_status"] and report["passed"]==item["passed"] and report["total"]==8
 for old,info in report["inputs_before"].items():
  try:name=Path(old).relative_to(item["original_root"]).as_posix()
  except ValueError:assert {k:info[k] for k in ("bytes","sha256")}==item["native"];continue
  assert name in rows and pin((restored/name).read_bytes())=={k:info[k] for k in ("bytes","sha256")} and info["physical"]==physical(rows[name])
 for case in report["cases"]:
  for name,info in case["transport"]["originals"].items():
   row=rows[item["actual"]+"/"+case["name"]+"/"+name];assert info["physical"]==physical(row)
 terminal=json.loads((restored/item["control"]/"terminal.json").read_bytes())
 assert terminal["exit_code"]==(0 if item["expected_status"]=="PASS" else 1) and terminal["stdout_eof"] and terminal["stderr_eof"] and not terminal["timed_out"] and terminal["stderr"]["bytes"]==0
 for name in ("stdout","stderr"):assert pin((restored/item["control"]/(name+".bin")).read_bytes())==terminal[name]
 argv=[sys.executable,"-I","-S","-B",str(root/"replay_recorded.py"),"--record-root",str(restored),"--actual-name",item["actual"],"--expected-status",item["expected_status"],"--native-sha256",item["native"]["sha256"],"--output",str(output/"replay.json")]
 replay=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
 (output/"replay-stdout.bin").write_bytes(replay.stdout);(output/"replay-stderr.bin").write_bytes(replay.stderr)
 assert replay.returncode==0 and replay.stderr==b""
 result=json.loads((output/"replay.json").read_bytes())
 assert result["recorded_passed"]==item["passed"] and result["frames"]==item["frames"] and result["checks"]==item["checks"]
 return restored,result
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 root=Path(__file__).resolve().parent;idx=json.loads((root/"archive-index.json").read_bytes());assert idx["schema"]=="heptatorch.scalar-view.finite-three-executions.v1"
 a.output.mkdir(parents=True,exist_ok=False);results=[];same_sources=None
 for item in idx["archives"]:
  restored,result=recover(root,a.output/item["name"],item);result["name"]=item["name"];results.append(result)
  sources={p.relative_to(restored).as_posix():pin(p.read_bytes()) for p in (restored/"bindings/heptatorch").glob("*.py")}
  for name in ("run.py","record_tools.py","freeze_matrix.py","matrix.json","execute.py"):sources[name]=pin((restored/name).read_bytes())
  if same_sources is None:same_sources=sources
  else:assert same_sources==sources
 assert len(same_sources)==11
 for name,source,native in [("H-candidate-d200-v1","0633a9635e15ec838e57c3255b323923f20af49467e028a69d3b54c6597407ff","d20031012872148aa35fe3a9f21ba43ead4a3c310fe9ef3b0d381f5ebe818a56"),("H-candidate-4fac-v1","fe23dd90085c92bdc170290c978b6c5b6a85de5eef4e3719843a3668d0507141","4facb8fadd6a3c128172c1a3f298461c08b142d16937af183e5a18b75016a6ef")]:
  b=json.loads((root/"evidence"/name/"build.json").read_bytes());assert b["status"]=="PASS_NATIVE_BUILD_ONLY" and b["source_sha256"]==source and b["native_sha256"]==native and b["all_inputs_unchanged"] and not b["objects_reused"]
  assert len(b["units"])==31 and len(b["processes"])==32
  processes={x["name"]:x for x in b["processes"]}
  for proc in processes.values():assert proc["started"] and proc["exit_code"]==0 and proc["stdout_EOF"] and proc["stderr_EOF"] and proc["stderr_bytes"]==0
  for unit in b["units"]:
   proc=processes[unit["name"]];assert unit["source_sha256"]==proc["input_sha256"] and unit["object_sha256"]==proc["stdout_sha256"] and unit["object_bytes"]==proc["stdout_bytes"] and unit["compiler_exit"]==0
 status=normal(json.loads((root/"evidence/successor-status.json").read_bytes()));streams=normal(json.loads((root/"evidence/successor-streams.json").read_bytes()))
 assert status["state"]=="succeeded" and status["exit_code"]==0 and status["output_complete"] and status["output_durable"] and status["terminal_publication_confirmed"]
 for name in ("stdout","stderr"):
  row=streams[name];data=bytes.fromhex(row["bytes_hex"]);assert data.decode()==row["text"] and row["eof"] and len(data)==row["size"]==row["next_offset"]
 assert streams["stderr"]["size"]==0
 hsummary=json.loads(streams["stdout"]["text"]);assert hsummary["summary"]==dict(status="PASS",passed=8,total=8,total_checks=326,total_frames=410)
 assert hsummary["report"]==idx["archives"][2]["report"]
 result=dict(status="COMPLETE_THREE_RUN_HISTORY_AND_FROZEN_WIRE_REPLAY_VERIFIED",original_files=sum(x["logical_files"] for x in idx["archives"]),logical_bytes=sum(x["logical_bytes"] for x in idx["archives"]),recorded_cases=24,recorded_prior_failures=16,qualified_current_cases=8,total_recorded_checks=sum(x["checks"] for x in results),total_recorded_frames=sum(x["frames"] for x in results),executions=results,all11_frozen_source_files_identical=True,native_executed=False,torch_executed=False,native_images_embedded=False,independent_object_bytes_downloaded=False,source33_qualified=False,default_qualified=False,global_ownership_qualified=False)
 (a.output/"report.json").write_bytes(enc(result));print(json.dumps({k:v for k,v in result.items() if k!="executions"},sort_keys=True))
if __name__=="__main__":main()
