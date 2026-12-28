"""Strict record-only checks for the frozen CI22 source-only artifact."""
import hashlib,json,pathlib,re
RUN_ROOT="/home/runner/work/_temp/real344-source-r47-52232664073-1"
FINAL_PIN={"bytes":290319,"sha256":"a7074699148fb9358f3f1eb654750a310be7d7a13bffb838babac2729b3029aa"}
ZIP_PIN={"bytes":352529642,"sha256":"18950e22fd51fd46359635704d9d0e90318e00b30fbd7bb6b87c45ac18bafc26"}
IDENTITY={"commit":"f19addfe43ace45e3976042b322e73c6f1841843","repository":"TrillionniumFoundation/HeptaTorch","run_attempt":"1","run_id":"52232664073","workflow":"HIA source real344 composition"}
STAGES=["cde-parent","cde-recover","halfview-380a","halfview-half15","halfview-half17","halfview-half18","combined-source","unified-clients","unified-half-clients","bfloat16-fill","half-channels-last","half-complex","generic-fill","complex-leaf-version","leaf-four-rule-capacity","typed-half-leaf-accumulategrad-census","half-saved-query-release-ssa","complete-parent-history-and-query-ssa","half-controls","half-composed","half-release","real344"]
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def unique(rows):
 d={}
 for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def member(path):
 p=pathlib.PurePosixPath(path);root=pathlib.PurePosixPath(RUN_ROOT)
 need(p.is_absolute()and str(p).startswith(RUN_ROOT+"/"),"fixed original runner output path")
 n=p.relative_to(root).as_posix();need(n and ".."not in p.parts and str(root/n)==path,"canonical exact original member path");return n
def relative(n):
 p=pathlib.PurePosixPath(n);need(n and not p.is_absolute()and ".."not in p.parts and p.as_posix()==n and not n.endswith("/"),"ordinary relative member");return n
def duration(s):
 parts=re.findall(r"(\d+(?:\.\d+)?)(h|min|s|ms|us)",s)
 need(parts and "".join(a+b for a,b in parts)==s.replace(" ",""),"observed exact systemd duration")
 return sum(float(a)*{"h":3600,"min":60,"s":1,"ms":0.001,"us":0.000001}[b]for a,b in parts)
def source_flags(v):
 for k in("compiler_executed","linker_executed","native_executed","Torch_executed","historical_qualification_transferred","original_jobs_restarted"):need(v[k]is False,"original source-only flag "+k)
 need(v["actual_cold"]is None and v["actual_native"]is None and v["new_CI_execution"]is True,"source-only actual scope")
def select_names(F,names):
 selected={"FINAL_REPORT.json","ARTIFACT_INDEX.json","ci21/ARTIFACT_INDEX.json","ci21/FINAL_REPORT.json","INPUTS.json","RESOURCE_BINDINGS.json"}
 def add(e):
  if e is not None:need(type(e)is dict and {"path","bytes","sha256"}<=set(e),"whole original locator");selected.add(member(e["path"]))
 def reports(v):
  if isinstance(v,dict):
   for k,x in v.items():
    if k in("report","original_source_report","source_report","handoff","source_index")and isinstance(x,dict)and {"path","bytes","sha256"}<=set(x):add(x)
    elif k=="source_reports"and isinstance(x,list):
     for e in x:add(e)
    elif isinstance(x,(dict,list)):reports(x)
  elif isinstance(v,list):
   for x in v:reports(x)
 p=F["original21"]["process"]
 for k in("record","request","stdout","stderr"):add(p[k])
 add(F["source_index"]);add(F["original21"]["source_index"]);add(F["original21"]["report"])
 for s in F["stages"]:
  add(s["control"]);add(s["receipt"]);add(s.get("report"));reports(s.get("integration",{}))
  parent=pathlib.PurePosixPath(member(s["receipt"]["path"])).parent
  selected.update(n for n in names if pathlib.PurePosixPath(n).parent==parent)
 need(selected<=set(names),"every selected raw member exists")
 return sorted(selected)
