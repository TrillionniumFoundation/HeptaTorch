"""Complete original-file recovery and exact recorded-wire replay; no native launch."""
import argparse,base64,gzip,hashlib,importlib.util,inspect,json,os,stat,struct,sys,tarfile,threading,weakref
from pathlib import Path,PurePosixPath
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def safe(x):
 p=PurePosixPath(x)
 assert not p.is_absolute() and p.parts and all(v not in ("",".","..") for v in p.parts) and p.as_posix()==x
 return p
def module(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def recover(root,output,idx):
 output.mkdir(parents=True,exist_ok=False)
 archive=output/"originals.tar.gz"
 with archive.open("xb") as stream:
  for r in idx["parts"]:
   raw=(root/safe(r["path"])).read_bytes();assert pin(raw)=={k:r[k] for k in ("bytes","sha256")}
   b=base64.b64decode(raw,validate=False);assert base64.b64encode(b)+b"\n"==raw and pin(b)==r["decoded"];stream.write(b)
 assert pin(archive.read_bytes())==idx["archive"]
 h=hashlib.sha256();n=0
 with gzip.open(archive,"rb") as stream:
  for b in iter(lambda:stream.read(65536),b""):h.update(b);n+=len(b)
 assert dict(bytes=n,sha256=h.hexdigest())==idx["tar"]
 restored=output/"originals";restored.mkdir();seen=set();rows={}
 with tarfile.open(archive,"r|gz") as tf:
  it=iter(tf);first=next(it);assert first.isreg() and first.name=="manifest.json"
  mr=tf.extractfile(first).read();assert pin(mr)==idx["manifest"];manifest=json.loads(mr)
  assert manifest["schema"]=="heptatorch.functional-nine.originals.v1"
  for r in manifest["files"]:
   name=safe(r["path"]).as_posix();assert name not in rows;rows[name]=r
  for item in it:
   assert item.isreg() and item.name.startswith("originals/")
   name=safe(item.name[10:]).as_posix();assert name in rows and name not in seen
   r=rows[name];assert item.mode==r["mode"] and item.size==r["bytes"]
   b=tf.extractfile(item).read();assert pin(b)=={k:r[k] for k in ("bytes","sha256")}
   p=restored/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);p.chmod(r["mode"])
   assert p.read_bytes()==b and stat.S_IMODE(p.stat().st_mode)==r["mode"];seen.add(name)
 assert seen==set(rows) and len(rows)==idx["logical_files"]==manifest["logical_files"]
 assert sum(r["bytes"] for r in rows.values())==idx["logical_bytes"]==manifest["logical_bytes"]
 return restored,rows
