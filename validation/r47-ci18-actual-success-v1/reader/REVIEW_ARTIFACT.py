"""Verify the complete downloaded CI18 artifact and every original stage receipt.
This program reads existing records. It never executes a source or native stage.
"""
import base64,hashlib,json,os,pathlib,re,resource,sys,time,zipfile,zlib
P=pathlib.Path
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):return {k:row[k] for k in ("bytes","sha256")}
def unique(rows):
 out={}
 for k,v in rows:need(k not in out,"duplicate JSON key");out[k]=v
 return out
def parse(raw):return json.loads(raw,object_pairs_hook=unique)
def enc(obj):return (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 q=parse(sys.argv[1]);out=P(q["output"]);need(not out.exists(),"fresh readback");out.mkdir(parents=True)
 resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
 start=time.monotonic();archive=P(q["archive"]);saved={};verified={};reports=[]
 def put(name,raw):
  raw=raw if isinstance(raw,bytes)else enc(raw);p=out/name;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
  need(p.read_bytes()==raw,"output readback");return dict(path=str(p),**pin(raw))
 def save(name,raw):saved[name]=dict(**pin(raw),whole_utf8=raw.decode("utf-8"))
 h=hashlib.sha256();size=0
 with archive.open("rb")as f:
  while True:
   b=f.read(1048576)
   if not b:break
   size+=len(b);h.update(b)
 need(dict(bytes=size,sha256=h.hexdigest())==q["artifact"],"whole fixed ZIP")
 with zipfile.ZipFile(archive)as z:
  names=z.namelist();need(len(names)==len(set(names))==3580,"complete unique artifact members")
  for n in names:
   p=pathlib.PurePosixPath(n);need(not p.is_absolute()and ".."not in p.parts and p.as_posix()==n,"safe member")
  raw=z.read("FINAL_REPORT.json");save("FINAL_REPORT.json",raw);R=parse(raw)
  root=pathlib.PurePosixPath(R["artifacts"]["path"]).parent
  def get(name,expected=None,keep=False):
   raw=z.read(name)
   if expected is not None:need(pin(raw)==ident(expected),"whole member "+name)
   if keep:save(name,raw)
   return raw
  def bound(row,keep=False):return get(str(pathlib.PurePosixPath(row["path"]).relative_to(root)),row,keep)
  A=parse(bound(R["artifacts"],True));need(A["file_count"]==3578 and A["excludes"]==["ARTIFACT_INDEX.json","FINAL_REPORT.json"],"complete index shape")
  need(len(A["files"])==3578 and {x["relative_path"]for x in A["files"]}==set(names)-set(A["excludes"]),"all artifact members indexed")
  for row in A["files"]:
   name=row["relative_path"];need(row["path"]==str(root/name),"exact artifact path");h=hashlib.sha256();size=0
   with z.open(name)as f:
    while True:
     b=f.read(1048576)
     if not b:break
     size+=len(b);h.update(b)
   value=dict(bytes=size,sha256=h.hexdigest());need(value==ident(row),"all original artifact bytes "+name);verified[name]=value
  need(sum(x["bytes"]for x in verified.values())==A["total_bytes"],"complete artifact total")
  identity=q["identity"];need(R["identity"]==identity and R["status"]=="PASS_NEW_CI_ORIGINAL17_AND_COMPLETE_HISTORY_SOURCE_ONLY","actual CI18 identity and terminal")
  need(R["new_CI_execution"]is True and R["original_seventeen_stage_program_unmodified"]is True and R["all_original14_limits_unchanged"]is True,"original pipeline preserved")
  for key in ("compiler_executed","linker_executed","native_executed","Torch_executed","historical_qualification_transferred","original_jobs_restarted"):need(R[key]is False,"source-only "+key)
  for key in ("actual_cold","actual_native","full_SOURCE_admission"):need(R[key]is None,"no qualification transfer")
  C18=parse(get("INPUTS.json",q["ci18_inputs"],True))
  C17=parse(get("ci17/INPUTS.json",C18["original_ci17"]["files"]["INPUTS.json"],True))
  C16=parse(get("ci17/ci16/INPUTS.json",C17["original_ci16"]["files"]["INPUTS.json"],True))
  C15=parse(get("ci17/ci16/ci15/INPUTS.json",C16["original_ci15"]["files"]["INPUTS.json"],True))
  C13=parse(get("ci17/ci16/ci15/ci13/INPUTS.json",C15["original_ci13"]["files"]["INPUTS.json"],True))
  declarations=C13["stages"]+C15["stages"]+C16["stages"]+C17["stages"]+C18["stages"]
  need(len(declarations)==len(R["stages"])==18 and sum(d["timeout_seconds"]for d in declarations)==3540,"all original eighteen budgets")
  for cfg in (C17,C16,C15,C13):need(cfg["limits"]==C18["limits"],"all14 fixed limits")
  def seconds(text):
   m=re.fullmatch(r"([0-9]+)(s|min|h)",text);need(m is not None,"systemd time format")
   return int(m[1])*dict(s=1,min=60,h=3600)[m[2]]
  for i,(decl,row)in enumerate(zip(declarations,R["stages"])):
   need(row["name"]==decl["name"]and row["status"]=="PASS"and row["actual_execution"]is True and row["exit_code"]==0,"original stage disposition")
   r=parse(bound(row["receipt"],True));c=parse(bound(row["control"],True));o=parse(bound(r["observed_cgroup"],True));l=parse(bound(r["launch"],True))
   rp=pathlib.PurePosixPath(row["receipt"]["path"]).parent;request_raw=get(str((rp/"REQUEST.json").relative_to(root)),o["request"],True);request=parse(request_raw)
   command=r["command"];cwd=r["cwd"];budget=decl["timeout_seconds"];memory=decl["memory_max_bytes"]
   stage_out=root/("ci17/ci16/ci15/ci13"if i<13 else"ci17/ci16/ci15"if i<15 else"ci17/ci16"if i==15 else"ci17"if i==16 else"")
   argv=["/usr/bin/python3","-I","-S","-B",str(pathlib.PurePosixPath(cwd)/decl["script"])]
   for a in decl["arguments"]:
    if isinstance(a,str):argv.append(a)
    elif set(a)=={"sha256_of_output"}:
     argv.append(pin(get(str((stage_out/a["sha256_of_output"]).relative_to(root))))["sha256"])
    else:
     need(set(a)=={"root","path"}and a["root"]in ("output","repository"),"explicit argument root")
     argv.append(str((stage_out if a["root"]=="output"else pathlib.PurePosixPath(cwd))/a["path"]))
   need(command==argv==c["argv"]==request["command"]==o["actual_command"],"complete exact command")
   need(c["cwd"]==request["cwd"]==o["cwd"]==l["cwd"]==cwd and c["dependencies"]==decl["dependencies"],"exact cwd/dependencies")
   need(r["identity"]==l["identity"]==identity and r["new_CI_execution"]is True and r["original_ai395_readback"]is False,"fresh actual GitHub stage")
   need(r["timeout_seconds"]==c["timeout_seconds"]==request["timeout_seconds"]==o["runtime_max_seconds"]==budget,"original timeout")
   need(r["memory_max_bytes"]==c["memory_max_bytes"]==request["memory_max_bytes"]==int(o["memory_max"])==memory,"original memory")
   need(r["exit_code"]==0 and r["error"]is None and r["output_complete"]is True and r["supervisor_timeout"]is False and r["stdin"]is None,"complete successful receipt")
   need(c["new_CI_execution"]is True and c["original_job_restarted"]is False and c["stdin"]is None and request["new_CI_execution"]is True and o["new_CI_execution"]is True,"fresh request/control/observation")
   need(request["env"]==dict(LC_ALL="C.UTF-8",PATH="/usr/bin:/bin",PYTHONHASHSEED="0")and l["environment"]==dict(LC_ALL="C.UTF-8",PATH="/usr/bin:/bin")and l["stdin"]is None,"exact launch environments")
   unit=r["unit"];need(request["unit"]==o["unit"]==unit and o["pid"]>0,"actual observed process")
   props=o["systemd_properties"];group="/system.slice/"+unit
   need(o["cgroup_path"]==props["ControlGroup"]==group and o["memory_max_file"]=="/sys/fs/cgroup"+group+"/memory.max","observed kernel cgroup")
   need(int(props["MemoryMax"])==memory and seconds(props["RuntimeMaxUSec"])==budget and props["Nice"]=="0","actual resource properties")
   need(request["uid"]==o["uid"]and request["gid"]==o["gid"],"observed uid/gid")
   la=["/usr/bin/sudo","-n","/usr/bin/systemd-run","--quiet","--wait","--pipe","--service-type=exec","--unit="+unit,"--uid="+str(o["uid"]),"--gid="+str(o["gid"]),"--working-directory="+cwd,"--property=MemoryAccounting=yes","--property=MemoryMax="+str(memory),"--property=RuntimeMaxSec="+str(budget),"--property=Nice=0","--property=KillMode=control-group","--property=TimeoutStopSec=15s","--property=OOMPolicy=stop","/usr/bin/python3","-I","-S","-B",str(pathlib.PurePosixPath(cwd)/"tools/ci/unified_cast_half_source_r47_v1/STAGE_ENTRY.py"),str(rp/"REQUEST.json"),str(rp/"OBSERVED_CGROUP.json")]
   need(l["argv"]==la,"whole original systemd launch");bound(r["stdout"],True);bound(r["stderr"],True)
   reports.append(dict(name=row["name"],elapsed_seconds=r["elapsed_seconds"],timeout_seconds=budget,memory_max_bytes=memory,receipt=row["receipt"],complete_request_launch_observation_and_streams=True))
  frozen=parse(q["frozen_final_utf8"]);need(pin(q["frozen_final_utf8"].encode())==C18["expected_source_index"],"fixed published41fa input")
  final=parse(bound(R["source_index"],True));groups=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
  omitted={g for g,d,n in groups}|{"parent_index"}
  need({k:v for k,v in final.items()if k not in omitted}=={k:v for k,v in frozen.items()if k not in omitted},"all non-path source metadata")
  final_base=pathlib.PurePosixPath(R["source_index"]["path"]).parent/"candidate";checked_source=0
  for group,directory,count in groups:
   need(set(final[group])==set(frozen[group])and len(final[group])==count,"exact110 source set")
   for name,row in final[group].items():
    need(ident(row)==ident(frozen[group][name])and row["path"]==str(final_base/directory/name),"full source content and physical locator")
    bound(row);checked_source+=1
  mid_raw=get("completed/proposal/STATIC_SOURCE_INDEX.json",keep=True)
  need(ident(final["parent_index"])==ident(frozen["parent_index"])and final["parent_index"]["path"]==str(pathlib.PurePosixPath(cwd)/C18["source"]["namespace"]/"EXPECTED_SOURCE_INDEX.json"),"original exact frozen predecessor locator")
  for n in ("completed/REPORT.json","completed/HANDOFF.json","completed/proposal/REPORT.json","completed/proposal/HANDOFF.json","completed/repaired/REPORT.json","completed/repaired/HANDOFF.json","completed/COMPLETE_PARENT_CHAIN.json","completed/PHYSICAL_INPUT_BINDINGS.json","completed/PARENT_CHAIN_CONTROLS.json"):
   get(n,keep=True)
  last=R["stages"][-1]["integration"]
  need(last["complete_history_indexes"]==6 and last["complete_history_file_occurrences"]==660 and last["negative_controls"]==16 and last["complete_source_files"]==110,"complete history population")
  for key in ("all_source_inputs_unchanged","both_complete110_inverses_read","original64_and14_unchanged","original_controllers_unchanged"):need(last[key]is True,"complete history assertion "+key)
  for key in ("complete_parent_chain","parent_chain_controls","bindings","report","source_index"):bound(last[key],True)
  inverse_summaries=[]
  for folder in ("completed/proposal","completed/repaired"):
   gate=parse(get(folder+"/REPORT.json"));desc=gate["full_source_inverse"];packed=bound(desc["file"]);decoded=zlib.decompress(packed)
   need(pin(decoded)==ident(desc["decoded"]),"complete source inverse decoded identity");inv=parse(decoded);need(inv["whole_forward_inverse"]is True,"whole source inverse")
   count=0
   if folder=="completed/repaired":
    middle=parse(mid_raw);need({k:v for k,v in middle.items()if k not in omitted}=={k:v for k,v in inv["before_index"].items()if k not in omitted},"actual middle complete semantic projection")
    for group,directory,n in groups:need({k:ident(v)for k,v in middle[group].items()}=={k:ident(v)for k,v in inv["before_index"][group].items()},"actual middle all110 bound to frozen predecessor")
   for group,directory,n in groups:
    need(len(inv["groups"][group])==n,"all inverse members")
    for name,row in inv["groups"][group].items():
     need(pin(row["before_utf8"].encode())==ident(row["before"])and pin(row["after_utf8"].encode())==ident(row["after"]),"whole inverse endpoint texts")
     need(ident(inv["before_index"][group][name])==ident(row["before"])and ident(inv["after_index"][group][name])==ident(row["after"]),"whole inverse indexed endpoints")
     need(get(folder+"/candidate/"+directory+"/"+name)==row["after_utf8"].encode(),"inverse after physical source");count+=1
   need(count==110,"complete inverse count");inverse_summaries.append(dict(file=desc["file"],decoded=desc["decoded"],whole_endpoint_members=count))
   del inv,decoded,packed
  payload=enc(dict(schema="r47.ci18.complete-selected-records.v1",files=saved))
  packed=zlib.compress(payload,9);need(zlib.decompress(packed)==payload,"lossless original record archive")
  encoded=base64.b64encode(packed);parts=[]
  for start_at in range(0,len(encoded),60000):
   name="records/part-%03d.base64"%(start_at//60000);e=put(name,encoded[start_at:start_at+60000]+b"\n");parts.append(dict(name=name,offset=start_at,**e))
  desc=dict(schema="r47.ci18.complete-record-archive.v1",compressed=pin(packed),decoded=pin(payload),base64_bytes=len(encoded),parts=parts,logical_files={n:ident(e)for n,e in saved.items()},logical_file_count=len(saved))
  dp=put("RECORDS_INDEX.json",desc)
  result=dict(schema="r47.ci18.independent-artifact-review.v1",status="PASS_COMPLETE_CI18_ARTIFACT_AND_ALL_ORIGINAL_RECEIPTS",artifact=q["artifact"],identity=identity,archive_member_count=len(names),all_indexed_members_checked=len(verified),all_indexed_bytes_checked=sum(v["bytes"]for v in verified.values()),original_stage_count=18,original_budget_sum_seconds=3540,stages=reports,complete_original_requests_launches_observations_streams=True,final_source_index=R["source_index"],frozen_source_index=C18["expected_source_index"],all110_source_files_match_frozen41fa=checked_source==110,complete_source_inverses=inverse_summaries,complete_history_indexes=6,complete_history_file_occurrences=660,history_negative_controls=16,original14_limits_unchanged=True,record_archive=dp,new_source_execution=False,new_compiler_execution=False,new_native_execution=False,new_Torch_execution=False,readback_elapsed_seconds=time.monotonic()-start)
  rp=put("REPORT.json",result);hp=put("HANDOFF.json",dict(status=result["status"],report=rp,record_archive=dp,parts=len(parts),logical_file_count=len(saved)))
  print(json.dumps(dict(status=result["status"],handoff=hp,report=rp,record_archive=dp,parts=len(parts),records=len(saved)),sort_keys=True),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
