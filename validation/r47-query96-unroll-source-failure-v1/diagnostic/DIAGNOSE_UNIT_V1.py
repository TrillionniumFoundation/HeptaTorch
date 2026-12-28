"""Read the exact failed four-part unit assertion without executing SOURCE or native."""
import hashlib,json,os,resource,signal,sys,time,types
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 start=time.monotonic();resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(30)
 D=Path("/home/qq/HeptaTorch-work/r47-query96-unroll-source-numeric-v1");out=D/"physical-diagnostic-v1";out.mkdir();inputs={}
 def read(p,e):
  b=Path(p).read_bytes();assert pin(b)==e,(str(p),pin(b),e);inputs[str(p)]=b;return b
 bp=D/"proposal-v1/candidate/source82/tools/current_runtime/build.py";b=read(bp,dict(bytes=18797,sha256="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"))
 M=types.ModuleType("_original_builder");M.__file__=str(bp);sys.modules[M.__name__]=M;exec(compile(b,str(bp),"exec"),M.__dict__)
 S=json.loads(read(D/"controls-v1/unroll/SPEC.json",dict(bytes=8275,sha256="a2caf5b920875b30ff04c19d4ad9872a48d550899459a743f8f61ea2b469127e")));name=S["function"]
 old=read(S["parent_unit"]["path"],{k:S["parent_unit"][k]for k in("bytes","sha256")});new=read(D/"proposal-v1/candidate/source82/tools/current_runtime/source/units/scan3920v1_27.hepta",dict(bytes=697083,sha256="170b9224074b30dbbc5be323f6d50562e28cd11781ef3a1c80b593515681c4ee"))
 a=M.parse_source(old,unit=True);p=M.parse_source(new,unit=True);body=S["functions"][name]["after"]["whole_utf8"].encode()
 def stats(z):return dict(signatures=len(z["signatures"]),imports=len(z["imports"]),definitions=len(z["definitions"]),blocks=z["blocks"],instructions=z["instructions"],body=pin(z["definitions"][name]))
 R=dict(schema="r47.query96.unroll.failed-physical-predicate-diagnostic.v1",status="PASS_READONLY_EXACT_FAILED_PREDICATE_DIAGNOSTIC",before=stats(a),after=stats(p),expected=dict(signatures=256,blocks=1626,instructions=8086,body=pin(body)),individual_predicates=dict(signatures=len(p["signatures"])==256,blocks=p["blocks"]==1626,instructions=p["instructions"]==8086,whole_body=p["definitions"][name]==body),complete_original_resource_relation=S["resource_relation"],declarations_unchanged=a["signatures"]==p["signatures"],inputs={path:pin(v)for path,v in inputs.items()},SOURCE_executed=False,compiler_executed=False,native_executed=False)
 for path,v in inputs.items():assert Path(path).read_bytes()==v
 R["inputs_unchanged"]=True
 def write(n,v):
  raw=enc(v);path=out/n
  with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
  assert path.read_bytes()==raw
  return dict(path=str(path),**pin(raw))
 rp=write("REPORT.json",R)
 A=dict(schema="r47.bounded-readonly-diagnostic.actual.v1",command=sys.orig_argv,controller=dict(path=str(Path(__file__).absolute()),**pin(Path(__file__).read_bytes())),elapsed_seconds=time.monotonic()-start,exit_code=0,budget=dict(cpu_seconds=15,address_space_bytes=536870912,wall_alarm_seconds=30,cgroup_claimed=False),report=rp,SOURCE_executed=False,compiler_executed=False,native_executed=False)
 ap=write("ACTUAL.json",A);signal.alarm(0)
 print(json.dumps(dict(status=R["status"],report=rp,actual=ap,individual_predicates=R["individual_predicates"],before=R["before"],after=R["after"]),sort_keys=True),flush=True)
if __name__=="__main__":main()