def verify_records(raws,directory,proof_verification):
 need(type(raws)is dict and type(directory)is list,"complete raw record map and ZIP directory")
 names=[relative(x["name"])for x in directory];need(len(names)==len(set(names))==4102,"complete unique original4102 ZIP members")
 byname={x["name"]:x for x in directory}
 def get(n,expected=None):
  need(n in raws,"complete selected raw member "+n);b=raws[n]
  if expected is not None:need(pin(b)==ident(expected),"exact whole original member "+n)
  return b
 F=parse(get("FINAL_REPORT.json",FINAL_PIN));need(F["identity"]==IDENTITY and F["status"]=="PASS_NEW_CI_ORIGINAL21_AND_REAL344_SOURCE_ONLY","frozen exact source-only run")
 source_flags(F);need(F["all_fixed_inputs_unchanged"]is True and F["all_original14_limits_unchanged"]is True and F["original_twenty_one_stage_program_unmodified"]is True,"preserved original source chain")
 need([s["name"]for s in F["stages"]]==STAGES and len(set(STAGES))==22,"complete original22 stage population")
 main_index=parse(get("ARTIFACT_INDEX.json",F["artifacts"]));prior_index=parse(get("ci21/ARTIFACT_INDEX.json",F["original21"]["artifacts"]["index"]))
 indexed={}
 for prefix,I in(("",main_index),("ci21/",prior_index)):
  need(I["includes_failures"]is True and I["raw_outputs_preserved"]is True,"original complete artifact scope")
  rows=I["files"];need(type(rows)is list and len(rows)==I["file_count"],"full artifact-index file count")
  keys=[]
  for e in rows:
   n=prefix+relative(e["relative_path"]);need(member(e["path"])==n and n in byname and byname[n]["bytes"]==e["bytes"],"ZIP/index whole member identity")
   keys.append(n)
   if n in indexed:need(indexed[n]==ident(e),"same whole nested index pin")
   indexed[n]=ident(e)
  need(len(keys)==len(set(keys))and sum(e["bytes"]for e in rows)==I["total_bytes"],"full artifact-index exact population and byte count")
 need(main_index["file_count"]==4100 and prior_index["file_count"]==3916,"frozen original index populations")
 selected=select_names(F,names);need(set(raws)==set(selected),"complete selected records without dropped siblings")
 for n,b in raws.items():
  need(len(b)==byname[n]["bytes"],"ZIP selected member whole length")
  if n in indexed:need(pin(b)==indexed[n],"selected whole artifact-index hash")
 prior=parse(get("ci21/FINAL_REPORT.json",F["original21"]["report"]))
 need(prior["identity"]==IDENTITY and prior["stages"]==F["stages"][:-1],"original21 complete stages unchanged")
 p=F["original21"]["process"];pr=parse(get(member(p["record"]["path"]),p["record"]));pq=parse(get(member(p["request"]["path"]),p["request"]))
 for k in("command","cwd","exit_code","identity","output_complete","original_program_unchanged","stage_limits_replaced","schema","started_time_ns","finished_time_ns"):
  need(pr[k]==p[k],"whole coordinator field "+k)
 need(pr["exit_code"]==0 and pr["output_complete"]is True and pr["original_program_unchanged"]is True and pr["stage_limits_replaced"]is False,"actual original21 coordinator success")
 need(pq["argv"]==pr["command"],"original coordinator argv equals actual command")
 for k in("cwd","identity"):need(pq[k]==pr[k],"original coordinator request "+k)
 need(pq["all_twenty_one_stage_budgets_unchanged"]is True and pq["coordinator_memory_limit_claimed"]is False and pq["coordinator_timeout_is_workflow_only"]is True and pq["environment_mode"]=="inherit actual GitHub Actions step environment"and pq["stdin"]is None,"original explicit coordinator scope and environment")
 for k in("stdout","stderr"):need(pr[k]==p[k]and pin(get(member(p[k]["path"]),p[k]))==ident(p[k]),"whole coordinator stream "+k)
 facts=[]
 for number,s in enumerate(F["stages"],1):
  need(s["status"]=="PASS"and s["exit_code"]==0 and s["actual_execution"]is True,"actual original stage success")
  r=parse(get(member(s["receipt"]["path"]),s["receipt"]));control=parse(get(member(s["control"]["path"]),s["control"]))
  parent=pathlib.PurePosixPath(member(s["receipt"]["path"])).parent.as_posix()
  reqraw=get(parent+"/REQUEST.json");q=parse(reqraw);obs=parse(get(member(r["observed_cgroup"]["path"]),r["observed_cgroup"]));launch=parse(get(member(r["launch"]["path"]),r["launch"]))
  need(r["schema"]=="github-actions.actual-bounded-stage.r47.v1"and obs["schema"]=="github-actions.observed-cgroup.r47.v1","original CI bounded schema")
  need(r["name"]==s["name"]and r["identity"]==launch["identity"]==IDENTITY and r["new_CI_execution"]is True and r["original_ai395_readback"]is False,"actual CI identity without old host impersonation")
  need(r["exit_code"]==0 and r["error"]is None and r["supervisor_timeout"]is False and r["output_complete"]is True,"complete actual stage terminal")
  need(r["command"]==q["command"]==obs["actual_command"]and r["cwd"]==q["cwd"]==obs["cwd"]==launch["cwd"],"complete actual child command and cwd")
  need(r["unit"]==q["unit"]==obs["unit"]and q["uid"]==obs["uid"]and q["gid"]==obs["gid"],"actual process identity")
  need(obs["request"]==pin(reqraw)and type(obs["pid"])is int and obs["pid"]>0,"actual observer binds complete request and PID")
  res=s.get("resource",s);res=res.get("resource",res)
  timeout=res["timeout_seconds"];memory=res["memory_max_bytes"]
  need(r["timeout_seconds"]==q["timeout_seconds"]==obs["runtime_max_seconds"]==timeout and r["memory_max_bytes"]==q["memory_max_bytes"]==memory,"unchanged original stage resources")
  props=obs["systemd_properties"]
  need(obs["memory_max"]==props["MemoryMax"]==str(memory)and duration(props["RuntimeMaxUSec"])==timeout and props["Nice"]=="0"and props["CPUQuotaPerSecUSec"]=="infinity","actual observed cgroup resource gates")
  need(obs["cgroup_path"]==props["ControlGroup"]and obs["cgroup_path"].endswith("/"+q["unit"])and obs["memory_max_file"]=="/sys/fs/cgroup"+obs["cgroup_path"]+"/memory.max","actual cgroup path")
  need(q["env"]=={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"}and launch["environment"]=={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8"},"original complete child and supervisor environment")
  need(r["stdin"]is None and launch["stdin"]is None,"original no-stdin source stage")
  av=launch["argv"];need(av[:4]==["/usr/bin/sudo","-n","/usr/bin/systemd-run","--quiet"],"original real systemd supervisor")
  for arg in("--wait","--pipe","--service-type=exec","--unit="+q["unit"],"--uid="+str(q["uid"]),"--gid="+str(q["gid"]),"--working-directory="+q["cwd"],"--property=MemoryMax="+str(memory),"--property=RuntimeMaxSec="+str(timeout),"--property=Nice=0","--property=KillMode=control-group","--property=TimeoutStopSec=15s","--property=OOMPolicy=stop"):need(arg in av,"original supervisor property "+arg)
  need(av[-2]==RUN_ROOT+"/"+parent+"/REQUEST.json"and av[-1]==r["observed_cgroup"]["path"],"observer exact input/output launch")
  for k in("stdout","stderr"):get(member(r[k]["path"]),r[k])
  if "command"in control:need(control["command"]==q["command"],"complete stage control command")
  facts.append(dict(number=number,name=s["name"],receipt=s["receipt"],control=s["control"],timeout_seconds=timeout,memory_max_bytes=memory,pid=obs["pid"],elapsed_seconds=r["elapsed_seconds"],stdout=r["stdout"],stderr=r["stderr"],complete_receipt_siblings=sorted(n for n in names if pathlib.PurePosixPath(n).parent.as_posix()==parent)))
 tail=F["stages"][-1]["integration"];proofs=tail["packed_proofs"]
 need(len(proofs)==3 and len(proof_verification)==3,"all three complete stage22 packed proofs")
 for path,row in proofs.items():
  v=proof_verification[path];need(row["codec"]=="zlib"and v["file"]==row["file"]and v["decoded"]==row["decoded"]and v["actual_compressed"]==ident(row["file"])and v["actual_decoded"]==ident(row["decoded"])and v["single_complete_stream"]is True and v["zip_member"]==member(path),"actual whole compressed and decoded proof identity")
 need(tail["actual_cold"]is None and tail["actual_native"]is None,"no native qualification in final source stage")
 return dict(status="PASS_COMPLETE_CI22_ORIGINAL_RECORDS_ONLY",identity=IDENTITY,stage_count=22,stages=facts,selected_files=len(raws),selected_bytes=sum(len(x)for x in raws.values()),original_zip=ZIP_PIN,zip_members=len(names),artifact_index_members=4100,prior_artifact_index_members=3916,full_original_raw_json_bytes_preserved=True,actual_original_ci_source_success=True,source_predicates_reexecuted=False,compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False,actual_cold=None,actual_native=None,stage22_large_proofs=proof_verification,final_source_index=F["source_index"])
