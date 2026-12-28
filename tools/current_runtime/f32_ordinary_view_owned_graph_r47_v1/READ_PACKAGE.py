"""Verify preserved complete view records without executing HIA, SOURCE, compiler or native."""
import argparse,base64,hashlib,json,lzma,re,types,zlib
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(x):return{k:x[k]for k in("bytes","sha256")}
def parse(b):
 def pairs(rows):
  d={}
  for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
  return d
 return json.loads(b,object_pairs_hook=pairs)
def textof(x):
 if type(x)is str:return x
 t=x.get("whole_utf8",x.get("text"));need(type(t)is str and pin(t.encode())==ident(x),"whole text endpoint");return t
def inverse(row):
 a=textof(row["before"]);z=textof(row["after"]);t=a;steps=[]
 for e in row["edits"]:
  old=e["before"];new=e["after"];need(old and t.count(old)==1,"unique original edit")
  at=t.index(old);need("offset"not in e or at==e["offset"],"exact offset")
  t=t[:at]+new+t[at+len(old):];steps.append((at,old,new))
 need(t==z,"whole forward")
 for at,old,new in reversed(steps):
  need(t[at:at+len(new)]==new,"exact inverse span");t=t[:at]+old+t[at+len(new):]
 need(t==a,"whole inverse");return a,z
def module(raw,name):
 m=types.ModuleType(name);exec(compile(raw,name,"exec"),m.__dict__);return m
