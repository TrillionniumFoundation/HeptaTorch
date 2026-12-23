#!/usr/bin/env python3
"""Boundary-frame replay: malformed requests require complete atomic native refusal."""
import argparse,hashlib,importlib,importlib.util,json,os,stat,struct,sys,threading,traceback
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def line(v):return(json.dumps(v,sort_keys=True,allow_nan=False)+"\n").encode()
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
def fields(s):return{k:str(getattr(s,k))for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def read(p,expected=None):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),"regular unchanged input "+str(p))
 b=p.read_bytes();t=p.lstat();need(fields(s)==fields(t),"stable full read "+str(p))
 row={"path":str(p),"bytes":len(b),"sha256":sha(b),"physical":fields(t)}
 if expected:need(row["bytes"]==expected["bytes"]and row["sha256"]==expected["sha256"],"fixed input "+str(p))
 return b,row
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def protocol(directory):
 d=Path(directory);t=json.loads((d/"transport.json").read_bytes())
 need(t["exit_code"]==0 and t["process_stopped"]and t["clean_eof"]and not t["cleanup_errors"]and t["error"]is None,"terminal zero and complete clean streams")
 need((d/"stderr.bin").read_bytes()==b""and(d/"stdout-after-responses.bin").read_bytes()==b"","complete empty final streams")
 need(t["binary_before"]==t["binary_after"],"binary before/after")
 rq=(d/"requests.frames.bin").read_bytes();rs=(d/"responses.frames.bin").read_bytes();events=[json.loads(x)for x in(d/"frames.jsonl").read_text().splitlines()]
 for name,b in(("requests.frames.bin",rq),("responses.frames.bin",rs),("frames.jsonl",(d/"frames.jsonl").read_bytes())):need(t[name]=={"bytes":len(b),"sha256":sha(b)},"complete trace binding "+name)
 qa=ra=commands=0
 for i,e in enumerate(events,1):
  need(e["frame"]==i,"ordered complete events")
  need(rq[qa:qa+8]==b"HTOWNR01"and rs[ra:ra+8]==b"HTOWNS01","owned envelopes")
  qn=16+struct.unpack_from("<Q",rq,qa+8)[0];rn=16+struct.unpack_from("<Q",rs,ra+8)[0];q=rq[qa:qa+qn];r=rs[ra:ra+rn]
  need(len(q)==qn and len(r)==rn and e["request"]=={"bytes":qn,"sha256":sha(q)}and e["response"]=={"bytes":rn,"sha256":sha(r)},"exact whole frame hashes")
  body=q[16:];count,total,version=struct.unpack_from("<3Q",body,8) if len(body)>=32 else (0,None,None);commands+=count
  magic,rv,rc,status=struct.unpack_from("<8s3Q",r,16);need(magic==b"HTORSP03"and rv==3 and status==e["status"],"complete response header")
  if status:need(rc==0 and len(r)==48,"atomic refusal has no partial rows")
  else:
   need(len(body)>=32 and total==len(body)and len(body)>=32+64*count,"accepted complete request extent")
   need(rc==count,"one response for each command");at=48
   for j in range(count):
    op,err,value,n=struct.unpack_from("<4Q",r,at);at+=32
    need(err==0 and op==struct.unpack_from("<Q",body,32+64*j)[0]and at+n<=len(r),"opcode and complete response row")
    at+=n
   need(at==len(r),"no response suffix")
  qa+=qn;ra+=rn
 need(qa==len(rq)and ra==len(rs)and len(events)==t["attempted_frames"]==t["completed_frames"],"every complete frame consumed")
 return{"frames":len(events),"commands":commands,"requests":{"bytes":len(rq),"sha256":sha(rq)},"responses":{"bytes":len(rs),"sha256":sha(rs)},"transport":{"bytes":len((d/"transport.json").read_bytes()),"sha256":sha((d/"transport.json").read_bytes())}}