def verify(root,restored,idx,rows):
 matrix=json.loads((restored/"matrix.json").read_bytes())
 assert pin((restored/"matrix.json").read_bytes())==idx["matrix"]
 oracle=module("independent_frozen_oracle",restored/"freeze_matrix.py")
 assert oracle.encoded(oracle.matrix())==(restored/"matrix.json").read_bytes()
 report=json.loads((restored/"7cf5-actual-v1/report.json").read_bytes())
 assert pin((restored/"7cf5-actual-v1/report.json").read_bytes())==idx["report"]
 assert report["status"]=="PASS" and report["passed"]==report["total"]==11
 assert report["inputs_before"]==report["inputs_after"]
 for k in ("torch_executed","hia_modified","native_rebuilt","default_qualified","source33_qualified","global_ownership_qualified"):
  assert report[k] is False
 for path,info in report["inputs_before"].items():
  try:relative=Path(path).relative_to(idx["original_root"]).as_posix()
  except ValueError:
   assert {k:info[k] for k in ("bytes","sha256")}==idx["native"];continue
  assert pin((restored/safe(relative)).read_bytes())=={k:info[k] for k in ("bytes","sha256")}
  assert info["physical"]==rows[relative]["physical"]
 assert [json.loads(line) for line in (restored/"7cf5-actual-v1/cases.jsonl").read_text().splitlines()]==report["cases"]
 runner=module("frozen_functional_runner",restored/"run.py")
 from heptatorch import _native as N
 from heptatorch import _tensor as T
 assert Path(N.__file__).resolve()==(restored/"bindings/heptatorch/_native.py").resolve()
 class Replay(N.NativeSession):
  """Reuse original encoder/parser. Every complete outgoing frame must equal its recorded original."""
  def __init__(self,directory):
   self._closed=False;self.events=(directory/"frames.jsonl").open("r")
   self.requests=(directory/"requests.frames.bin").open("rb");self.responses=(directory/"responses.frames.bin").open("rb");self.count=0
  def exchange(self,body,*,expected_opcodes=None):
   assert not self._closed and isinstance(body,(bytes,bytearray,memoryview)) and len(body)<=N.MAX_BODY_BYTES
   row=json.loads(next(self.events));self.count+=1;assert row["frame"]==self.count and row["status"]==0
   q=self.requests.read(row["request"]["bytes"]);r=self.responses.read(row["response"]["bytes"])
   assert pin(q)==row["request"] and pin(r)==row["response"]
   assert q==b"HTOWNR01"+struct.pack("<Q",len(body))+bytes(body)
   magic,length=struct.unpack_from("<8sQ",r);assert magic==b"HTOWNS01" and length==len(r)-16 and 32<=length<=N.MAX_BODY_BYTES
   responses=N._parse_response(r[16:])
   if expected_opcodes is not None:assert tuple(x.opcode for x in responses)==tuple(map(N._word,expected_opcodes))
   return responses
  def close(self):
   assert not self._closed
   assert not self.events.read(1) and not self.requests.read(1) and not self.responses.read(1)
   self.events.close();self.requests.close();self.responses.close();self._closed=True
 frontend=[]
 for name in matrix["functions"]:
  fn=getattr(runner.ht,name);names=["input","other"] if name=="matmul" else ["input"]
  assert list(inspect.signature(fn).parameters)==names and name in runner.ht.__all__
  try:fn(*([object(),object()] if name=="matmul" else [object()]))
  except TypeError:frontend.append(dict(name=name,status="PASS",signature=names,no_tensor_created=True))
  else:raise AssertionError("non-Tensor accepted")
 assert frontend==report["frontend"]
 replayed=[];frames=checks=0
 for case,original in zip(matrix["cases"],report["cases"],strict=True):
  assert case["name"]==original["name"] and original["status"]=="PASS" and original["stage"]=="complete"
  directory=restored/"7cf5-actual-v1"/case["name"]
  trace=runner.R.verify_transport(directory,idx["native"])
  assert trace["frames"]==original["transport"]["frames"] and trace["terminal"]==original["transport"]["terminal"]
  for filename,old in original["transport"]["originals"].items():
   rel="7cf5-actual-v1/"+case["name"]+"/"+filename
   assert old["physical"]==rows[rel]["physical"]
   assert {k:old[k] for k in ("bytes","sha256")}=={k:trace["originals"][filename][k] for k in ("bytes","sha256")}
  replay=Replay(directory)
  session=T.TensorSession.__new__(T.TensorSession);session.native=replay;session._gate=threading.RLock();session._tensors=weakref.WeakValueDictionary()
  row=dict(name=case["name"],status="FAIL",stage="start")
  runner.run_case(session,case,row);replay.close();row["status"]="PASS"
  assert row=={k:v for k,v in original.items() if k!="transport"}
  assert all(x["passed"] for x in row["checks"]) and replay.count==trace["frames"]
  frames+=replay.count;checks+=len(row["checks"])
  replayed.append(dict(name=case["name"],frames=replay.count,checks=len(row["checks"]),same_complete_outgoing_frames=True,same_checks_and_observations=True))
 assert frames==report["total_frames"]==402 and checks==report["total_checks"]==423
 terminal=json.loads((restored/"7cf5-control-v1/terminal.json").read_bytes())
 assert terminal["exit_code"]==0 and terminal["stdout_eof"] and terminal["stderr_eof"] and not terminal["timed_out"]
 assert terminal["stderr"]["bytes"]==0
 for name in ("stdout","stderr"):assert pin((restored/"7cf5-control-v1"/(name+".bin")).read_bytes())==terminal[name]
 return dict(status="COMPLETE_ORIGINALS_AND_EXACT_RECORDED_WIRE_REPLAY_PASS",original_files=len(rows),logical_bytes=idx["logical_bytes"],recorded_passed=11,recorded_cases=11,recorded_checks=checks,recorded_frames=frames,frontend_rejections=9,cases=replayed,original_physical_ids_not_reused=True,mathematical_matrix_regenerated_byte_exact=True,native_executed=False,torch_executed=False,default_qualified=False,source33_qualified=False,global_ownership_qualified=False)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 root=Path(__file__).resolve().parent;idx=json.loads((root/"archive-index.json").read_bytes())
 assert idx["schema"]=="heptatorch.functional-nine.archive-index.v1"
 restored,rows=recover(root,a.output,idx);result=verify(root,restored,idx,rows)
 (a.output/"report.json").write_bytes(enc(result));print(json.dumps(result,sort_keys=True));return 0
if __name__=="__main__":raise SystemExit(main())
