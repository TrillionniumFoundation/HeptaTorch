import ast,hashlib,json,os,resource,signal,sys,time,types
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def unique(items):
 d={}
 for k,v in items:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def whole(r):
 b=r["whole_utf8"].encode();need(pin(b)==ident(r),"whole inverse side");return b
def inverse(x,expected):
 a,b=whole(x["before"]),whole(x["after"]);need(b==expected,"exact candidate")
 v=a;positions=[]
 for e in x["edits"]:
  f,t=e["before"].encode(),e["after"].encode()
  need(v.count(f)==1 and pin(v)==e["whole_before"],"unique whole forward")
  at=v.index(f);need(at==e["offset"],"exact offset");positions.append(at)
  v=v[:at]+t+v[at+len(f):];need(pin(v)==e["whole_after"],"whole forward output")
 need(v==b,"whole forward")
 for e,at in reversed(list(zip(x["edits"],positions))):
  f,t=e["before"].encode(),e["after"].encode();need(v[at:at+len(t)]==t,"reverse span")
  v=v[:at]+f+v[at+len(t):];need(pin(v)==e["whole_before"],"whole reverse")
 need(v==a,"entire inverse")
 return dict(before=pin(a),after=pin(b),edits=len(positions))
def metadata(x,expected,key):
 a,b=whole(x["before"]),whole(x["after"]);need(b==expected,"whole metadata after")
 before,restored=parse(a),parse(b)
 for field in x[key]:
  parts=field.split("/");old,current=before,restored
  for k in parts[:-1]:old,current=old[k],current[k]
  if parts[-1]in old:current[parts[-1]]=old[parts[-1]]
  else:current.pop(parts[-1])
 need(enc(restored)==enc(before),"only declared complete metadata fields")
 return dict(before=pin(a),after=pin(b),fields=x[key])
def put(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole new file readback");return dict(path=str(p),**pin(b))
def module(name,b):
 ast.parse(b);m=types.ModuleType(name);m.__file__=name;exec(compile(b,name,"exec"),m.__dict__);return m

import re,stat,traceback,zlib,copy,base64
READS={}
READ_CALLS=0
def stable_read(r):
 global READ_CALLS
 need(type(r)is dict and all(k in r for k in("path","bytes","sha256")),"full source input")
 p=Path(r["path"]);need(p.is_absolute()and str(p)==r["path"]and ".."not in p.parts and type(r["bytes"])is int and r["bytes"]>=0,"absolute regular input")
 parent=os.open("/",os.O_RDONLY|os.O_DIRECTORY)
 try:
  for part in p.parts[1:-1]:
   child=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=parent);os.close(parent);parent=child
  fd=os.open(p.name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=parent)
  try:
   before=os.fstat(fd);need(stat.S_ISREG(before.st_mode)and before.st_nlink==1 and before.st_size==r["bytes"],"whole ordinary pinned input")
   with os.fdopen(fd,"rb",closefd=False)as f:b=f.read(r["bytes"]+1)
   after=os.fstat(fd);named=os.stat(p.name,dir_fd=parent,follow_symlinks=False)
   stamp=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink,s.st_mode,s.st_uid,s.st_gid)
   need(stamp(before)==stamp(after)==stamp(named)and pin(b)==ident(r),"whole stable input bytes and directory entry")
  finally:os.close(fd)
 finally:os.close(parent)
 prior=READS.get(r["path"]);rr=dict(path=r["path"],**pin(b))
 need(prior is None or prior["row"]==rr,"one immutable identity per physical input")
 READS[r["path"]]=dict(row=rr,calls=1 if prior is None else prior["calls"]+1);READ_CALLS+=1
 return b
def extract(raw):
 text=raw.decode()
 begin=text.index(' need(R["schema"]=="r47.page-cursor.current47.complete-source.v1"and R["status"]==handoff["status"]==I["status"]==STATUS\n')
 g=text.index(' need(I["schema"]=="r47.page-cursor.current47.actual-local-source-index.v1"and I["actual_structure"]is True and I["actual_source"]is True\n')
 end=text.index(' need(R["resource"]==RESOURCE',max(begin,g))
 return text[min(begin,g):end]
