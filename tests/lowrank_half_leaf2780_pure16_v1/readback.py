#!/usr/bin/env python3
"""Zero-child replay of all16 exact2780 normal leaf cases with every original observer predicate unchanged."""
import argparse,gzip,hashlib,importlib.util,json,os,stat,struct,sys
from pathlib import Path
VIOLATIONS=[]
def audit(event,args):
 if event=="subprocess.Popen" or event in ("os.system","os.exec","os.fork","os.forkpty") or event.startswith(("os.spawn","os.posix_spawn")):
  VIOLATIONS.append(event);raise RuntimeError("pure replay cannot create or exec a process")
 if event=="import" and str(args[0]).split(".")[0]=="torch":
  VIOLATIONS.append(event);raise RuntimeError("pure replay cannot import Torch")
sys.addaudithook(audit)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def identity(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary full singlelink input")
 h=hashlib.sha256();n=0
 with p.open("rb") as f:
  while block:=f.read(1048576):n+=len(block);h.update(block)
 z=p.lstat();fields=lambda x:[x.st_dev,x.st_ino,x.st_mode,x.st_size,x.st_mtime_ns,x.st_ctime_ns]
 need(fields(a)==fields(z) and n==a.st_size,"full input stable through EOF")
 return dict(bytes=n,sha256=h.hexdigest(),mode=stat.S_IMODE(a.st_mode),physical=fields(a))
def module(p,name):
 sp=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def frames(raw,magic):
 result=[];at=0
 while at<len(raw):
  need(raw[at:at+8]==magic and at+16<=len(raw),"every original frame header")
  n=struct.unpack_from("<Q",raw,at+8)[0];at+=16;need(32<=n<=1048576 and at+n<=len(raw),"every original frame length")
  result.append(raw[at:at+n]);at+=n
 need(at==len(raw),"entire original frame EOF");return result
class Replay:
 def __init__(self,original,binary,directory):
  self.original=original;self.i=0;self.cache={};self.rows=json.loads((original/"frames.json").read_bytes())
  self.requests=frames((original/"raw/requests.frames.bin").read_bytes(),b"HTOWNR01")
  self.responses=frames((original/"raw/responses.frames.bin").read_bytes(),b"HTOWNS01")
  raw=(original/"raw/transport.json").read_bytes()
  # The complete frozen owner_client emits a literal backslash-n suffix.
  if raw.endswith(bytes([92,110])):raw=raw[:-2]
  t=json.loads(raw);need(t["frames"]==len(self.rows)==len(self.requests)==len(self.responses) and t["exit_code"]==0 and t["responses_before_stdin_eof"],"complete actual transport successful terminal and frame census")
  need(t["executable_sha256"]==hashlib.sha256(binary.read_bytes()).hexdigest(),"exact recorded native executable")
  self.pid=t["pid"];self.exit_code=None;self.current=self.endpoint(self.rows[0]["before"])
  for i,(row,request,response) in enumerate(zip(self.rows,self.requests,self.responses)):
   need(row["frame"]==i+1 and row["request"]==pin(request) and row["response"]==pin(response),"each complete actual frame joins independent original records")
  self.owner_reads=0
 def endpoint(self,row):
  p=Path(row["archive"]["path"]);need(p.parent==self.original/"owners","only this exact original case Owner archive")
  b=p.read_bytes();need(pin(b)=={k:row["archive"][k] for k in ("bytes","sha256")},"whole compressed Owner")
  raw=gzip.decompress(b);need(pin(raw)==row["raw"] and len(raw)==row["length"],"entire original physical Owner through EOF")
  return dict(pointer=row["pointer"],length=row["length"],live=row["live"],bytes=raw)
 def owner(self):
  self.owner_reads+=1;return self.current
 def exchange(self,packet):
  need(self.i<len(self.rows) and packet==self.requests[self.i],"entire original normal wire request unchanged")
  row=self.rows[self.i];need(self.current==self.endpoint(row["before"]),"complete Owner and mapping continuous before every frame")
  self.current=self.endpoint(row["after"]);answer=self.responses[self.i];self.i+=1;return answer
 def finish(self):
  need(self.i==len(self.rows) and self.owner_reads==2*len(self.rows),"all original frames and complete Owner endpoints consumed")
  self.exit_code=0
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"actual -I -S -B")
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--native-root",type=Path,required=True);ap.add_argument("--build",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 root=a.native_root.resolve(strict=True);out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
 paths=sorted(root.rglob("*"));need(all(not p.is_symlink() and (p.is_file() or p.is_dir()) for p in paths),"whole original source/raw tree population")
 inputs={str(p):identity(p) for p in paths if p.is_file()}
 for p in (a.build/"runtime.hepta",a.build/"heptatorch",a.build/"build.json"):inputs[str(p)]=identity(p)
 need(inputs[str(a.build/"runtime.hepta")]["sha256"]=="aa9ccc6eba4a1e558e872bd14c8dce1bd3bbc11a678a0d03ea4a096f23c8e915" and inputs[str(a.build/"heptatorch")]["sha256"]=="2f7abd91568b63e8407f2179e6603ea74ca22a89fa60215bf2d19b46fda416da","exact actual source and image")
 driver=root/"source/run.py";need(inputs[str(driver)]["sha256"]=="56767acf88732aa052343e8602102104c2b772fb62129d97aff7b5660f4d4640","entire unchanged correct-wire normal16 driver")
 original=json.loads((root/"native16/report.json").read_bytes())
 need(original["status"]=="PASS_ALL16_NORMAL_FACTORY_FLAGS_AND_RELEASE" and original["cases"]==16 and not original["failed"] and original["frames"]==336 and original["complete_owner_endpoints"]==672,"entire actual native16 report")
 copied=json.loads((root/"basis-copy-proof.json").read_bytes())["files"]
 need(len(copied)==11 and {p.name for p in (root/"basis").iterdir()}==set(copied),"whole original eleven-file basis")
 for name,row in copied.items():
  observed=inputs[str(root/"basis"/name)]
  need(all(observed[k]==row[k] for k in ("bytes","sha256","mode")),"whole original copied observer bytes and modes")
 normal=module(driver,"whole_original_leaf16_driver");probe=normal.module(root/"basis/probe.py","whole_original_leaf16_probe")
 wire=probe.module("protocol");memory=probe.module("memory");lifetime=probe.module("lifetime")
 results=[];sessions=[]
 for i,expected in enumerate(original["rows"]):
  spec=expected["spec"];case=root/"native16"/("%02d-dtype%d-rank%d-grad%d"%(i,spec["dtype"],len(spec["shape"]),spec["requires"]))
  def factory(binary,*,directory):
   replay=Replay(case,Path(binary),directory);sessions.append(replay);return replay
  wire.Session=factory
  row=normal.one_case(probe,wire,memory,lifetime,a.build/"heptatorch",out/("%02d"%i),spec)
  need(row==expected,"whole original normal16 row including all84-word/table/lifetime predicates reproduced exactly")
  results.append(dict(index=i,recorded_original_pid=row["actual_pid"],frames=row["frames"],whole_original_row_equal=True))
 need(len(sessions)==16 and sum(s.i for s in sessions)==336 and sum(s.owner_reads for s in sessions)==672 and all(s.exit_code==0 for s in sessions),"all original sessions fully consumed")
 for name,expected in inputs.items():need(identity(Path(name))==expected,"every original input unchanged through whole EOF")
 need({str(p) for p in root.rglob("*") if p.is_file()}=={name for name in inputs if Path(name).is_relative_to(root)} and not VIOLATIONS,"whole original population unchanged; no forbidden execution")
 report=dict(schema="heptatorch.lowrank-half-leaf2780.normal16.complete-pure.v1",status="PASS_ALL16_NORMAL_LEAF_COMPLETE_ZERO_CHILD_REPLAY",cases=16,frames=336,complete_owner_endpoints=672,rows=results,inputs=inputs,complete_original_files=len(inputs),complete_original_bytes=sum(x["bytes"] for x in inputs.values()),every_original_normal_row_equal=True,children_started=0,Torch_executed=False,audit_violations=VIOLATIONS,numerical_native_image_qualification_transferred=False)
 (out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:report[k] for k in ("status","cases","frames","complete_owner_endpoints","complete_original_files","complete_original_bytes","children_started","Torch_executed")}),flush=True)
if __name__=="__main__":main()
