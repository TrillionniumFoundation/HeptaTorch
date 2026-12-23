import hashlib,io,json,os,stat,sys,traceback
from pathlib import Path
w=json.load(sys.stdin);F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def read(p):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents));b=p.read_bytes();ph={k:str(getattr(s,k))for k in F};assert ph=={k:str(getattr(p.lstat(),k))for k in F};v={"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"physical":ph}
 if str(p)in watch:assert watch[str(p)]==v
 watch[str(p)]=v;return b,v
def members(root):
 result=[]
 for directory,dirs,files in os.walk(root,followlinks=False):
  assert not any((Path(directory)/n).is_symlink()for n in dirs)
  result.extend(str((Path(directory)/n).relative_to(root))for n in files)
 return sorted(result)
O=Path(w["guard_output"]);O.mkdir(parents=True,exist_ok=False)
def put(n,v):
 b=enc(v);p=O/n
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return {"path":str(p),"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
put("request.json",w)
snapraw,snappin=read(w["snapshot"]["path"]);assert{k:snappin[k]for k in("bytes","sha256")}=={k:w["snapshot"][k]for k in("bytes","sha256")}
snapshot=json.loads(snapraw);assert snapshot["status"]=="PASS60_SNAPSHOT";C=Path(w["candidate"]);assert str(C)==snapshot["candidate"];expected=snapshot["files"];assert len(expected)==60 and members(C)==sorted(expected)
proofraw,proofpin=read(snapshot["proof"]["path"]);assert{k:proofpin[k]for k in("bytes","sha256")}=={k:snapshot["proof"][k]for k in("bytes","sha256")}
proof=json.loads(proofraw);assert proof["status"]=="PASS_SOURCE_ONLY"and proof["functions"]==3966 and proof["units"]==42 and proof["external_after"]==32303 and proof["all_existing_owner_positions_unchanged"]and proof["all_prior_934_capacity_owner_moves_retained"]and proof["prior_scalar_owner_move_retained"]and set(proof["functions_changed"])=={"r41_selfmul_forward","r41_selfmul_fill","r41_selfmul_valid"}and proof["full60_forward_inverse"]["after"]==expected and proof["full60_forward_inverse"]["all_13_client_modules_unchanged"]
for name,value in expected.items():
 _,actual=read(C/name);assert{k:actual[k]for k in("bytes","sha256")}==value and actual==snapshot["physical"][str(C/name)]
client=C/"client/heptatorch";assert len(list(client.iterdir()))==13
_,image=read(w["image"]["path"]);assert{k:image[k]for k in("bytes","sha256")}=={k:w["image"][k]for k in("bytes","sha256")}
put("inputs-before.json",watch);request=w["request"];controller=request[w["controller_key"]];sys.stdin=io.StringIO(json.dumps(request));error=None;code=0
try:exec(compile(controller,str(O/"phase-controller.py"),"exec"),{"__name__":"__main__"})
except SystemExit as e:code=0 if e.code is None else e.code if isinstance(e.code,int)else 1;error=None if code==0 else{"type":"SystemExit","code":code}
except BaseException as e:code=1;error={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()}
assert members(C)==sorted(expected)and len(list(client.iterdir()))==13
for path in list(watch):read(path)
put("inputs-after.json",watch)
report_path=Path(w["report_path"]);report_raw=None;report=None
if report_path.exists():report_raw,report_state=read(report_path);report=json.loads(report_raw)
passing=code==0 and report is not None and isinstance(report.get("status"),str)and report["status"].startswith("PASS")
result={"schema":"heptatorch.gradfill.final-regression-source-guard.r41.v1","status":"PASS_PHASE_AND_FULL60_CLIENT13_STABLE"if passing else"FAIL_PHASE_PRESERVED_SOURCE_STABLE","phase":w["phase"],"inner_exit_code":code,"error":error,"report":None if report is None else{"path":str(report_path),"bytes":len(report_raw),"sha256":hashlib.sha256(report_raw).hexdigest(),"status":report["status"]},"all60_source_membership_unchanged":True,"all13_client_modules_unchanged":True,"all_inputs_and_nine_fields_unchanged":True}
rp=put("GUARD.json",result);print(json.dumps({"guard":rp,"status":result["status"],"phase":w["phase"],"report":result["report"],"inner_exit_code":code,"error":error}),flush=True);raise SystemExit(0 if passing else code or 2)