def outcome(fn,values):
 try:
  result=fn(**values);need(result is None,"complete guard region returns no substitute value")
  return dict(accepted=True)
 except (ValueError,AssertionError,KeyError,TypeError)as e:return dict(accepted=False,type=type(e).__name__,message=str(e))
def alarm_handler(_a,_b):raise TimeoutError("complete actual index guard finite wall budget")
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated guard controls")
 q=parse(sys.stdin.buffer.read(65537));fields=("driver","caller","old_binding","new_binding","inverse","contract","runner","diagnostic")
 need(set(q)==set(fields)|{"schema","ready","fixtures","output","resource"}and q["schema"]=="r47.original32.exact-actual-index-guard-controls.v1"and q["ready"]is True,"closed guard request")
 need(q["resource"]==dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=536870912),"fixed control limits")
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));signal.signal(signal.SIGALRM,alarm_handler);signal.alarm(30)
 raw={k:stable_read(q[k])for k in fields};fraw={k:stable_read(r)for k,r in q["fixtures"].items()}
 need(Path(__file__)==Path(q["driver"]["path"]),"actual complete guard controller path")
 caller,driver=raw["caller"],raw["driver"]
 need(caller[:caller.index(b"\nimport re,stat,traceback,zlib")]==driver[:driver.index(b"\nimport re,stat,traceback,zlib")],"whole original helper prefix")
 need(caller[caller.index(b"def stable_read(r):"):caller.index(b"def alarm_handler")]==driver[driver.index(b"def stable_read(r):"):driver.index(b"def extract")],"whole original nine-field reader")
 need(pin(raw["old_binding"])==dict(bytes=53906,sha256="3be622ef405022b2eb9425e64fa89a0adf8c61c62a989e84c88eac936f5e6309")and pin(raw["new_binding"])==dict(bytes=53906,sha256="dd6336f092d0367f549097f132a6d2df7bf0dbefb6bc234dddf09ed297947674"),"whole exact old/new binders")
 inv=parse(raw["inverse"]);iv=inverse(inv,raw["new_binding"]);need(whole(inv["before"])==raw["old_binding"]and len(inv["edits"])==1,"one complete original schema guard reorder")
 old,new=extract(raw["old_binding"]),extract(raw["new_binding"])
 need(old==inv["edits"][0]["before"]and new==inv["edits"][0]["after"],"all original guard statements used in actual control")
 old_m,new_m=module("_old_index_guard_binding",raw["old_binding"]),module("_new_index_guard_binding",raw["new_binding"])
 runner=module("_unchanged_actual_source_runner",raw["runner"]);SC=parse(raw["contract"])
 need(runner.EP==SC["current_endpoint"]and runner.LIMITS==SC["limits"],"original complete runner constants and SOURCE contract")
 for m,block in((old_m,old),(new_m,new)):
  ast.parse(raw["new_binding"]);exec(compile("def complete_guard(R,handoff,I,outer,outer_h,runner,SC):\n"+block,m.__file__,"exec"),m.__dict__)
 values={k:parse(fraw[k])for k in("R","handoff","I","outer","outer_h")};values.update(runner=runner,SC=SC)
 need(set(q["fixtures"])=={"R","handoff","I","outer","outer_h","canonical"}and q["fixtures"]["R"]==SC["source_report"]and q["fixtures"]["I"]==SC["actual_local_source_index"],"actual successful fixture identities")
 baseline=[outcome(m.complete_guard,values)for m in(old_m,new_m)];need(baseline==[{"accepted":True},{"accepted":True}],"old/new complete guards accept full actual successful record")
 canonical=parse(fraw["canonical"]);need("status"not in canonical and pin(fraw["canonical"])==ident(SC["current_endpoint"]["source_index"]),"whole actual diagnostic canonical index has no status")
 fail_values=dict(values,I=canonical)
 old_failure=outcome(old_m.complete_guard,fail_values);new_failure=outcome(new_m.complete_guard,fail_values)
 diagnostic=parse(raw["diagnostic"]);original_failure=diagnostic["controls"][-1]
 need(original_failure["original_control"]["id"]==13 and original_failure["prepared"]is True and original_failure["error"]["type"]=="KeyError"and original_failure["error"]["message"]=="'status'","actual original13 failure unchanged")
 need(old_failure==dict(accepted=False,type="KeyError",message="'status'")and new_failure==dict(accepted=False,type="ValueError",message="whole actual current qualified local index"),"exact actual13 defect reproduced and original intended predicate restored")
 cases=[]
 def negative(name,I):
  args=dict(values,I=I);a=outcome(old_m.complete_guard,args);b=outcome(new_m.complete_guard,args)
  need(a==b and b.get("accepted")is False and b.get("type")=="ValueError","all retained original negative predicates agree "+name)
  cases.append(dict(name=name,old=a,new=b,mutated_I=I))
 for name in("actual_structure","actual_source"):
  I=copy.deepcopy(values["I"]);I[name]=False;negative(name,I)
 for name in("functions","blocks","instructions","external_calls","unit_count"):
  I=copy.deepcopy(values["I"]);I["counts"][name]-=1;negative("counts/"+name,I)
  I=copy.deepcopy(values["I"]);I[name]-=1;negative("top_level/"+name,I)
 for name in runner.LIMITS:
  I=copy.deepcopy(values["I"]);I["limits"][name]-=1;negative("limits/"+name,I)
 I=copy.deepcopy(values["I"]);I["status"]="FAIL";negative("status",I)
 I=copy.deepcopy(values["I"]);I["full_SOURCE_admission"]=None;negative("full_SOURCE_admission",I)
 for name in("actual_cold","actual_native"):
  I=copy.deepcopy(values["I"]);I[name]={"inherited":True};negative(name,I)
 for name in runner.EP:
  I=copy.deepcopy(values["I"]);I[name]=copy.deepcopy(I[name]);I[name]["sha256"]="0"*64;negative("endpoint/"+name,I)
 need(len(cases)==33,"complete explicit33 retained-predicate negatives")
 for key,value in raw.items():need(stable_read(q[key])==value,"all control inputs finally unchanged")
 for key,value in fraw.items():need(stable_read(q["fixtures"][key])==value,"all complete successful/failed fixture bytes finally unchanged")
 out=Path(q["output"]);need(not out.exists()and not out.is_symlink(),"fresh guard control output");out.mkdir()
 proof_raw=enc(dict(schema="r47.original32.actual-index-guard-complete-controls.v1",whole_inverse=iv,complete_old_block=old,complete_new_block=new,actual_success=baseline,actual_original13_failure=original_failure,old_canonical_result=old_failure,new_canonical_result=new_failure,all33_retained_negative_results=cases,full_fixture_rows=q["fixtures"],all_inputs_finally_unchanged=True))
 proof=put(out/"COMPLETE_GUARD_CONTROLS.json",proof_raw)
 packed=zlib.compress(proof_raw,9);d=zlib.decompressobj();decoded=d.decompress(packed,len(proof_raw)+1)
 need(decoded==proof_raw and d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b"","complete guard evidence lossless archive")
 compressed=put(out/"COMPLETE_GUARD_CONTROLS.json.zlib",packed)
 envelope=put(out/"COMPLETE_GUARD_CONTROLS.exact.zlib_base64.json",enc(dict(schema="r47.original32.actual-index-guard-exact-evidence.v1",compressed=compressed,decoded=proof,encoding="zlib+base64",data_base64=base64.b64encode(packed).decode(),full_SOURCE_admission=None)))
 report=dict(schema="r47.original32.actual-index-guard-control-report.v1",status="PASS_ORIGINAL_GUARDS_AND_EXACT_CONTROL13_FIX_ONLY",positive=2,old_failure_reproduced=1,original_control13_fixed=1,retained_negatives=33,complete_proof=proof,exact_envelope=envelope,old_binding=q["old_binding"],new_binding=q["new_binding"],original_predicates_deleted=0,original_need_text_unchanged=True,all_whole_original_code_inverse_verified=True,SOURCE_executed=False,original32_executed=False,full_SOURCE_admission=None)
 rr=put(out/"REPORT.json",enc(report));signal.alarm(0);print(json.dumps(dict(status=report["status"],report=rr,proof=proof,exact_envelope=envelope),sort_keys=True))
if __name__=="__main__":main()
