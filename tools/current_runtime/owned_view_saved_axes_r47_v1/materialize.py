"""Reconstruct saved-axis HIA sources and verify frozen records."""
import argparse,ast,contextlib,hashlib,io,json,os,pathlib,stat,sys,types,re
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def read(p):
 p=pathlib.Path(p);need(not any(x.is_symlink()for x in(p,*p.parents)),"symbolic link")
 with p.open("rb")as f:
  s=os.fstat(f.fileno());need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"regular single-link file");b=f.read();t=os.fstat(f.fileno())
 need(all(getattr(s,k)==getattr(t,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable input")
 return b
def rel(n):
 p=pathlib.PurePosixPath(n);need(str(p)==n and not p.is_absolute()and ".."not in p.parts,"relative member");return p
def dump(p,b):
 need(not any(x.is_symlink()for x in(p,*p.parents)),"output symlink");p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"output readback")
def encode(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("--output",required=True,type=pathlib.Path)
 ap.add_argument("--parent-package",type=pathlib.Path)
 ap.add_argument("--lowrank-parent",type=pathlib.Path)
 ap.add_argument("--cast-graph-parent",type=pathlib.Path)
 a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"invoke python3 -I -S -B")
 here=pathlib.Path(__file__).absolute().parent
 parent=(a.parent_package or here.parent/"byte_import_integer_grad_errors_r47_v1").absolute()
 out=a.output.absolute()
 need(not out.exists()and out!=here and here not in out.parents and out!=parent and parent not in out.parents,"fresh separate output")
 lock=json.loads(read(here/"LOCK.json"));manifest_bytes=read(here/"PACKAGE_MANIFEST.json")
 need(pin(manifest_bytes)==lock["manifest"],"manifest lock");package=json.loads(manifest_bytes)
 physical={p.relative_to(here).as_posix()for p in here.rglob("*")if p.is_file()}
 need(physical==set(package["files"])|{"LOCK.json","PACKAGE_MANIFEST.json"},"exact package members")
 for name,e in package["files"].items():need(pin(read(here/rel(name)))==e,"package member "+name)
 dependency=json.loads(read(here/"PARENT.json"))
 need(len(dependency["files"])==30,"complete frozen byte-import parent")
 need({p.relative_to(parent).as_posix()for p in parent.rglob("*")if p.is_file()}==set(dependency["files"]),"exact parent package")
 for name,e in dependency["files"].items():need(pin(read(parent/rel(name)))==e,"parent member "+name)
 def module(name,path):
  m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
  exec(compile(read(path),m.__file__,"exec"),m.__dict__);return m
 out.mkdir(parents=True)
 pm=module("frozen_byte_import_error_parent",parent/"materialize.py")
 oldargv=sys.argv;log=io.StringIO()
 try:
  sys.argv=[pm.__file__,"--output",str(out/"parent")]
  if a.lowrank_parent:sys.argv+=["--parent-package",str(a.lowrank_parent.absolute())]
  if a.cast_graph_parent:sys.argv+=["--cast-graph-parent",str(a.cast_graph_parent.absolute())]
  with contextlib.redirect_stdout(log):need(pm.main()==0,"parent materialization")
 finally:sys.argv=oldargv
 dump(out/"PARENT_MATERIALIZATION.stdout.log",log.getvalue().encode())
 spec=json.loads(read(here/"SOURCE_ENDPOINTS.json"))
 groups=(("source82","source82"),("client14","client14"),("canonical_client14","canonical-client14"))
 before={}
 for group,directory in groups:
  need(len(spec["before"][group])==len(spec["after"][group])==(82 if group=="source82"else 14),"complete member population")
  need(set(spec["before"][group])==set(spec["after"][group]),"same member names")
  before[group]={}
  for name,e in spec["before"][group].items():
   b=read(out/"parent"/"candidate"/directory/rel(name))
   need(pin(b)==ident(e),"complete parent endpoint "+group+"/"+name);before[group][name]=b
 prefix="tools/current_runtime/source/";rp=prefix+"runtime.hepta";mp=prefix+"manifest.json";bp="tools/current_runtime/build.py"
 builder=module("frozen_saved_axes_builder",out/"parent"/"candidate"/"source82"/bp)
 need(builder.LIMITS==spec["limits"]and len(builder.LIMITS)==14,"original limits")
 cse=module("frozen_owner01_const_reuse",here/"source/CSE_TRANSFORM.py")
 saved=module("frozen_saved_axes_storage",here/"source/SAVED_AXES_TRANSFORM.py")
 cs=json.loads(read(here/"source/CSE_SPEC.json"));ss=json.loads(read(here/"source/SAVED_AXES_SPEC.json"))
 need(len(cs["functions"])==37 and sum(v["removed_constants"]for v in cs["functions"].values())==119,"exact owner01 constant reuse")
 need(len(ss["functions"])==8 and ss["helper"]["name"]=="rankn_saved_axes_hold_pointer_r47_v1","exact saved-axis storage changes")
 base=before["source82"];capacity=cse.apply(base,cs,builder)
 need(cse.apply(capacity,cs,builder,inverse=True)==base,"all82 constant reuse inverse")
 storage=saved.apply(capacity,ss,builder)
 need(saved.apply(storage,ss,builder,inverse=True)==capacity,"all82 storage inverse")
 opposite=cse.apply(saved.apply(base,ss,builder),cs,builder)
 need(opposite==storage,"complete both-order composition")
 source=dict(storage)
 old=read(here/"source/QUERY.before.hepta");new=read(here/"source/QUERY.after.hepta")
 owner=prefix+"units/scan3920v1_27.hepta";fn="native_f32_owned_graph_query_r46_v1"
 for name in(rp,owner):
  need(source[name].count(old)==1,"one complete query preimage");source[name]=source[name].replace(old,new,1)
 declarations=json.loads(read(here/"source/QUERY_IMPORTS.json"))
 need(set(declarations)=={owner}and len(declarations[owner])==1,"one required helper import")
 imports="".join(declarations[owner]).encode();where=source[owner].index(b"\nfn ")+1
 source[owner]=source[owner][:where]+imports+source[owner][where:]
 undo=dict(source);need(undo[owner].count(imports)==1,"unique added import");undo[owner]=undo[owner].replace(imports,b"",1)
 for name in(rp,owner):
  need(undo[name].count(new)==1,"one query inverse");undo[name]=undo[name].replace(new,old,1)
 need(undo==storage,"complete query source82 inverse")
 parsed=builder.parse_source(source[rp]);oldparsed=builder.parse_source(base[rp])
 changed=set(cs["functions"])|set(ss["functions"])|{fn}
 need({name for name in oldparsed["definitions"]if oldparsed["definitions"][name]!=parsed["definitions"][name]}==changed,"exact changed complete bodies")
 need(set(parsed["definitions"])-set(oldparsed["definitions"])=={ss["helper"]["name"]},"one new helper")
 for name in oldparsed["signatures"]:need(parsed["signatures"][name]==oldparsed["signatures"][name],"existing ABI")
 m=json.loads(source[mp]);m["name"]+="_owned_saved_axes_query_r47_v1"
 m["runtime"].update(sha256=pin(source[rp])["sha256"],**{k:parsed[k]for k in("functions","blocks","instructions")})
 for row in m["units"]:row["sha256"]=pin(source[prefix+row["path"]])["sha256"]
 source[mp]=encode(m)
 after={"source82":source,"client14":dict(before["client14"]),"canonical_client14":dict(before["canonical_client14"])}
 cp=json.loads(read(here/"CLIENT_FRAGMENTS.json"));name=cp["relative_path"];cb=before["client14"][name]
 need(name=="heptatorch/_tensor.py"and pin(cb)==cp["before"]and len(cp["fragments"])==2,"exact two getter adapter edits")
 ca=cb
 for f in cp["fragments"]:
  x=f["before"].encode();y=f["after"].encode()
  need(ca.count(x)==1,"unique client preimage");ca=ca.replace(x,y,1)
 need(pin(ca)==cp["after"],"whole matching client endpoint");reverse=ca
 for f in reversed(cp["fragments"]):
  x=f["after"].encode();y=f["before"].encode()
  need(reverse.count(x)==1,"unique client inverse");reverse=reverse.replace(x,y,1)
 need(reverse==cb,"entire client inverse");after["client14"][name]=ca
 for group,directory in groups:
  for n,b in after[group].items():
   need(pin(b)==ident(spec["after"][group][n]),"complete candidate endpoint "+group+"/"+n)
   if group!="source82":ast.parse(b,n)
   if group!="source82"and(group!="client14"or n!=name):need(b==before[group][n],"all other27 clients")
   dump(out/"candidate"/directory/rel(n),b)
 root=out/"candidate"/"source82"/prefix
 def bind(p,digest):
  b=read(p);need(pin(b)["sha256"]==digest,"typed source bind");return b
 raw,units,checked=builder.check_sources(m,root,bind)
 need(checked["units_planned"]==len(units)==64,"original64")
 for k in("functions","blocks","instructions"):need(checked[k]==spec["counts"][k],"aggregate "+k)
 external=sum(sum(x.decode()not in u["definitions"]for x in re.findall(rb'"function"\s*:\s*"([^"]+)"',b))for _,b,u in units)
 need(external==spec["counts"]["external_calls"],"all external calls")
 state=json.loads(read(here/"QUALIFICATION.json"))
 R=json.loads(read(here/"evidence/COLD_REPORT.json"));J=json.loads(read(here/"evidence/ORIGINAL65.json"))
 def actual(directory,expected,job):
  sx={n:read(here/"evidence"/directory/n)for n in("exit.json","exit.witness.json","request.json","stdin.bin","stdout.log","stderr.log")}
  ex=json.loads(sx["exit.json"]);w=json.loads(sx["exit.witness.json"]);request=json.loads(sx["request.json"])
  for x in(ex,w,request):need(x["job_id"]==job["job_id"]and x["launch_nonce"]==job["nonce"],"actual job/nonce")
  need(ex["exit_code"]==expected and ex["output_complete"]and ex["output_durable"]and not ex["timed_out"]and not ex["cancelled"]and not sx["stderr.log"],"actual complete terminal")
  need(w["exit_sha256"]==pin(sx["exit.json"])["sha256"],"actual exit witness")
  return sx,request
 sx,request=actual("cold",0,state["cold_job"])
 need(request["timeout_seconds"]==600 and request["memory_max_bytes"]==4294967296 and request["env"]=={},"original cold resources")
 need(request["args"]==state["cold_launch"]["args"],"fixed cold argv")
 cold_code=read(here/"evidence/COLD_CONTROLLER.py")
 need(pin(cold_code)==ident(state["cold_controller"]),"whole recorded cold controller")
 if request["args"][:4]==["-I","-S","-B","-c"]:need(request["args"][4].encode()==cold_code,"actual inline cold code")
 else:need(request["args"]==["-I","-S","-B",state["cold_controller"]["path"]],"actual cold script")
 need(sx["stdin.bin"]==read(here/"evidence/COLD_REQUEST.json"),"complete actual cold stdin")
 lines=sx["stdout.log"].decode().splitlines();need(len(lines)==2,"both complete cold stdout objects")
 first,last=map(json.loads,lines)
 need(first["status"]=="PASS_NATIVE_BUILD_ONLY"and first["native_sha256"]==state["native"]["sha256"],"actual original build output")
 need(last["native"]==state["native"]and last["report"]==state["cold_report"],"actual final cold output")
 need(R["native"]==state["native"]and J["native_sha256"]==state["native"]["sha256"]and J["native_bytes"]==state["native"]["bytes"],"one recorded native")
 need(J["status"]=="PASS_NATIVE_BUILD_ONLY"and J["all_inputs_unchanged"]and J["objects_reused"]is False,"recorded original cold build")
 need(len(J["processes"])==65 and len(J["units"])==64 and J["limits"]==builder.LIMITS,"original65 and bounds")
 need(all(x["started"]and x["exit_code"]==0 and x["stdout_EOF"]and x["stderr_EOF"]and x["stderr_bytes"]==0 and not x.get("timed_out",False)for x in J["processes"]),"all65 complete success")
 for row,process in zip(J["units"],J["processes"][:64]):
  b=read(root/"units"/(row["name"]+".hepta"))
  need(row["name"]==process["name"]and pin(b)=={"bytes":process["input_bytes"],"sha256":process["input_sha256"]}and row["source_sha256"]==pin(b)["sha256"],"compiled exact unit")
 need(R["changed_objects"]==state["changed_objects"]and R["unchanged_objects"]==59 and len(state["changed_objects"])==5,"five changed original objects")
 need(first["source_sha256"]==pin(source[rp])["sha256"]and first["functions"]==spec["counts"]["functions"]and first["units_planned"]==64,"recorded aggregate identity")
 need(J["complete_core_bodies_matched"]==spec["counts"]["functions"],"recorded complete body agreement")
 need(state["matching_exit_code"]in(0,1),"actual comparison outcome")
 sx,mq=actual("matching3043",state["matching_exit_code"],state["matching_job"])
 need(mq["timeout_seconds"]==1200 and mq["memory_max_bytes"]==4294967296 and mq["env"]=={"PYTHONHASHSEED":"0"},"original3043 resources")
 need(mq["args"]==["-I","-S","-B",state["matching_controller"]["path"]],"recorded3043 argv")
 need(pin(read(here/"evidence/MATCHING3043_CONTROLLER.py"))==ident(state["matching_controller"]),"complete3043 controller")
 last=json.loads(sx["stdout.log"].decode().splitlines()[-1])
 need(last["counts"]==state["matching_counts"]and last["report"]==state["matching_report"],"actual3043 output")
 need(last["counts"]["observed"]==last["counts"]["cases"]==3043,"complete unchanged population")
 need((state["matching_exit_code"]==0)==(last["counts"]["mismatched"]==0),"comparison outcome preserved")
 sx,eq=actual("frozen58",1,state["frozen58_job"])
 need(eq["timeout_seconds"]==300 and eq["memory_max_bytes"]==4294967296 and eq["env"]=={"PYTHONHASHSEED":"0"},"original frozen58 resources")
 need(eq["args"]==["-I","-S","-B",state["frozen58_controller"]["path"]],"recorded58 argv")
 need(pin(read(here/"evidence/FROZEN58_CONTROLLER.py"))==ident(state["frozen58_controller"]),"complete58 controller")
 fr=json.loads(read(here/"evidence/FROZEN58_REPORT.json"));fl=json.loads(sx["stdout.log"].decode().splitlines()[-1])
 need(fr["native"]==state["native"]and fl["report"]==state["frozen58_report"],"same recorded58 native")
 need(fr["counts"]==fl["counts"]==state["frozen58_counts"]and fr["counts"]["cases"]==58,"complete frozen58 population")
 need(fr["status"]==fl["status"]==state["frozen58_product_status"]and fr["counts"]["mismatched"]==39,"original58 failure retained")
 for group,directory in groups:
  for name,b in after[group].items():need(read(out/"candidate"/directory/rel(name))==b,"whole final materialization")
 result={"status":"PASS_OWNED_SAVED_AXES_SOURCE_MATERIALIZATION_AND_RECORDED_COLD_METADATA",
  "counts":spec["counts"],"source_files":82,"client_files":28,
  "changed_existing_functions":len(changed),"new_helpers":[ss["helper"]["name"]],
  "source82_forward_inverse":True,"constant_reuse_and_storage_both_orders_equal":True,
  "recorded_native":state["native"],"recorded_original3043":state["matching_counts"],
  "original_limits":builder.LIMITS,"compiler_executed":False,"native_executed":False,
  "Torch_executed":False,"full_SOURCE_admission":None,"full_PyTorch_qualification":None}
 dump(out/"MATERIALIZATION_REPORT.json",encode(result))
 print(json.dumps(result,sort_keys=True),flush=True);return 0
if __name__=="__main__":raise SystemExit(main())
