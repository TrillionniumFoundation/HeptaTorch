import argparse,hashlib,io,json,os,stat,subprocess,sys,types
from pathlib import Path
q={};F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"direct path")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"single regular file");ph={k:str(getattr(st,k))for k in F};b=f.read();need(ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F},"open stable")
 need(ph=={k:str(getattr(p.lstat(),k))for k in F}and len(b)==st.st_size,"path stable")
 return b,{**pin(b),"physical":ph}
def bind(p,expected=None):
 b,v=read(p)
 if expected is not None:need(v["sha256"]==expected if isinstance(expected,str)else pin(b)=={k:expected[k]for k in("bytes","sha256")},"bound input "+str(p))
 if str(p)in watch:need(watch[str(p)]==v,"bound identity stable")
 watch[str(p)]=v;return b
def members(p):
 out=[]
 for d,ds,fs in os.walk(p,followlinks=False):
  for n in ds:need(not(Path(d)/n).is_symlink(),"direct directory")
  out.extend(str((Path(d)/n).relative_to(p))for n in fs)
 return sorted(out)
ap=argparse.ArgumentParser(description="Apply exactly four whole HIA functions to the qualified 46ec source60.")
for name in("parent","client14","output"):ap.add_argument("--"+name,type=Path,required=True)
ap.add_argument("--inputs-sha256",required=True);a=ap.parse_args()
S=Path(__file__).absolute().parent;B=a.parent.absolute();J=a.client14.absolute();O=a.output.absolute()
need(not O.exists()and B not in O.parents and O not in B.parents,"fresh independent output")
I=json.loads(bind(S/"SOURCE_INPUTS.json",a.inputs_sha256));need(I["schema"]=="heptatorch.complex-plain-query.source-inputs.r44.v1","source schema")
for n,p in I["files"].items():need(not Path(n).is_absolute()and".."not in Path(n).parts,"relative input");bind(S/n,p)
BASE=json.loads(bind(S/"BASE.json"));E=json.loads(bind(S/"EXPECTED.json"));P=json.loads(bind(S/"PATCHES.json"))
need(members(B)==sorted(BASE["source60"])and len(BASE["source60"])==60,"exact parent60")
old={n:bind(B/n,e)for n,e in BASE["source60"].items()}
need(members(J)==sorted(BASE["client14"])and BASE["client14"]==E["client14"],"exact unchanged active14")
client={n:bind(J/n,e)for n,e in BASE["client14"].items()}
builder=types.ModuleType("fixed_builder");builder.__file__=str(B/"tools/current_runtime/build.py");exec(compile(old["tools/current_runtime/build.py"],builder.__file__,"exec"),builder.__dict__)
R="tools/current_runtime/source/runtime.hepta";M="tools/current_runtime/source/manifest.json"
m0=json.loads(old[M]);runtime0,rows0,summary0=builder.check_sources(m0,B/"tools/current_runtime/source",bind)
need(runtime0==old[R]and summary0["functions"]==4048 and len(rows0)==42 and builder.LIMITS==E["limits"],"whole parent source/DAG/14 limits")
beforedefs=builder.parse_source(runtime0)["definitions"];changed=dict(old);patches={}
for name,row in P["functions"].items():
 before=bind(S/row["before"]["path"],row["before"]);after=bind(S/row["after"]["path"],row["after"])
 need(beforedefs[name]==before and before.split(b"\n",1)[0]==after.split(b"\n",1)[0],"whole function and ABI")
 need(list(builder.parse_source(b"hia-asm.v1 hepta.hia.program.v8 declared_delta\n"+after)["definitions"])==[name],"one complete function")
 for path in(R,row["unit_path"]):
  need(changed[path].count(before)==1,"single whole definition");changed[path]=changed[path].replace(before,after)
 patches[name]={"before":pin(before),"after":pin(after),"owner":row["owner"],"unit_path":row["unit_path"]}
need(old[M]==bind(S/"manifest.before.json"),"whole original manifest")
changed[M]=bind(S/"manifest.after.json")
need({n:pin(b)for n,b in changed.items()}==E["source60"],"exact qualified whole60")
inverse=dict(changed)
for name,row in reversed(list(P["functions"].items())):
 before=bind(S/row["before"]["path"],row["before"]);after=bind(S/row["after"]["path"],row["after"])
 for path in(R,row["unit_path"]):
  need(inverse[path].count(after)==1,"single inverse whole function");inverse[path]=inverse[path].replace(after,before)
inverse[M]=bind(S/"manifest.before.json");need(inverse==old,"complete60 inverse")
afterdefs=builder.parse_source(changed[R])["definitions"]
need(list(beforedefs)==list(afterdefs)and {n for n in beforedefs if beforedefs[n]!=afterdefs[n]}==set(P["functions"])and len(P["functions"])==4,"only four bodies and complete order")
O.mkdir(parents=True,mode=0o700,exist_ok=False)
def put(n,b):
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole write");f.flush();os.fsync(f.fileno())
 need(read(p)[0]==b,"whole readback");return pin(b)
for n,b in changed.items():put("candidate/"+n,b)
for n,b in inverse.items():put("reverse-parent/"+n,b)
for n,b in client.items():put("client14/"+n,b)
runtime,rows,summary=builder.check_sources(json.loads(changed[M]),O/"candidate/tools/current_runtime/source",bind)
need(runtime==changed[R]and len(rows)==42 and summary["functions"]==4048 and builder.LIMITS==E["limits"],"complete qualified source checks")
owners0={name:row["name"]for row,raw,p in rows0 for name in p["definitions"]}
owners1={name:row["name"]for row,raw,p in rows for name in p["definitions"]};need(owners0==owners1,"all whole function owner positions")
for (e0,b0,p0),(e1,b1,p1)in zip(rows0,rows):
 need(e0["name"]==e1["name"]and list(p0["definitions"])==list(p1["definitions"])and p0["imports"]==p1["imports"]and p0["exports"]==p1["exports"],"all unit declarations and definition order")
calls=sum(sum(call.decode()in p["imports"]for call in builder.CALL.findall(raw))for _,raw,p in rows)
need(calls==E["external_calls"]==20487,"exact actual source call census")
need(members(O/"candidate")==sorted(E["source60"])and members(O/"client14")==sorted(E["client14"])and members(O/"reverse-parent")==sorted(BASE["source60"]),"all memberships")
for p,v in watch.items():need(read(p)[1]==v,"all whole input bytes and9fields stable")
proof={"schema":"heptatorch.complex-plain-query.four-function-source.r44.v1","status":"PASS_FOUR_WHOLE_FUNCTION_SOURCE","before":BASE["source60"],"after":E["source60"],"functions":4048,"units":42,"external_calls_before":20484,"external_calls_after":calls,"limits":E["limits"],"changed_functions":sorted(P["functions"]),"patches":patches,"complete60_inverse":True,"whole_function_inverse":True,"all_original_owner_positions_unchanged":True,"all_original_exports_unchanged":True,"all_original_imports_unchanged":True,"all_original_signatures_unchanged":True,"all4044_other_function_bodies_unchanged":True,"all14_active_client_modules_unchanged":True,"owner_moves":[],"native_executed":False,"full_pytorch_rewrite_complete":False}
put("SOURCE_PROOF.json",enc(proof));put("PUBLIC_INPUTS.json",enc(watch));print(json.dumps({"status":proof["status"],"functions":4048,"units":42,"external_calls":calls,"native_executed":False}),flush=True)