def make_replay(api,replay_root):
 old=api._native.NativeSession
 class Replay(old):
  def __init__(self,binary,*,timeout=120,expected_sha256=None,trace_directory=None):
   self._closed=False;self._lock=threading.RLock();self._attempted=self._completed=0;self.cleanup_errors=[]
   self.d=Path(replay_root)/"traces"/Path(trace_directory).name;self.receipt=protocol(self.d)
   self.q=(self.d/"requests.frames.bin").read_bytes();self.r=(self.d/"responses.frames.bin").read_bytes();self.qi=self.ri=0
   t=json.loads((self.d/"transport.json").read_bytes());self.identity=t["binary_before"];self.binary=Path(binary);need(self.identity["sha256"]==expected_sha256,"saved exact-image identity")
  def exchange(self,body,*,expected_opcodes=None):
   need(not self._closed,"replay live session")
   query=b"HTOWNR01"+struct.pack("<Q",len(body))+bytes(body)
   need(self.q[self.qi:self.qi+len(query)]==query,"complete saved request bytes");self.qi+=len(query);self._attempted+=1
   need(self.r[self.ri:self.ri+8]==b"HTOWNS01","complete saved response envelope")
   n=struct.unpack_from("<Q",self.r,self.ri+8)[0];raw=self.r[self.ri+16:self.ri+16+n];need(len(raw)==n,"complete replay response")
   self.ri+=16+n;self._completed+=1
   rows=api._native._parse_response(raw)
   if expected_opcodes is not None:need(tuple(x.opcode for x in rows)==tuple(expected_opcodes),"replay exact requested opcodes")
   return rows
  def close(self):
   if self._closed:return
   need(self.qi==len(self.q)and self.ri==len(self.r)and self._attempted==self.receipt["frames"],"complete saved requests/responses replayed")
   self._closed=True
  def _abort(self):self._closed=True
 api._tensor.NativeSession=Replay
def compare(a):
 ref=[json.loads(x)for x in a.reference.read_text().splitlines()];act=[json.loads(x)for x in a.candidate.read_text().splitlines()]
 need(len(ref)==len(act)==2080,"entire fixed population")
 differences=[];fields_count=0;passed=0
 def walk(x,y,path):
  nonlocal fields_count
  fields_count+=1
  if type(x)is not type(y):return [{"field":path,"reference":x,"candidate":y}]
  if isinstance(x,dict):
   if set(x)!=set(y):return [{"field":path,"reference_keys":sorted(x),"candidate_keys":sorted(y)}]
   return sum((walk(x[k],y[k],path+"."+k)for k in sorted(x)),[])
  if isinstance(x,list):
   if len(x)!=len(y):return [{"field":path,"reference_length":len(x),"candidate_length":len(y)}]
   return sum((walk(u,v,path+"["+str(i)+"]")for i,(u,v)in enumerate(zip(x,y))),[])
  return []if x==y else[{"field":path,"reference":x,"candidate":y}]
 for i,(r,c)in enumerate(zip(ref,act)):
  need(r["semantic"]["case_id"]==c["semantic"]["case_id"],"fixed case order")
  delta=walk(r["semantic"],c["semantic"],"semantic")
  if delta:differences.append({"index":i,"case_id":r["semantic"]["case_id"],"differences":delta})
  else:passed+=1
 a.output.mkdir(parents=True,exist_ok=False);put(a.output/"differences.json",js(differences))
 report={"schema":"heptatorch.public-memory-format.strict-compare.r38.v1","status":"PASS"if passed==len(ref)else"FAIL","cases":len(ref),"passed":passed,"failed":len(differences),"compared_fields":fields_count,"reference":read(a.reference)[1],"candidate":read(a.candidate)[1],"expected_fields_dropped":False,"float_tolerance":None,"NaN_or_signed_zero_normalization":False}
 put(a.output/"report.json",js(report));print(json.dumps({k:report[k]for k in("status","cases","passed","failed","compared_fields")},sort_keys=True),flush=True)
 if a.require_pass:need(passed==len(ref),"strict full population comparison")
