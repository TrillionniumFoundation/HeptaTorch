"""Restore finite Torch/native observations and independently recompute their comparison."""
import argparse,base64,gzip,hashlib,json,os,stat,subprocess,sys,tarfile
from pathlib import Path,PurePosixPath
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def safe(x):
 p=PurePosixPath(x);assert not p.is_absolute() and p.parts and all(x not in ("",".","..") for x in p.parts) and p.as_posix()==x
 return p
def normal(x):
 if x.get("structuredContent") is not None:return x["structuredContent"]
 return json.loads(next(v["text"] for v in x["content"] if v["type"]=="text"))
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args();root=Path(__file__).resolve().parent
 idx=json.loads((root/"archive-index.json").read_bytes());assert idx["schema"]=="heptatorch.functional-nine.torch215.archive-index.v1"
 a.output.mkdir(parents=True,exist_ok=False);archive=a.output/"originals.tar.gz"
 with archive.open("xb") as out:
  for part in idx["parts"]:
   b=(root/safe(part["path"])).read_bytes();assert pin(b)=={k:part[k] for k in ("bytes","sha256")}
   raw=base64.b64decode(b,validate=False);assert base64.b64encode(raw)+b"\n"==b and pin(raw)==part["decoded"];out.write(raw)
 assert pin(archive.read_bytes())==idx["archive"] and pin(gzip.decompress(archive.read_bytes()))==idx["tar"]
 restored=a.output/"originals";restored.mkdir();rows={};seen=set()
 with tarfile.open(archive,"r|gz") as tf:
  it=iter(tf);t=next(it);assert t.isreg() and t.name=="manifest.json";mr=tf.extractfile(t).read();assert pin(mr)==idx["manifest"];manifest=json.loads(mr)
  for row in manifest["files"]:
   name=safe(row["path"]).as_posix();assert name not in rows;rows[name]=row
  for t in it:
   assert t.isreg() and t.name.startswith("originals/");name=safe(t.name[10:]).as_posix();assert name in rows and name not in seen
   r=rows[name];b=tf.extractfile(t).read();assert t.size==r["bytes"] and t.mode==r["mode"] and pin(b)=={k:r[k] for k in ("bytes","sha256")}
   q=restored/name;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b);q.chmod(r["mode"])
   assert q.read_bytes()==b and stat.S_IMODE(q.stat().st_mode)==r["mode"];seen.add(name)
 assert seen==set(rows) and len(rows)==idx["logical_files"]==56 and sum(r["bytes"] for r in rows.values())==idx["logical_bytes"]==416034
 for version,count,exit_code in [("v1",4,1),("v2",12,0)]:
  base=restored/("torch215-"+version);remote=base/"H-originals";sidecars=sorted(remote.rglob("*.remote.json"));assert len(sidecars)==count
  for p in sidecars:
   meta=json.loads(p.read_bytes());b=p.with_name(p.name[:-len(".remote.json")]).read_bytes()
   assert meta["eof"] and pin(b)==dict(bytes=meta["size"],sha256=meta["sha256"])
  launch=json.loads((base/"launch-request.json").read_bytes());payload=json.loads(launch["stdin"])
  for name,text in payload["files"].items():assert (remote/name).read_bytes()==text.encode()
  assert launch["args"][-1]==(remote/"bootstrap.py").read_text()
  status=normal(json.loads((base/"status.json").read_bytes()));streams=normal(json.loads((base/"streams.json").read_bytes()))
  assert status["state"]==("succeeded" if exit_code==0 else "failed") and status["exit_code"]==exit_code and status["output_complete"] and status["output_durable"] and status["terminal_publication_confirmed"] and not status["timed_out"]
  for name in ("stdout","stderr"):
   r=streams[name];b=bytes.fromhex(r["bytes_hex"]);assert r["eof"] and len(b)==r["size"]==r["next_offset"] and b.decode()==r["text"]
  if version=="v1":
   assert streams["stdout"]["size"]==0 and streams["stderr"]["size"]==90 and 'line 19' in streams["stderr"]["text"]
   assert not (remote/"actual").exists()
  else:
   assert streams["stderr"]["size"]==0
   terminal=json.loads((remote/"terminal.json").read_bytes());assert terminal["exit_code"]==0 and terminal["stdout_eof"] and terminal["stderr_eof"] and not terminal["timed_out"]
   for name in ("stdout","stderr"):
    b=(remote/(name+".bin")).read_bytes();assert pin(b)=={k:terminal[name][k] for k in ("bytes","sha256")}
   summary=json.loads(streams["stdout"]["text"]);assert summary["summary"]["passed"]==summary["summary"]["total"]==11
 v2=restored/"torch215-v2/H-originals";traw=(v2/"actual/report.json").read_bytes();assert pin(traw)==idx["torch_report"];t=json.loads(traw)
 assert t["status"]=="PASS" and t["passed"]==t["total"]==11 and t["total_checks"]==412 and t["inputs_before"]==t["inputs_after"]
 assert t["torch_version"]=="2.15.0+cpu" and t["torch_git_version"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e" and t["complete_installed_distribution_qualification"] is False
 assert json.loads((v2/"actual/inputs-before.json").read_bytes())==t["inputs_before"]
 assert [json.loads(x) for x in (v2/"actual/cases.jsonl").read_text().splitlines()]==t["cases"]
 assert (v2/"oracle.py").read_bytes()==(root/"oracle.py").read_bytes()
 assert pin((v2/"matrix.json").read_bytes())==idx["matrix"] and (v2/"matrix.json").read_bytes()==(root/"matrix.json").read_bytes()
 for name in ("oracle.py","matrix.json"):
  origin="/var/tmp/HeptaTorch-functional-nine-torch215-v2/"+name;pinned=t["inputs_before"][origin];meta=json.loads((v2/(name+".remote.json")).read_bytes())
  assert pin((v2/name).read_bytes())=={k:pinned[k] for k in ("bytes","sha256")}
  physical=pinned["physical"];assert meta["version"]==":".join(str(physical[i]) for i in (0,1,4,5,6))
 py=[v for k,v in t["inputs_before"].items() if k.endswith("/bin/python3.12")];assert len(py)==1 and py[0]["bytes"]==32185208 and py[0]["sha256"]=="56806810ad6a207b93255214d1670999f117a6f1f402f1210f728c1093dc3574"
 lock=json.loads((v2/"finite-lock.json").read_bytes());assert lock["path"]=="/var/tmp/HeptaTorch-torch215-finite-oracle-v1.lock" and lock["original35_strict_lock"] is False and lock["previously_existed"] is False and lock["physical"][4]==0 and stat.S_IMODE(lock["physical"][2])==0o600
 native_output=a.output/"native-records"
 native=subprocess.run([sys.executable,"-I","-S","-B",str(root/"native-packet/verify.py"),"--output",str(native_output)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
 (a.output/"native-replay-stdout.bin").write_bytes(native.stdout);(a.output/"native-replay-stderr.bin").write_bytes(native.stderr);assert native.returncode==0 and native.stderr==b""
 nr=json.loads((native_output/"report.json").read_bytes());assert nr["original_files"]==90 and nr["recorded_passed"]==11 and nr["recorded_checks"]==423 and nr["recorded_frames"]==402
 compared=a.output/"comparison.json"
 comparison=subprocess.run([sys.executable,"-I","-S","-B",str(root/"compare.py"),"--native",str(native_output/"originals/7cf5-actual-v1/report.json"),"--torch",str(v2/"actual/report.json"),"--matrix",str(root/"matrix.json"),"--output",str(compared)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
 (a.output/"comparison-stdout.bin").write_bytes(comparison.stdout);(a.output/"comparison-stderr.bin").write_bytes(comparison.stderr);assert comparison.returncode==0 and comparison.stderr==b""
 assert pin(compared.read_bytes())==idx["comparison"] and compared.read_bytes()==(restored/"torch215-v2/comparison.json").read_bytes()
 c=json.loads(compared.read_bytes());layout=[dict(case=row["name"],**x) for row in c["cases"] for x in row["observations"] if not x["strides_equal"]]
 assert len(layout)==1 and layout[0]["case"]=="clone-transpose-float64" and layout[0]["label"]=="retained-output-gradient" and layout[0]["native_strides"]==[1,3] and layout[0]["torch_strides"]==[2,1]
 result=dict(status="COMPLETE_NATIVE_AND_TORCH_FINITE_COMPARISON_REPLAY_PASS",collector_originals=56,native_originals=90,total_original_files=146,total_logical_bytes=965857,actual_native_cases=11,actual_native_checks=423,actual_native_frames=402,actual_torch_cases=11,actual_torch_checks=412,comparison_observations=46,comparison_elements=224,byte_identical_observations=43,retained_gradient_stride_differences=layout,full_layout_parity_qualified=False,original_setup_failure_preserved=True,original35_strict_lock_reused=False,native_executed=False,torch_executed=False,complete_installed_distribution_qualification=False,source33_qualified=False,default_qualified=False,global_ownership_qualified=False)
 (a.output/"report.json").write_bytes(enc(result));print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
