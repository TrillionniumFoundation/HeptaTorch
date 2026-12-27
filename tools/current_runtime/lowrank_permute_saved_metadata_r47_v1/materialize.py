"""Reconstruct the low-rank permutation HIA candidate from its frozen parent."""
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
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True,type=pathlib.Path);ap.add_argument("--parent-package",type=pathlib.Path);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"invoke python3 -I -S -B")
 here=pathlib.Path(__file__).absolute().parent;parent=(a.parent_package or here.parent/"owned_cast_graph_saved_metadata_r47_v1").absolute();out=a.output.absolute()
 need(not out.exists()and out!=here and here not in out.parents and out!=parent and parent not in out.parents,"fresh separate output")
 lock=json.loads(read(here/"LOCK.json"));manifest_bytes=read(here/"PACKAGE_MANIFEST.json");need(pin(manifest_bytes)==lock["manifest"],"manifest lock");manifest=json.loads(manifest_bytes)
 physical={p.relative_to(here).as_posix()for p in here.rglob("*")if p.is_file()}
 need(physical==set(manifest["files"])|{"LOCK.json","PACKAGE_MANIFEST.json"},"exact package members")
 for n,e in manifest["files"].items():need(pin(read(here/rel(n)))==e,"package member "+n)
 spec=json.loads(read(here/"SOURCE_INDEX.json"));dependency=json.loads(read(here/"PARENT.json"))
 need(len(dependency["files"])==46,"complete frozen parent package")
 for n,e in dependency["files"].items():need(pin(read(parent/rel(n)))==e,"parent package "+n)
 need({p.relative_to(parent).as_posix()for p in parent.rglob("*")if p.is_file()}==set(dependency["files"]),"exact parent membership")
 out.mkdir(parents=True);module=types.ModuleType("frozen_owned_cast_graph_parent");module.__file__=str(parent/"materialize.py");sys.modules[module.__name__]=module
 exec(compile(read(parent/"materialize.py"),module.__file__,"exec"),module.__dict__);oldargv=sys.argv;log=io.StringIO()
 try:
  sys.argv=[module.__file__,"--output",str(out/"parent")]
  with contextlib.redirect_stdout(log):need(module.main()==0,"parent materialization")
 finally:sys.argv=oldargv
 dump(out/"PARENT_MATERIALIZATION.stdout.log",log.getvalue().encode())
 groups=(("source82","source82"),("client14","client14"),("canonical_client14","canonical-client14"));before={};after={}
 for group,directory in groups:
  need(len(spec[group])==(82 if group=="source82"else 14),"complete source and client populations")
  before[group]={n:read(out/"parent"/directory/rel(n))for n in spec[group]};after[group]=dict(before[group])
 source=after["source82"];prefix="tools/current_runtime/source/";rp=prefix+"runtime.hepta";mp=prefix+"manifest.json";bp="tools/current_runtime/build.py";owner=prefix+"units/scan3920v1_27.hepta";fn="native_f32_owned_graph_query_r46_v1"
 need(pin(source[bp])==dependency["builder"],"frozen original builder");builder=types.ModuleType("fixed_lowrank_permute_builder");builder.__file__=str(out/"parent"/"source82"/bp);sys.modules[builder.__name__]=builder;exec(compile(source[bp],builder.__file__,"exec"),builder.__dict__)
 old=builder.parse_source(source[rp]);b=read(here/"functions"/"before"/(fn+".hepta"));v=read(here/"functions"/"after"/(fn+".hepta"))
 need(old["definitions"][fn]==b,"parent whole function")
 for n in(rp,owner):
  need(source[n].count(b)==1,"unique whole function");source[n]=source[n].replace(b,v,1)
 new=builder.parse_source(source[rp]);oldunit=builder.parse_source(before["source82"][owner],unit=True);newunit=builder.parse_source(source[owner],unit=True)
 need(old["signatures"]==new["signatures"]and set(old["definitions"])==set(new["definitions"]),"whole runtime ABI")
 need({n for n in old["definitions"]if old["definitions"][n]!=new["definitions"][n]}=={fn},"exact changed function")
 for k in("signatures","exports","imports"):need(oldunit[k]==newunit[k],"unchanged owner "+k)
 for n in(rp,owner):
  need(source[n].count(v)==1 and source[n].replace(v,b,1)==before["source82"][n],"whole source inverse")
 m=json.loads(source[mp]);m["name"]+="_lowrank_permute_saved_axes_r47_v1";m["runtime"].update(sha256=pin(source[rp])["sha256"],**{k:new[k]for k in("functions","blocks","instructions")})
 for row in m["units"]:row["sha256"]=pin(source[prefix+row["path"]])["sha256"]
 source[mp]=encode(m);cp=json.loads(read(here/"CLIENT_FRAGMENTS.json"));cn=cp["relative_path"];cb=after["client14"][cn];need(pin(cb)==cp["before"],"whole old client");ca=cb
 need(len(cp["fragments"])==3,"three client transport fragments")
 for f in cp["fragments"]:
  x=f["before"].encode();y=f["after"].encode();need(ca.count(x)==1,"unique client fragment");ca=ca.replace(x,y,1)
 need(pin(ca)==cp["after"],"whole new client");inverse=ca
 for f in reversed(cp["fragments"]):
  x=f["after"].encode();y=f["before"].encode();need(inverse.count(x)==1,"unique client inverse");inverse=inverse.replace(x,y,1)
 need(inverse==cb,"complete client inverse");after["client14"][cn]=ca
 for group,directory in groups:
  for n,body in after[group].items():
   need(pin(body)==ident(spec[group][n]),"full candidate member "+group+"/"+n)
   if group!="source82":ast.parse(body,n)
   if group=="source82"and n not in(rp,mp,owner):need(body==before[group][n],"other source")
   if group!="source82"and(group!="client14"or n!=cn):need(body==before[group][n],"other27 clients")
   dump(out/"candidate"/directory/rel(n),body)
 root=out/"candidate"/"source82"/prefix
 def bind(path,digest):
  body=read(path);need(pin(body)["sha256"]==digest,"typed source bind");return body
 raw,units,checked=builder.check_sources(m,root,bind)
 need(builder.LIMITS==spec["limits"]and len(builder.LIMITS)==14 and len(units)==64,"original64 and fourteen limits")
 for k in("functions","blocks","instructions"):need(checked[k]==spec[k],"runtime count "+k)
 external=sum(sum(x.decode()not in u["definitions"]for x in re.findall(rb'"function"\s*:\s*"([^"]+)"',body))for _,body,u in units)
 need(external==spec["external_calls"],"all original external calls")
 state=json.loads(read(here/"QUALIFICATION.json"));R=json.loads(read(here/"evidence/COLD_REPORT.json"));J=json.loads(read(here/"evidence/ORIGINAL65.json"))
 def actual(directory,expected,job):
  sx={n:read(here/"evidence"/directory/n)for n in("exit.json","exit.witness.json","request.json","stdin.bin","stdout.log","stderr.log")};ex=json.loads(sx["exit.json"]);w=json.loads(sx["exit.witness.json"]);request=json.loads(sx["request.json"])
  for x in(ex,w,request):need(x["job_id"]==job["job_id"]and x["launch_nonce"]==job["nonce"],"actual job nonce")
  need(ex["exit_code"]==expected and ex["output_complete"]and ex["output_durable"]and not ex["timed_out"]and not ex["cancelled"]and sx["stderr.log"]==b""and w["exit_sha256"]==pin(sx["exit.json"])["sha256"],"complete original terminal state")
  return sx,request
 sx,request=actual("cold",0,state["cold_job"]);need(request["args"]==["-I","-S","-B","-c",read(here/"evidence/COLD_CONTROLLER.py").decode()]and request["timeout_seconds"]==600 and request["memory_max_bytes"]==4294967296 and request["env"]=={},"original cold controls")
 need(sx["stdin.bin"]==read(here/"evidence/COLD_REQUEST.json"),"whole cold stdin")
 lines=sx["stdout.log"].decode().splitlines();need(len(lines)==2,"both original cold stdout records");first,last=map(json.loads,lines)
 need(first["status"]=="PASS_NATIVE_BUILD_ONLY"and first["native_sha256"]==state["native"]["sha256"]and last["native"]==state["native"]and last["report"]==state["cold_report"],"actual cold outputs")
 need(J["status"]=="PASS_NATIVE_BUILD_ONLY"and J["all_inputs_unchanged"]and J["objects_reused"]is False and len(J["processes"])==65 and len(J["units"])==64 and J["limits"]==builder.LIMITS,"recorded original64 build")
 need(all(x["started"]and x["exit_code"]==0 and x["stdout_EOF"]and x["stderr_EOF"]and x["stderr_bytes"]==0 for x in J["processes"]),"all original65 complete0")
 for row,process in zip(J["units"],J["processes"][:64]):
  body=read(root/"units"/(row["name"]+".hepta"));need(row["name"]==process["name"]and pin(body)=={"bytes":process["input_bytes"],"sha256":process["input_sha256"]}and row["source_sha256"]==pin(body)["sha256"],"actual compiled unit identity")
 need(R["native"]==state["native"]and J["native_sha256"]==R["native"]["sha256"]and J["native_bytes"]==R["native"]["bytes"]and R["changed_objects"]==["scan3920v1_27"]and R["unchanged_objects"]==63,"recorded native and object identities")
 sx,mq=actual("matching3043",1,state["matching_job"]);need(mq["timeout_seconds"]==1200 and mq["memory_max_bytes"]==4294967296,"original3043 budget")
 need(mq["args"]==["-I","-S","-B",state["matching_controller"]["path"]]and pin(read(here/"evidence/MATCHING3043_CONTROLLER.py"))==ident(state["matching_controller"]),"original matching controller")
 mr=json.loads(sx["stdout.log"].decode().splitlines()[-1]);need(mr["counts"]==state["matching_counts"]and mr["report"]==state["matching_report"]and mr["counts"]["cases"]==3043,"actual unfiltered3043 counts")
 for group,directory in groups:
  for n,body in after[group].items():need(read(out/"candidate"/directory/rel(n))==body,"final whole output")
 result={"status":"PASS_LOW_RANK_PERMUTE_SOURCE_MATERIALIZATION_AND_RECORDED_COLD_METADATA","counts":{k:spec[k]for k in("functions","blocks","instructions","external_calls")},"source_files":82,"client_files":28,"changed_functions":[fn],"recorded_native":state["native"],"original_limits":builder.LIMITS,"recorded_original3043":state["matching_counts"],"compiler_executed":False,"native_executed":False,"Torch_executed":False,"full_SOURCE_admission":None,"full_PyTorch_qualification":None}
 dump(out/"MATERIALIZATION_REPORT.json",encode(result));print(json.dumps(result,sort_keys=True),flush=True);return 0
if __name__=="__main__":raise SystemExit(main())