def verify(root,runtime=None):
 root=root.resolve()
 def read(n):
  p=Path(n);need(n==str(p)and not p.is_absolute()and all(x not in(".","..","")for x in p.parts),"normalized relative path")
  p=root/p;need(p.is_file()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary file");return p.read_bytes()
 mr=read("PACKAGE_MANIFEST.json");M=parse(mr);need(pin(mr)==parse(read("PACKAGE_LOCK.json"))["manifest"],"manifest lock")
 D={n:read(n)for n in M["files"]}
 need(all(pin(D[n])==p for n,p in M["files"].items()),"every complete file pin")
 need(len(D)==M["file_count"]and sum(map(len,D.values()))==M["total_bytes"],"whole population")
 S=parse(D["source/PATCH_SPEC.json"]);T=module(D["source/TRANSFORM.py"],"T");V=module(D["source/VERIFY.py"],"V")
 structure=V.verify(D["source/PATCH_SPEC.json"],D["source/OWNER.before.hepta"],D["source/TRANSFORM.py"],D["original/SSA_CHECK.original.py"])
 need(T.apply_owner(D["source/OWNER.before.hepta"],S)==D["source/OWNER.after.hepta"]and T.apply_owner(D["source/OWNER.after.hepta"],S,True)==D["source/OWNER.before.hepta"],"full owner endpoints")
 for a,z in((1,2),(2,3),(3,4)):
  d=parse(D["inverse/MODEL_V%d_TO_V%d_WHOLE_INVERSE.json"%(a,z)]);x,y=inverse(d.get("model",d))
  need(x.encode()==D["models/v%d/MODEL.py"%a]and y.encode()==D["models/v%d/MODEL.py"%z],"whole model version")
  need(textof(d["request"]["before"]).encode()==D["models/v%d/INPUTS.json"%a]and textof(d["request"]["after"]).encode()==D["models/v%d/INPUTS.json"%z],"whole request version")
 proofs={};reports={}
 for v in(1,2,4):
  p="actual/model-v%d/"%v;R=parse(D[p+"REPORT.json"]);A=parse(D[p+"ACTUAL.json"])
  need(ident(A["report"])==pin(D[p+"REPORT.json"])and A["exit_code"]==(0 if v==4 else 1),"original actual status")
  need(R["status"]==("PASS_COMPLETE_HIA_CONSTRUCTOR_QUERY_AND_BOUNDARIES"if v==4 else"FAIL"),"original model outcome")
  need(A["budget"]==R["budget"]==dict(cpu_seconds=30,as_bytes=2147483648,alarm_seconds=60),"original limits")
  need(parse(D["models/v%d/INPUTS.json"%v])==R["inputs"],"whole original inputs")
  c=base64.b64decode(D[p+"COMPLETE_PROOF.json.zlib.b64"].strip(),validate=True);need(pin(c)==ident(R["proof"]),"complete compressed proof")
  exp=R["proof"]["decoded"];z=zlib.decompressobj();raw=z.decompress(c,exp["bytes"]+1)
  need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==exp,"complete decoded proof and EOF")
  P=parse(raw);proofs[v]=P;reports[v]=R
  if "model_projection"in P:
   x,y=inverse(P["model_projection"]);need(x.encode()==D["original/SOURCE_MODEL.original.py"],"complete original VM")
   inverse(P["model_projection"]["subclass_projection"])
  for k,row in P.get("states",{}).items():need(pin(bytes.fromhex(row["whole_hex"]))==ident(row)and row["sha256"]==k,"complete Owner bytes")
  for row in P.get("records",[]):
   for k in("before","state"):need(ident(P["states"][row[k]["sha256"]])==row[k],"complete state reference")
   need(len(bytes.fromhex(row["output"]))==4096,"whole output")
 P=proofs[4];R=reports[4];need(len(P["positive_views"])==4 and len(P["atomic_negatives"])==8 and len(P["classifier_boundaries"])==960 and len(P["arity_boundaries"])==189 and len(P["owner_reader_boundary"]["states"])==40,"complete original controls")
 need(len(P["all_helpers"])==183 and P["parent_runtime"]==S["parent_runtime"]and R["constructed_view_states_are_observed"]is False,"scope and helper closure")
 rows={x["name"]:x for x in S["functions"]}
 for n,e in P["all_helpers"].items():
  need(pin(e["whole_utf8"].encode())==ident(e),"whole executed body")
  need(e["candidate_whole_utf8"]==(rows[n]["after"]["text"]if n in rows else e["whole_utf8"]),"exact two modified helper bodies")
 rebound=False
 if runtime is not None:
  raw=runtime.read_bytes();need(pin(raw)==S["parent_runtime"],"exact parent runtime")
  f={m[1]:m[0]for m in re.finditer(r"^fn (\w+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n.*?^end\n",raw.decode(),re.M|re.S)}
  need(len(f)==4460 and all(f[n]==e["whole_utf8"]for n,e in P["all_helpers"].items()),"all executed bodies in full namespace")
  new=T.apply_runtime(raw,S);need(T.apply_runtime(new,S,True)==raw and pin(new)==P["candidate_runtime"],"whole runtime inverse");rebound=True
 for label,key in(("requests","whole_requests"),("responses","whole_responses")):
  bb=base64.b64decode(D["original/failure/"+label+".frames.bin.b64"].strip(),validate=True);need(pin(bb)==S["original_failure"][key],"complete original wire")
 wire=parse(D["original/FAILURE_WIRE19.json"]);need(len(wire)==19 and wire[-1]["frame"]==19 and wire[-1]["status"]==7,"original failure")
 owner=lzma.decompress(base64.b64decode(D["original/failure/root-owner.xz.b64"].strip(),validate=True))
 need(pin(owner)==P["observed_root"]["identity"]and parse(D["original/failure/census-0000.json"])==P["observed_root"]["census"],"observed frame4 whole Owner")
 return dict(schema="r47.f32-view.archive-reader.v1",status="PASS_COMPLETE_RECORDED_FILES_ONLY",files=len(D),bytes=sum(map(len,D.values())),component_structure=structure["status"],model_outcomes={str(v):reports[v]["status"]for v in(1,2,4)},v3_executed=False,complete_proofs=3,parent_runtime_rebound=rebound,HIA_reexecuted=False,SOURCE_executed=False,compiler_executed=False,native_executed=False)
if __name__=="__main__":
 a=argparse.ArgumentParser();a.add_argument("--package",type=Path,default=Path(__file__).resolve().parent);a.add_argument("--runtime",type=Path);q=a.parse_args()
 print(json.dumps(verify(q.package,q.runtime),sort_keys=True))