def verify_packed_zip(Z,F):
 import zlib
 result={}
 for path,row in F["stages"][-1]["integration"]["packed_proofs"].items():
  need(row["codec"]=="zlib"and row["file"]["path"]==path,"exact zlib packed proof")
  name=member(path);info=Z.getinfo(name);need(info.file_size==row["file"]["bytes"],"ZIP compressed-proof bytes")
  h=hashlib.sha256();d=hashlib.sha256();n=0;dn=0;z=zlib.decompressobj()
  with Z.open(info)as f:
   while True:
    b=f.read(65536)
    if not b:break
    h.update(b);n+=len(b);pending=b
    while pending:
     out=z.decompress(pending,1048576);d.update(out);dn+=len(out);pending=z.unconsumed_tail
     need(dn<=row["decoded"]["bytes"],"bounded original decoded proof length")
   tail=z.flush();d.update(tail);dn+=len(tail)
  actual=dict(bytes=n,sha256=h.hexdigest());decoded=dict(bytes=dn,sha256=d.hexdigest())
  need(actual==ident(row["file"])and decoded==ident(row["decoded"])and z.eof and not z.unused_data and not z.unconsumed_tail,"single whole compressed and decoded proof")
  result[path]=dict(file=row["file"],decoded=row["decoded"],actual_compressed=actual,actual_decoded=decoded,single_complete_stream=True,zip_member=name,zip_header_offset=info.header_offset,zip_compressed_bytes=info.compress_size,zip_CRC32=info.CRC,retained_in_original_zip=True,large_proof_uploaded=False)
 return result
