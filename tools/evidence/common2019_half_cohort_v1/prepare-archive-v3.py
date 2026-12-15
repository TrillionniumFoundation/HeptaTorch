import ast,hashlib,json,os,stat,sys,types
from pathlib import Path
E=json.load(sys.stdin);P=E["original_payload"]
BASE=Path("/data/heptatorch-1b03-half-shared-reference-publication-v3")
RUN=Path("/home/qian-qi/heptatorch-1b03-half-shared-reference-run-v1")
SRC=Path("/home/qian-qi/heptatorch-1b03-half-cohort-reference-src-v1")
MANIFEST=Path("/data/heptatorch-1b03-original35/private-copy-manifest-v2.json")
COUNTS={"typed_relu":776,"half_neg":371,"wide_neg":405,"half_mul":312,"half_addsub":1006,"half_div":1196}
def need(ok,message):
 if not ok:raise ValueError(message)
def read(path):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"ordinary stable record")
 raw=path.read_bytes();b=path.lstat()
 need((a.st_dev,a.st_ino,a.st_mode,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_mode,b.st_size,b.st_mtime_ns,b.st_ctime_ns),"stable complete read")
 need(len(raw)==a.st_size,"whole record");return raw
def sha(raw):return hashlib.sha256(raw).hexdigest()
def dump(path,value):
 with Path(path).open("x")as f:json.dump(value,f,indent=2,sort_keys=True,allow_nan=False);f.write("\n")
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated packer")
need(not BASE.exists(),"fresh archive preparation")
s=os.statvfs(BASE.parent);need(s.f_bavail*s.f_frsize>=20*(1<<30),"at least20GiB before complete archive")
BASE.mkdir();S=BASE/"source";S.mkdir()
history=BASE/"history";history.mkdir()
dump(history/"capacity-v2-authority.json",E["capacity_v2_authority"])
(history/"capacity-v2-request.json").write_bytes(bytes.fromhex(E["capacity_v2_request_hex"]))
(history/"capacity-v2-stdin.json").write_bytes(bytes.fromhex(E["capacity_v2_stdin_hex"]))
(S/"capacity-v2-prepare.py").write_text(E["capacity_v2_driver"])
need(E["capacity_v2_authority"]["status"]["state"]=="failed" and E["capacity_v2_authority"]["status"]["exit_code"]==1
 and E["capacity_v2_authority"]["status"]["output_complete"] and E["capacity_v2_authority"]["status"]["output_durable"],
 "original archive capacity failure remains a complete actual failure")
dump(history/"capacity-v3-explicit-path-change.json",dict(original=E["capacity_v2_driver_sha256"],
 current=sha(E["current_driver"].encode()),changes=["output path moved from rootfs to data filesystem",
 "retain complete prior capacity failure authority/request/stdin/source"],
 original20GiB_capacity_gate_unchanged=True,original_reference_bytes_and_native_scope_unchanged=True))
old_request=E["original_request_metadata"]
old_stdin=json.dumps(P,separators=(",",":"),ensure_ascii=False)
need(hashlib.sha256(old_stdin.encode()).hexdigest()==E["original_stdin_sha256"],"lossless original unobserved request reconstruction")
old_request=dict(old_request,stdin=old_stdin)
dump(history/"original-request.json",old_request)
for name in("original_launch","unavailable_original_status","retirement"):
 dump(history/(name+".json"),E[name])
need(E["retirement"]["state"]=="retired_unobserved"and E["retirement"]["future_original_launch_fenced"]and E["retirement"]["historical_execution_outcome"]=="unknown","original unknown is fenced and remains unknown")
dump(history/"source-correction.json",dict(previous_execution_outcome="unknown",original_native_cohort_unchanged=True,changed_only_archive_preparation=True,fix="source_census is the exact three-key record containing files=542, not a542-key mapping",original_source=E["original_driver_sha256"],current_source=hashlib.sha256(E["current_driver"].encode()).hexdigest()))
(S/"prepare.py").write_text(E["current_driver"])
for name,raw in P["sources"].items():
 need("/"not in name and name.endswith(".py"),"explicit source filename")
 ast.parse(raw);(S/name).write_text(raw)
