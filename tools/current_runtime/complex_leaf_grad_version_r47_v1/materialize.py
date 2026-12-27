"""Reconstruct one complex-leaf gradient-version increment and verify frozen records."""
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
CASE_IDS=[2268,2270,2271,2273,2274,2276,2277,2279,2286,2288,2289,2291,2292,2294,2295,2297]
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("--output",required=True,type=pathlib.Path)
 ap.add_argument("--parent-package",type=pathlib.Path)
 ap.add_argument("--owned-axes-parent",type=pathlib.Path)
 ap.add_argument("--byte-import-parent",type=pathlib.Path)
 ap.add_argument("--lowrank-parent",type=pathlib.Path)
 ap.add_argument("--cast-graph-parent",type=pathlib.Path)
 a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"invoke python3 -I -S -B")
 here=pathlib.Path(__file__).absolute().parent
 parent=(a.parent_package or here.parent/"f64_strided_cast_self_root_r47_v1").absolute();out=a.output.absolute()
 need(not out.exists()and out!=here and here not in out.parents and out!=parent and parent not in out.parents,"fresh separate output")
 lock=json.loads(read(here/"LOCK.json"));mb=read(here/"PACKAGE_MANIFEST.json");need(pin(mb)==lock["manifest"],"manifest lock");pkg=json.loads(mb)
 need({p.relative_to(here).as_posix()for p in here.rglob("*")if p.is_file()}==set(pkg["files"])|{"LOCK.json","PACKAGE_MANIFEST.json"},"exact package members")
 for n,e in pkg["files"].items():need(pin(read(here/rel(n)))==e,"package member "+n)
 dep=json.loads(read(here/"PARENT.json"))
 need(len(dep["files"])==42 and {p.relative_to(parent).as_posix()for p in parent.rglob("*")if p.is_file()}==set(dep["files"]),"complete frozen F64 parent42")
 for n,e in dep["files"].items():need(pin(read(parent/rel(n)))==e,"parent member "+n)
 def module(name,path):
  m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(read(path),m.__file__,"exec"),m.__dict__);return m
 out.mkdir(parents=True);pm=module("frozen_f64_self_root_parent",parent/"materialize.py");argv=sys.argv;log=io.StringIO()
 try:
  sys.argv=[pm.__file__,"--output",str(out/"parent")]
  for value,flag in((a.owned_axes_parent,"--parent-package"),(a.byte_import_parent,"--byte-import-parent"),(a.lowrank_parent,"--lowrank-parent"),(a.cast_graph_parent,"--cast-graph-parent")):
   if value:sys.argv+=[flag,str(value.absolute())]
  with contextlib.redirect_stdout(log):need(pm.main()==0,"parent materialization")
 finally:sys.argv=argv
 dump(out/"PARENT_MATERIALIZATION.stdout.log",log.getvalue().encode())
 spec=json.loads(read(here/"SOURCE_ENDPOINTS.json"));groups=(("source82","source82"),("client14","client14"),("canonical_client14","canonical-client14"));before={}
 for g,d in groups:
  need(len(spec["before"][g])==len(spec["after"][g])==(82 if g=="source82"else 14)and set(spec["before"][g])==set(spec["after"][g]),"complete endpoint population")
  before[g]={}
  for n,e in spec["before"][g].items():
   b=read(out/"parent"/"candidate"/d/rel(n));need(pin(b)==e,"complete parent endpoint "+g+"/"+n);before[g][n]=b
 bp="tools/current_runtime/build.py";prefix="tools/current_runtime/source/";rp=prefix+"runtime.hepta";mp=prefix+"manifest.json";op=prefix+"units/complex_ad_high_r46_v1.hepta"
 builder=module("fixed_complex_leaf_version_builder",out/"parent"/"candidate"/"source82"/bp)
 transform=module("complex_leaf_version_transform",here/"source/TRANSFORM.py");verifier=module("complex_leaf_version_verifier",here/"source/INDEPENDENT_VERIFIER.py");apply=module("complex_leaf_version_overlay",here/"source/APPLY_FUNCTION_INCREMENT.py")
 need(builder.LIMITS==spec["limits"]and len(builder.LIMITS)==14,"original14 limits")
 root=out/"parent"/"candidate"/"source82"/prefix;source,proof=apply.apply(before["source82"],builder,transform,verifier,root,spec["limits"])
 need(apply.inverse(source,before["source82"],builder,transform,verifier,root,spec["limits"])==before["source82"],"whole82 inverse")
 bf=read(here/"source/FUNCTION_BEFORE.hepta");af=read(here/"source/FUNCTION_AFTER.hepta")
 old=builder.parse_source(before["source82"][rp]);new=builder.parse_source(source[rp])
 need(old["definitions"][transform.NAME]==bf and new["definitions"][transform.NAME]==af and transform.apply(bf)==af and transform.inverse(af)==bf,"complete function forward/inverse")
 savedproof=json.loads(read(here/"evidence/INDEPENDENT_STATIC_PROOF.json"))
 need(all(savedproof[k]==v for k,v in proof.items()),"independent typed predicate proof")
 need(len(savedproof["negative_controls"])==4 and all(v["rejected"]for v in savedproof["negative_controls"].values()),"four rejected complex version alterations")
 after={"source82":source,"client14":dict(before["client14"]),"canonical_client14":dict(before["canonical_client14"])}
 for g,d in groups:
  for n,b in after[g].items():
   need(pin(b)==spec["after"][g][n],"whole candidate endpoint "+g+"/"+n)
   if g!="source82":need(b==before[g][n],"all28 client bytes unchanged");ast.parse(b,n)
   dump(out/"candidate"/d/rel(n),b)
 root=out/"candidate"/"source82"/prefix
 def bind(p,digest):
  b=read(p);need(pin(b)["sha256"]==digest,"typed source bind");return b
 _,units,checked=builder.check_sources(json.loads(source[mp]),root,bind)
 need(len(units)==checked["units_planned"]==64,"all64 original units")
 for k in("functions","blocks","instructions"):need(checked[k]==spec["counts"][k],"complete aggregate "+k)
 external=sum(sum(x.decode()not in parsed["definitions"]for x in builder.CALL.findall(body))for ent,raw,parsed in units for body in parsed["definitions"].values())
 need(external==spec["counts"]["external_calls"],"all external calls")
 state=json.loads(read(here/"QUALIFICATION.json"))
 def authority(a,expected,code,timeout,memory,env,executable="/usr/bin/python3",cwd=None):
  keys={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"}
  need(set(a["six"])==set(a["whole_six_utf8"])==keys,"all original six files")
  sx={n:a["whole_six_utf8"][n].encode()for n in keys}
  for n,b in sx.items():need(pin(b)==ident(a["six"][n]),"whole raw authority "+n)
  req=json.loads(sx["request.json"]);ex=json.loads(sx["exit.json"]);w=json.loads(sx["exit.witness.json"]);s=a["api_status"]
  for x in(req,ex,w,s):need(x["job_id"]==a["job_id"]and x["launch_nonce"]==a["nonce"],"actual job/nonce")
  need(w["exit_sha256"]==pin(sx["exit.json"])["sha256"],"actual exit witness")
  for x in(ex,s):
   need(x["exit_code"]==expected and x["output_complete"]and x["output_durable"]and not x["cancelled"]and not x["timed_out"],"complete actual exit")
   need(not any(x["log_truncated"].values())and all(x["log_synced"].values())and all(v is None for v in x["log_errors"].values()),"complete untruncated streams")
   for n in("stdout","stderr"):need(x["log_bytes"][n]==dict(seen=len(sx[n+".log"]),stored=len(sx[n+".log"])),"complete log sizes")
  need(s["terminal_publication_confirmed"]and not sx["stderr.log"],"confirmed terminal")
  need(req["executable"]==executable and req["timeout_seconds"]==timeout and req["memory_max_bytes"]==memory and req["env"]==env and req["cwd"]==cwd,"recorded exact resources")
  need(req["nice"]==0 and req["cpu_quota_percent"]is None,"unchanged scheduler")
  need(pin(code)==ident(a["controller"]),"complete original controller")
  if req["args"][:4]==["-I","-S","-B","-c"]:need(req["args"]==["-I","-S","-B","-c",code.decode()],"whole original inline controller")
  else:need(req["args"]==["-I","-S","-B",a["controller"]["path"]],"original file controller")
  streams=a.get("api_streams",a.get("api_complete_streams"))
  for n in("stdout","stderr"):
   r=streams[n];need(r["offset"]==0 and r["eof"]and r["size"]==r["next_offset"]==len(sx[n+".log"]),"full API stream")
   need(r["text"].encode()==sx[n+".log"],"API stream text")
   if "bytes_hex"in r:need(bytes.fromhex(r["bytes_hex"])==sx[n+".log"],"API stream bytes")
  last=json.loads(sx["stdout.log"].decode().rstrip("\n").splitlines()[-1]);need(last==a["terminal"],"whole actual terminal JSON")
  return sx,req,last
 ca=json.loads(read(here/"evidence/COLD_ACTUAL.json"));cr=json.loads(read(here/"evidence/COLD_REPORT.json"));j=json.loads(read(here/"evidence/ORIGINAL65.json"))
 sx,cq,ct=authority(ca,0,read(here/"evidence/COLD_CONTROLLER.py"),600,4294967296,{})
 need(sx["stdin.bin"]==read(here/"evidence/COLD_REQUEST.json"),"whole cold input")
 first=json.loads(sx["stdout.log"].decode().splitlines()[0])
 need(first["status"]=="PASS_NATIVE_BUILD_ONLY"and first["source_sha256"]==pin(source[rp])["sha256"]and first["native_sha256"]==state["native"]["sha256"],"recorded build identity")
 need(ct["native"]==cr["native"]==state["native"]and ct["report"]==state["cold_report"],"one actual image")
 need(j["status"]=="PASS_NATIVE_BUILD_ONLY"and j["all_inputs_unchanged"]and j["objects_reused"]is False,"actual cold build")
 need(len(j["processes"])==65 and len(j["units"])==64 and j["limits"]==builder.LIMITS and j["complete_core_bodies_matched"]==4443,"original65/all14")
 need(j["native_sha256"]==state["native"]["sha256"]and j["native_bytes"]==state["native"]["bytes"]<=builder.LIMITS["image_bytes"],"bounded native image")
 need(cr["changed_objects"]==["complex_ad_high_r46_v1"]and cr["unchanged_objects"]==63,"exact changed object")
 for row,p in zip(j["units"],j["processes"][:64]):
  b=source[prefix+"units/"+row["name"]+".hepta"]
  need(row["name"]==p["name"]and pin(b)==dict(bytes=p["input_bytes"],sha256=p["input_sha256"])and row["source_sha256"]==pin(b)["sha256"],"each compiled exact unit")
 need(all(p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0 and not p.get("timed_out",False)for p in j["processes"]),"all65 successful complete children")
 sa=json.loads(read(here/"evidence/STATIC_ACTUAL.json"));sx,sq,st=authority(sa,0,read(here/"evidence/STATIC_CONTROLLER.py"),300,2147483648,{},cwd="/home/qq/HeptaTorch-work")
 need(st["index"]==state["source_index"]and st["native_executed"]is False,"actual static source identity")
 ar=json.loads(read(here/"evidence/FULL3043_AUTHORITIES.json"));dr=json.loads(read(here/"evidence/FULL3043_READBACK_REPORT.json"))
 for label in("parent","candidate"):
  sx,r,t=authority(ar[label],1,read(here/"evidence/MATCHING3043_CONTROLLER.py"),1200,4294967296,{"PYTHONHASHSEED":"0"},state["native_execution"]["executable"],state["native_execution"]["cwd"])
  need(t["counts"]==dr["results"][label]["counts"]and t["report"]==dr["results"][label]["report"],"whole population actual output")
  need(t["counts"]["cases"]==t["counts"]["observed"]==3043 and t["counts"]["mismatched"]>0,"original failing comparison retained")
 need(dr["results"]["candidate"]["counts"]==state["matching_counts"]and dr["results"]["parent"]["counts"]==state["parent_counts"],"complete population delta")
 need(dr["changed_case_ids"]==dr["newly_matched"]==(CASE_IDS)and not dr["regressions"]and dr["unchanged_observations"]==3027,"only the original sixteen added matches")
 for r in dr["results"].values():
  need(r["all48_native_processes_exit0"]and r["whole_wire_and_owner_replay"]and r["original_strict_diff_all3043_recomputed"]and r["all_eight_tables"],"complete recorded original collection")
  need(len(r["batches"])==24 and sum(b["frames"]for b in r["batches"])==r["complete_original_frames"]and sum(b["owner_reads"]for b in r["batches"])==r["complete_owner_reads"]==12783,"all original batch counts")
 delta=json.loads(read(here/"evidence/COMPLETE_SIXTEEN_CASE_DELTA.json"));tree=ast.parse(read(here/"evidence/STRICT_SCALAR_PROTOCOL_COMPARE.py"))
 funcs=[x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name=="diff"];need(len(funcs)==1,"original strict diff");ns={};exec(compile(ast.Module(body=funcs,type_ignores=[]),"original_strict_diff","exec"),ns);diff=ns["diff"]
 need(delta["changed_case_ids"]==delta["newly_full_field_matched"]==(CASE_IDS)and delta["unchanged_observations"]==3027 and not delta["full_field_regressions"],"complete sixteen-case delta")
 need([x["case"]["id"]for x in delta["complete_changed_records"]]==(CASE_IDS),"original case identifiers")
 for x in delta["complete_changed_records"]:
  need(diff(x["expected"],x["before"])==x["before_fields"]and len(x["before_fields"])==6,"all original before differences")
  need(diff(x["expected"],x["after"])==x["after_fields"]==[],"new complete observation matches")
  need(diff(x["before"],x["after"])==x["whole_observation_delta"],"entire observation delta")
 fa=json.loads(read(here/"evidence/FOCUSED_AUTHORITIES.json"));fr=json.loads(read(here/"evidence/FOCUSED_REPORT.json"))
 for name,code in(("matching",0),("canonical",0)):
  ex=state["focused_execution"][name];sx,r,t=authority(fa[name],code,read(here/"evidence/FOCUSED_CONTROLLER.py"),ex["timeout_seconds"],ex["memory_max_bytes"],ex["env"],state["native_execution"]["executable"],state["native_execution"]["cwd"])
  need(t["counts"]==fr["results"][name]["counts"]and t["counts"]["cases"]==16,"focused original observations")
 need(fr["selected_ids"]==CASE_IDS and fr["original_population"]==3043,"original focused selection")
 need(fr["total_original_frames"]==6716 and fr["total_owner_reads"]==324,"whole original focused wire and Owner population")
 obs_raw=read(here/"evidence/FOCUSED_OBSERVATIONS.json");obs=json.loads(obs_raw)
 need([x["case_id"]for x in obs]==CASE_IDS,"whole sixteen observations")
 expected={x["case"]["id"]:x["expected"]for x in delta["complete_changed_records"]}
 for x in obs:need(diff(expected[x["case_id"]],x)==[],"focused full-field original comparison")
 for name in("matching","canonical"):
  f=fr["results"][name]
  need(f["counts"]["matched"]==16 and f["counts"]["mismatched"]==f["counts"]["fields"]==0 and f["whole_wire_and_owner_replay"]and f["all_eight_tables"]and f["all48_backwards_per_client_success"]and f["first_and_accumulated_gradient_versions"]==[1,2,3],"complete finite scalar qualification")
  need(ident(f["observations"])==pin(obs_raw),"same complete original observations on both clients")
 co=json.loads(read(here/"evidence/FULL3043_COLLECTOR_ACTUAL.json"));ex=state["collector_execution"];sx,r,t=authority(co,0,read(here/"evidence/FULL3043_COLLECTOR.py"),ex["timeout_seconds"],ex["memory_max_bytes"],ex["env"],ex["executable"],ex["cwd"])
 need(t["after"]==state["matching_counts"]and t["newly_matched"]==(CASE_IDS)and not t["regressions"],"actual read-only collector distinct from comparison")
 need(t["report"]==state["full3043_readback_report"]and ident(t["report"])==pin(read(here/"evidence/FULL3043_READBACK_REPORT.json")),"whole full-population collector report")
 fc=json.loads(read(here/"evidence/FOCUSED_COLLECTOR_ACTUAL.json"));sx,r,t=authority(fc,0,read(here/"evidence/FOCUSED_COLLECTOR.py"),600,4294967296,{},cwd="/home/qq/HeptaTorch-work")
 need(t["frames"]==6716 and t["owner_reads"]==324 and t["report"]==state["focused_report"]and ident(t["report"])==pin(read(here/"evidence/FOCUSED_REPORT.json")),"whole focused collector report")
 for g,d in groups:
  for n,b in after[g].items():need(read(out/"candidate"/d/rel(n))==b,"complete final byte reread")
 result=dict(status="PASS_COMPLEX_LEAF_VERSION_SOURCE_AND_RECORDED_155_OF3043",counts=spec["counts"],source_files=82,client_files=28,changed_existing_functions=[transform.NAME],added_instructions=12,added_blocks=2,added_external_calls=4,source82_forward_inverse=True,all28_clients_unchanged=True,recorded_native=state["native"],recorded_original3043=state["matching_counts"],newly_matched=(CASE_IDS),unchanged_observations=3027,regressions=[],focused_clients={"canonical":16,"matching":16},focused_cases_per_client=16,canonical_f64_graph_protocol_open=True,original_limits=builder.LIMITS,compiler_executed=False,native_executed=False,Torch_executed=False,full_SOURCE_admission=None,full_PyTorch_qualification=None)
 dump(out/"MATERIALIZATION_REPORT.json",encode(result));print(json.dumps(result,sort_keys=True),flush=True);return 0
if __name__=="__main__":raise SystemExit(main())
