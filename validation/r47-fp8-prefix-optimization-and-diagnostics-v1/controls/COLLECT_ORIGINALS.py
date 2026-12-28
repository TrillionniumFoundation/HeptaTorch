"""Read completed raw diagnostics. No HIA model, compiler or native execution."""
import base64,hashlib,json,os,resource,signal,stat,sys,time,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
Q=json.loads(sys.argv[1]);D=Path(Q["output"]);D.mkdir(exist_ok=False);started=time.time_ns();cpu0=time.process_time_ns()
def read(path):
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link original")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"whole original unchanged")
 finally:os.close(fd)
 return b
def put(name,b):
 p=D/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"archival whole readback");return dict(path=str(p),**pin(b))
def decode(b,want):
 z=zlib.decompressobj();raw=z.decompress(b,want["bytes"]+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==want,"whole bounded decoded proof");return raw
members={}
for row in Q["members"]:
 name=row["name"];need(name not in members,"unique member");b=read(row["path"])
 if"expected"in row:need(pin(b)=={k:row["expected"][k]for k in("bytes","sha256")},"whole declared original "+name)
 content=b.decode()if row["encoding"]=="utf-8"else base64.b64encode(b).decode()
 if row["encoding"]=="utf-8":need(content.encode()==b,"whole UTF8 roundtrip")
 members[name]=dict(source_path=row["path"],encoding=row["encoding"],content=content,**pin(b))
def original(name):return json.loads(members[name]["content"])
summaries={}
for label in Q["profiles"]:
 r=original(label+"/REPORT.json")
 need(r["status"]=="PASS_DIAGNOSTIC_ONLY"and not any(r[k]for k in("full_model_executed","source_gate_executed","native_executed")),"only limited helper diagnostic")
 summaries[label]={k:r[k]for k in("v7_unprofiled_cpu_ns","planned_unprofiled_cpu_ns","steps","reads")}
for label in Q["first_cases"]:
 r=original(label+"/REPORT.json");w=original(label+"/observer/WAIT4.json");budget=original(label+"/OBSERVED_BUDGET.json")
 need(r["status"]=="COMPLETED_DECLARED_PARTIAL_PERFORMANCE_OBSERVATION_ONLY"and(r["completed_original_cases"],r["original_case_target"])==(1,4)and not any(r[k]for k in("completed_four_case_model","source_gate_executed","compiler_executed","native_executed")),"only declared first case")
 need(w["child_exit_code"]==0 and w["child_pid"]==budget["pid"]and budget["cpu_limit"]==[30,30]and budget["address_space_limit"]==[1073741824,1073741824]and w["child_limits"]==dict(cpu_seconds=30,address_space_limit_bytes=1073741824,alarm_seconds=90),"actual original model limits")
 summaries[label]=dict(cpu_ns=r["cpu_ns"],phase_measurements=r["phase_measurements"],wait4_cpu_seconds=w["ru_utime_seconds"]+w["ru_stime_seconds"],maxrss_linux_kib=w["ru_maxrss_linux_kib"],full_repeat_pass=False)
r=original("fixture-v2/REPORT.json")
need(r["status"]=="PASS_FIXTURE_AND_ORIGINAL_PRIMITIVE_BOUNDARY_ONLY"and(r["original_cases"],r["original_mutations"],r["fixture_negative_controls"])==(110,13,5)and not any(r[k]for k in("full_repeat_executed","source_gate_executed","compiler_executed","native_executed")),"complete fixture-only scope")
summaries["fixture-v2"]=dict(boundary_cpu_ns=r["actual_boundary_cpu_ns"],full_repeat_pass=False)
summaries["fixture-v1"]=dict(status="ORIGINAL_PROOF_COMPARISON_FAILURE_RETAINED",full_repeat_pass=False)
def full_profile(label):
 row=members[label+"/COMPLETE_PROFILE.json.zlib"];r=original(label+"/REPORT.json")
 return json.loads(decode(base64.b64decode(row["content"],validate=True),r["proof"]["decoded"]))
a=full_profile("first-case-v2");b=full_profile("first-case-v3")
need(enc(a["observed_first_case"])==enc(b["observed_first_case"]),"complete original case values/errors/Owner/call maps")
for key in("results","negative_controls"):need(enc(a["primitive_projection"]["boundary"][key])==enc(b["primitive_projection"]["boundary"][key]),"all original primitive controls")
for key in("controls","negative_controls"):need(enc(a["instruction_plan"]["boundary"][key])==enc(b["instruction_plan"]["boundary"][key]),"all original lexical controls")
relation=dict(schema="r47.fp8-complete-first-case-record-relation.v1",complete_observed_first_case=pin(enc(a["observed_first_case"])),all_original_first_case_bytes_equal=True,all_original_primitive_and_lexical_controls_equal=True,remaining_cases=[1584,1782,1980],full_repeat_pass=False,possible_concurrent_offline_reader=Q["possible_concurrent_offline_reader"],performance_comparison_uses_process_cpu_and_wait4=True)
rr=enc(relation);members["COMPLETE_FIRST_CASE_V2_V3_RELATION.json"]=dict(source_path=None,encoding="utf-8",content=rr.decode(),**pin(rr));del a,b
archive=enc(dict(schema="r47.fp8-optimization-diagnostic-raw-record-archive.v1",members=members,summary=summaries,all_original_raw_bytes_retained=True,full_repeat_pass=False,source_gate_executed=False,compiler_executed=False,native_executed=False))
packed=zlib.compress(archive,6);need(decode(packed,pin(archive))==archive,"whole lossless archive")
coded=base64.b64encode(packed);parts=[]
for i,pos in enumerate(range(0,len(coded),600000)):
 name="parts/"+str(i).zfill(4)+".b64";parts.append(dict(name=name,**put(name,coded[pos:pos+600000]+b"\n")))
index=dict(schema="r47.fp8-optimization-diagnostic-archive-index.v1",members={n:{k:v[k]for k in("source_path","bytes","sha256","encoding")}for n,v in members.items()},compressed=pin(packed),decoded=pin(archive),parts=parts,full_repeat_pass=False)
ip=put("RECORDS_INDEX.json",enc(index));cp=put("COLLECT.py",sys.orig_argv[5].encode());qp=put("COLLECT_INPUTS.json",enc(Q))
report=dict(schema="r47.fp8-optimization-diagnostic-collection-report.v1",status="PASS_COMPLETE_LOSSLESS_DIAGNOSTIC_READBACK",index=ip,controller=cp,inputs=qp,logical_members=len(members),original_logical_bytes=sum(v["bytes"]for v in members.values()),compressed=pin(packed),decoded=pin(archive),summary=summaries,complete_first_case_relation=relation,started_ns=started,finished_ns=time.time_ns(),cpu_ns=time.process_time_ns()-cpu0,full_repeat_pass=False,source_gate_executed=False,compiler_executed=False,native_executed=False)
rp=put("REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rp,index=ip,logical_members=len(members),parts=len(parts),compressed=pin(packed),decoded=pin(archive),cpu_ns=report["cpu_ns"]),sort_keys=True),flush=True)