need(sha(read(S/"archive_evidence.py"))=="6cb5ba3c4bb60bf639a182d72c499bd9201361912a76957171607e032a606598","fixed linear transport")
need(sha(read(S/"archive_readback.py"))=="8f14de7c1d0b79a21afb6560c26fb7f2e3f8fa9b0bb39644ded8a8f6d6b151ed","fixed full reader")
old=P["original_pack"].encode();new=read(S/"pack.py")
restored=new.replace(b"Archive the complete original shared Half reference cohort and verify every tar/XZ byte.",b"Archive original5088, its sources and ancestry, and verify every tar/XZ byte.").replace(b"heptatorch.common2019.half-shared-reference",b"heptatorch.common2019.same-f645088")
need(restored==old and sha(old)=="2ea16b331a008128ecf7116edc1894ba37e1a6092d714916a5dba1919b8f4a6c","whole exact archive scope inverse")
(S/"original_pack.py").write_bytes(old)
dump(BASE/"scope-inverse.json",dict(schema="heptatorch.half-shared-reference.archive-scope.v1",original_sha256=sha(old),executed_sha256=sha(new),complete_inverse=True,changes=["docstring","two schema prefixes"],archive_member_predicates_changed=False))
A=P["authority"];need(A["status"]["state"]=="succeeded"and A["status"]["exit_code"]==0 and A["status"]["output_complete"]and A["status"]["output_durable"],"complete actual cohort authority")
need(A["streams"]["stdout"]["eof"]and A["streams"]["stderr"]["eof"]and A["streams"]["stderr"]["size"]==0,"complete original streams")
lines=[json.loads(x)for x in A["streams"]["stdout"]["text"].splitlines()]
need(len(lines)==7 and lines[-1]==dict(status="PASS_COMPLETE_ORIGINAL_SHARED_REFERENCE_COHORT",members=6,total_reference_observations=4066,failures=[]),"exact actual six whole groups")
dump(BASE/"execution-authority.json",A)
cohort=json.loads(read(RUN/"cohort.json"))
need(cohort["status"]=="PASS_COMPLETE_ORIGINAL_SHARED_REFERENCE_COHORT"and cohort["failures"]==[] and cohort["expected_cases"]==COUNTS and cohort["total_reference_observations"]==4066,"whole original cohort denominator")
need(cohort["source_before"]==cohort["source_after"]and set(cohort["source_before"])=={"files","manifest","all_original_sources_unchanged"}and cohort["source_before"]["files"]==542 and cohort["source_before"]["all_original_sources_unchanged"]is True,"complete frozen542 source-census record")
need(cohort["stage_sha256"]==sha(read(SRC/"source-stage.json"))=="855428061afb3d050baa1b958331010f3434770a2a084124934503cd363297da","whole source stage")
members={}
for family,count in COUNTS.items():
 path=RUN/family/"report.json";raw=read(path);r=json.loads(raw);entry=cohort["members"][family]
 need(entry["report"]["sha256"]==sha(raw),"exact complete member report")
 need(r["status"]=="PASS_COMPLETE_ORIGINAL_REFERENCE_MEMBER"and not r["failures"]and r["reference"]["cases"]==count,"all original observations")
 need(r["source_before"]==r["source_after"]==cohort["source_before"],"same complete producer sources")
 need(r["complete_private_before_after_equal"]and read(RUN/family/"private-inventory-before.json")==read(RUN/family/"private-inventory-after.json"),"all17482 physical identities unchanged")
 need(r["lease_before"]==r["lease_after"]and r["lease_before"]["mode"]=="LOCK_SH"and r["lease_before"]["lock"]["inode"]==37374457 and r["lease_before"]["lock"]["device"]==2067,"actual same original35 shared inode")
 need(r["custody_before"]==r["custody_after"]and r["custody_before"]["wheel_members"]==12567 and r["custody_before"]["installation_files"]==17482,"complete original custody")
 for label,result in r["executions"].items():
  d=RUN/family/(label+"-execution")
  need(json.loads(read(d/"runner.json"))==result,"entire original phase receipt")
  need(result["exit_code"]==0 and result["stdout_EOF"]and result["stderr_EOF"]and not result["forced_cleanup"]and not result.get("timed_out")and not result.get("error")and not result.get("execution_error")and not result["cleanup_errors"]and not result["running_descendants_after_cleanup"]and not result["terminated_process_groups"],"actual clean complete phase")
  for channel in("stdout","stderr"):
   data=read(d/("runner."+channel));need(len(data)==result[channel+"_bytes"]and sha(data)==result[channel+"_sha256"],"every raw phase byte")
  need(result["stderr_bytes"]==0,"empty phase stderr")
 need(set(r["executions"])=={"custody-before","reference","custody-after"},"all three phases")
 members[family]=dict(cases=count,reference=r["reference"],report=dict(bytes=len(raw),sha256=sha(raw)),source_files=542,private_files=17482,wheel_members=12567,lease_before=r["lease_before"],lease_after=r["lease_after"])