def collect(a):
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"pure isolated native/replay process")
 profile_raw,pr=read(a.profile);profile=json.loads(profile_raw);watch={pr["path"]:pr}
 for key,path in(("plan",a.plan),("observer",a.observer)):
  raw,row=read(path,profile[key]);watch[row["path"]]=row
  if key=="plan":cases=json.loads(raw)
 need(len(cases)==2080 and len({c["id"]for c in cases})==2080,"fixed complete population")
 for name,pin in profile["modules"].items():
  _,row=read(Path(profile["bindings"])/name,pin);watch[row["path"]]=row
 for pin in profile["products"].values():
  _,row=read(pin["path"],pin);watch[row["path"]]=row
 _,row=read(Path(__file__));watch[row["path"]]=row
 a.output.mkdir(parents=True,exist_ok=False);put(a.output/"source-inputs-before.json",js(watch));put(a.output/"profile.json",profile_raw)
 sys.path.insert(0,str(Path(profile["bindings"]).parent));api=importlib.import_module("heptatorch");observer=load(a.observer,"frozen_memory_format_observer")
 if a.mode=="replay":make_replay(api,a.replay)
 rows=[];metrics=[];lifetime=True
 image=profile["products"]["image"]
 try:
  with(a.output/"case-results.jsonl").open("xb")as stream:
   for index,case in enumerate(cases):
    trace=a.output/"traces"/case["id"]
    with api.TensorSession(image["path"],expected_sha256=image["sha256"],trace_directory=trace)as session:
     row=observer.observe(api,session,case)
    stream.write(line(row));stream.flush();rows.append(row)
    metric=protocol(trace)if a.mode=="native"else protocol(a.replay/"traces"/case["id"]);metrics.append({"case_id":case["id"],**metric})
    for check in row["native_checks"]:
     if check["stage"]=="released_handle":lifetime=lifetime and check["status"]=="REJECTED"and check["native_status"]==1
     else:lifetime=lifetime and check.get("audit")is True
    if index%200==0:print(json.dumps({"case":index,"completed":index+1,"mode":a.mode}),flush=True)
  after={}
  for path,old in watch.items():
   _,current=read(path,{"bytes":old["bytes"],"sha256":old["sha256"]});need(current==old,"whole bytes and nine physical fields unchanged");after[path]=current
  put(a.output/"source-inputs-after.json",js(after));put(a.output/"transport-census.json",js(metrics))
  same=True
  if a.mode=="replay":same=(a.output/"case-results.jsonl").read_bytes()==(a.replay/"case-results.jsonl").read_bytes();need(same,"complete replay observation bytes identical")
  report={"schema":"heptatorch.public-memory-format.native-collection.r38.v1","status":"COMPLETE_NATIVE_OBSERVATIONS"if a.mode=="native"else"PASS_COMPLETE_SAVED_FRAME_REPLAY","mode":a.mode,"cases":len(rows),"sessions":len(metrics),"frames":sum(m["frames"]for m in metrics),"commands":sum(m["commands"]for m in metrics),"all_completed_processes_exit_zero_dual_eof":True,"source_whole_bytes_and_nine_fields_unchanged":True,"released_public_tensor_handles_revoked_and_audits_pass":lifetime,"case_results":read(a.output/"case-results.jsonl")[1],"same_complete_replay_observations":same,"product":image,"profile":pr,"expected_values_generated":False,"Torch_executed":False,"native_processes_executed":len(rows)if a.mode=="native"else 0,"strict_numerical_comparison_is_separate":True}
  put(a.output/"report.json",js(report));print(json.dumps({k:report[k]for k in("status","cases","sessions","frames","commands","released_public_tensor_handles_revoked_and_audits_pass")},sort_keys=True),flush=True)
 except BaseException:
  put(a.output/"failure.json",js({"status":"FAIL","completed":len(rows),"traceback":traceback.format_exc()}));raise
def main():
 p=argparse.ArgumentParser();p.add_argument("--mode",choices=("native","replay","compare"),required=True);p.add_argument("--profile",type=Path);p.add_argument("--plan",type=Path);p.add_argument("--observer",type=Path);p.add_argument("--reference",type=Path);p.add_argument("--candidate",type=Path);p.add_argument("--replay",type=Path);p.add_argument("--output",type=Path,required=True);p.add_argument("--require-pass",action="store_true");a=p.parse_args()
 if a.mode=="compare":compare(a)
 else:collect(a)
if __name__=="__main__":main()