summary=dict(schema="heptatorch.half-shared-reference.complete-qualification.v1",status="PASS_SIX_COMPLETE_ORIGINAL_REFERENCE_PRODUCERS_AND_READERS",native_executed=False,original35_native_groups_added=0,original35_native_cases_added=0,reference_observations=4066,members=members,producer_root=str(SRC/"repository"),original300_second_budgets_unchanged=True,all_frozen_sources_unchanged=True,all_full_private_custody_before_after_equal=True,original35_prefix=str(Path("/data/heptatorch-1b03-original35/private-v2")),shared_lock_inode=37374457,root_forward462_clone_is_separate=True,full_native_qualification_pending=True)
dump(BASE/"qualification-summary.json",summary)
need(sha(read(MANIFEST))=="95cb5aed9fb317d633097da6bd03a4a25e2a4c0f53451879f8c08d0acf39a6d3","exact original private reconstruction manifest")
roots={"run":str(RUN),"sources":str(SRC),"proof":str(BASE),"reference":str(MANIFEST.parent)}
includes=[]
for label,root in(("run",RUN),("sources",SRC)):
 for child in sorted(root.iterdir(),key=lambda x:os.fsencode(x.name)):
  need(not child.is_symlink(),"no source traversal links");includes.append(label+"/"+child.name)
includes+=["proof/history","proof/source","proof/scope-inverse.json","proof/execution-authority.json","proof/qualification-summary.json","reference/"+MANIFEST.name]
required=[dict(path=str(RUN/"cohort.json"),status=cohort["status"],sha256=sha(read(RUN/"cohort.json")))]
required += [dict(path=str(RUN/f/"report.json"),status="PASS_COMPLETE_ORIGINAL_REFERENCE_MEMBER",sha256=members[f]["report"]["sha256"])for f in COUNTS]
plan=dict(roots=roots,includes=includes,required_reports=required)
dump(BASE/"archive-plan.json",plan)
print(json.dumps(dict(status=summary["status"],members=6,reference_observations=4066,native_executed=False,qualification_summary_sha256=sha(read(BASE/"qualification-summary.json")))),flush=True)
m=types.ModuleType("half_cohort_archive");m.__file__=str(S/"pack.py");exec(compile(new,m.__file__,"exec",dont_inherit=True,optimize=0),m.__dict__)
sys.argv=[m.__file__,"--plan",str(BASE/"archive-plan.json"),"--output",str(BASE/"archive")]
raise SystemExit(m.main())
