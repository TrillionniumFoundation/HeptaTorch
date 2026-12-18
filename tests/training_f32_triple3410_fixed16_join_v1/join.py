"""Purely join complete original16 comparisons and custody with actual resource-observed3410 builds."""
import hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
C=json.load(sys.stdin);R=Path(C["output"]);os.umask(0o022);R.mkdir(exist_ok=False)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete input")
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input");return b
def save(p,v):
 with Path(p).open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
import gzip
ORIGINAL_PAYLOAD={'bytes': 45497, 'sha256': '20e5f1ab1af6d3a1ca7f402c391cacad973bc2e2e4298aeeed07679325cd0043'}
EXPECTED_JOIN={'reader': '/tmp/HeptaTorch-triple3410-strict-shared-source-H-v1/repository/tests/training_f32_triple3410_shared_v1/paired_admission.py', 'reader_pin': {'bytes': 39098, 'sha256': '53c2d61e0abee0b0ebc7075999bcbd94a9f659b16fe4f06ff3520e7fa36b1ee7'}, 'paired_root': '/tmp/HeptaTorch-triple3410-resource-native-H-v1', 'native': {'bytes': 12562432, 'sha256': 'f859ef0cb65642e2ab6e680497ad68437ac751afe8d3a9369cde82d352d8d3d7'}, 'pair': {'bytes': 267423, 'sha256': '244869dcda52b732c6d0f26d62ceaee58420a06b2ee38a889f8f9c0e7c37f07c'}, 'actual_admission_root': '/tmp/HeptaTorch-triple3410-strict-paired-admission-H-v1', 'admission_proof': {'bytes': 768897, 'sha256': 'd6fea55259f0f92fab4dd23bbe45fea1e49a71e1746b26f1670a840490e7762b'}, 'admission_summary': {'bytes': 792, 'sha256': 'a4538361c0a693efe74ee9cf56f756ded930378a60bcb4f72d3a3d9412e5d35a'}}
ORIGINAL_OUTPUT='/tmp/HeptaTorch-f32-triple3410-comparison-H-v2'
ORIGINAL_COMPARISON_OUTPUT='/tmp/HeptaTorch-f32-triple3410-value-comparison-H-v2'
result=dict(schema="heptatorch.f32-triple3410.complete-cold-custody-original16-join.v1",status="FAIL_ORIGINAL14_COMPARISON",native_executed=False,Torch_executed=False,full_cold_and_custody_join_completed=False,numerically_qualified=False,full_pytorch_rewrite_complete=False)
try:
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated original comparison")
 save(R/"request-config.json",C)
 need(C["join"]==EXPECTED_JOIN,"entire independently observed new paired identities and reader")
 prior=json.loads(json.dumps(C));prior.pop("join");prior["output"]=ORIGINAL_OUTPUT;prior["comparison"]["output"]=ORIGINAL_COMPARISON_OUTPUT
 need(pin(json.dumps(prior,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode())==ORIGINAL_PAYLOAD,"whole exact original comparison request restored after two output relocations")
 need(C["comparison"]["output"]==str(R/"value-comparison"),"fresh pure comparison output within new join")
 J=C["join"];reader_raw=read(J["reader"]);need(pin(reader_raw)==J["reader_pin"],"whole actual strict paired reader")
 A=module(Path(J["reader"]),"whole_actual_triple3410_cold_admission_for_numeric_join")
 before=A.admit(J["paired_root"],J["native"],read,pin,need,expected_pair=J["pair"])
 prior_admission=Path(J["actual_admission_root"])
 original_proof=read(prior_admission/"paired-admission.json");original_summary=read(prior_admission/"report.json")
 need(pin(original_proof)==J["admission_proof"] and pin(original_summary)==J["admission_summary"] and json.loads(original_proof)==before,"entire independent actual1250-file admission reproduced")
 summary=json.loads(original_summary)
 need(summary["status"]=="PASS_COMPLETE_STRICT_ADMISSION" and summary["source"]==before["source"] and summary["native"]==before["native"] and summary["paired_report"]==J["pair"] and summary["proof"]==J["admission_proof"],"complete actual independent admission receipt")
 save(R/"paired-before.json",before)
 old_build=Path(C["comparison"]["build"]);new_build=Path(J["paired_root"])/"build"
 observed_native=read(old_build/"native-first/heptatorch");observed_source=read(old_build/"native-first/runtime.hepta")
 need(pin(observed_native)==before["native"] and pin(observed_source)==before["source"] and observed_native==read(new_build/"native-first/heptatorch")==read(new_build/"native-second/heptatorch") and observed_source==read(new_build/"native-first/runtime.hepta")==read(new_build/"native-second/runtime.hepta"),"every original observation image byte equals both actual resource-observed images and sources")
 need(set(C["files"])=={"compare.py","basis-double3395-compare.py","comparator-inverse.json"},"whole comparison source")
 for n,s in C["files"].items():
  if n.endswith(".py"):compile(s,n,"exec")
  with (R/n).open("x") as f:f.write(s)
 save(R/"config.json",C["comparison"])
 proof=json.loads(read(R/"comparator-inverse.json"));old=read(R/"basis-double3395-compare.py");new=read(R/"compare.py")
 need(pin(old)==proof["original"] and pin(new)==proof["derived"] and len(proof["edits"])==17,"whole comparator identities")
 restored=new.decode()
 for e in reversed(proof["edits"]):
  at=e["offset"];need(restored[at:at+len(e["after"])]==e["after"],"complete comparator inverse offset")
  restored=restored[:at]+e["before"]+restored[at+len(e["after"]):]
 need(restored.encode()==old,"whole original fourteen-field comparator restored")
 def block(s):return s[s.index("    comparisons, differences, rows ="):s.index("    for filename, wanted in bound.items():")]
 need(block(new.decode())==block(old.decode()).replace("native-f32-double16/actual","actual"),"every original numeric and lifecycle predicate unchanged")
 reference=Path(C["reference_root"]);rr=read(reference/"report.json")
 need(pin(rr)==C["reference_outer_pin"],"entire actual reference controller result")
 ref=json.loads(rr);need(ref["status"]=="PASS_COMPLETE_FIXED_REFERENCE16" and ref["cases"]==16 and ref["private_files"]==17467 and ref["official_members"]==12567 and ref["all_inputs_unchanged"] and ref["original_lock_and_timeouts_unchanged"] and ref["actual_complete_numerical_reference"]==C["comparison"]["reference_pin"],"complete original fixed reference provenance")
 ar=read(reference/"actual/report.json");a=json.loads(ar)
 need(pin(ar)==ref["actual_complete_custody_report"] and a["status"]=="PASS_COMPLETE_FIXED_TORCH16_RANKN_F32_CHAINS_AND_FULL_CUSTODY" and a["cases"]==16 and a["entire_before_after_custody_equal"] and a["all_inputs_unchanged"] and a["Torch_executed"],"whole original private reference custody")
 for phase,t in ref["phases"].items():
  logs=reference/phase;need(json.loads(read(logs/"terminal.json"))==t and t["started"] and t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0 and not any(t.get(k) for k in ("timed_out","forced_cleanup","cleanup_errors","execution_error","terminated_process_groups","running_descendants_after_cleanup")),"whole original source and reference processes")
  for ch in ("stdout","stderr"):need(pin(read(logs/("runner."+ch)))==dict(bytes=t[ch+"_bytes"],sha256=t[ch+"_sha256"]),"complete original reference stream")
 sup=Path(C["supervisor"]);sr=read(sup);need(pin(sr)==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole original process supervisor")
 P=module(sup,"whole_original_triple_comparison_process");logs=R/"process";logs.mkdir();argv=[sys.executable,"-I","-S","-B",str(R/"compare.py")]
 save(logs/"request.json",dict(argv=argv,cwd=str(R),timeout_seconds=900))
 t=P.execute(argv,logs,900,cwd=R,mirror_stderr=True);save(logs/"terminal.json",t);result["actual_process"]=t
 need(t["started"] and t["exit_code"] in (0,1) and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0 and not any(t.get(k) for k in ("timed_out","forced_cleanup","cleanup_errors","execution_error","terminated_process_groups","running_descendants_after_cleanup")),"complete original comparison process")
 for ch in ("stdout","stderr"):need(pin(read(logs/("runner."+ch)))==dict(bytes=t[ch+"_bytes"],sha256=t[ch+"_sha256"]),"whole comparison stream")
 cr=read(Path(C["comparison"]["output"])/"report.json");d=json.loads(cr)
 need(d["cases"]==16 and d["tensor_snapshots"]==324 and d["field_comparisons"]==4536 and len(d["rows"])==16 and all(row["forward_and_backward_completed"] for row in d["rows"]),"all324 original snapshots and4536 fields")
 need(d["original_numeric_and_lifecycle_comparator_block_unchanged"] and not d["full_cold_and_custody_join_completed"] and not d["numerically_qualified"],"comparison scope unchanged")
 for path,want in d["inputs"].items():need(pin(read(path))==want,"every complete original comparator input unchanged")
 need(read(reference/"report.json")==rr and read(reference/"actual/report.json")==ar and read(sup)==sr and all(read(R/n)==s.encode() for n,s in C["files"].items()),"all complete comparison source and reference records unchanged")
 passed=t["exit_code"]==0 and d["status"]=="PASS_ORIGINAL14_FIELDS_AND_LIFECYCLE_ONLY" and d["differences"]==[] and all(row["differing_fields"]==0 for row in d["rows"])
 after=A.admit(J["paired_root"],J["native"],read,pin,need,expected_pair=J["pair"]);save(R/"paired-after.json",after)
 need(before==after==json.loads(read(prior_admission/"paired-admission.json")) and read(J["reader"])==reader_raw and read(prior_admission/"report.json")==original_summary,"whole strict cold inputs modes products sources resources and independent proof unchanged across pure comparison")
 need(read(old_build/"native-first/heptatorch")==observed_native and read(old_build/"native-first/runtime.hepta")==observed_source,"every original executed image byte unchanged after comparison")
 result.update(full_cold_and_custody_join_completed=passed,numerically_qualified=passed,
               qualification_scope="CPU F32 rank5 and rank64 triple-matmul sixteen frozen cases only",
               source=before["source"],native=before["native"],resource_paired_report=before["report"],
               paired_before=pin(read(R/"paired-before.json")),paired_after=pin(read(R/"paired-after.json")),
               whole_original_comparison_request_inverse=True,all1250_actual_cold_inputs_reread_twice=True,
               source_and_ELF_whole_bytes_equal_old_observed_and_both_new_cold_builds=True,
               new_native_or_Torch_execution=False)
 result.update(status="PASS_COMPLETE_STRICT_COLD_CUSTODY_NUMERIC_JOIN" if passed else "FAIL_ORIGINAL14_COMPARISON",cases=16,tensor_snapshots=324,field_comparisons=4536,differences=d["differences"],comparison_report=pin(cr),whole_original_comparator_inverse=True,whole_fixed_reference_custody_bound=True,all_inputs_unchanged=True)
except BaseException:result["error"]=traceback.format_exc()
try:
 sources=[("comparison/report.json",Path(C["comparison"]["output"])/"report.json"),("native/report.json",Path(C["comparison"]["native_root"])/"report.json"),("native/complete-observations.json",Path(C["comparison"]["native_root"])/"actual/report.json"),("reference/report.json",Path(C["reference_root"])/"report.json"),("reference/source-report.json",Path(C["reference_root"])/"prepared/report.json"),("reference/complete-custody-report.json",Path(C["reference_root"])/"actual/report.json"),("reference/original-eleven-report.json",Path(C["reference_root"])/"actual/actual-provenance/report.json"),("reference/complete-numerical-reference.json",Path(C["comparison"]["reference"])),("cold/report.json",Path(C["comparison"]["build"]).parent/"report.json"),("cold/complete-paired-report.json",Path(C["comparison"]["build"])/"report.json")]
 sources.extend(("native/cases/%03d.json"%i,Path(C["comparison"]["native_root"])/"actual"/("%03d"%i)/"report.json") for i in range(16))
 records={}
 for name,path in sources:
  raw=read(path);records[name]=dict(source=str(path),content=raw.decode("utf-8"),**pin(raw))
 payload=(json.dumps(dict(schema="heptatorch.triple3410.complete-original-reports.v1",files=records),sort_keys=True,separators=(",",":"),ensure_ascii=False)+"\n").encode()
 packed=gzip.compress(payload,mtime=0)
 with (R/"complete-reports.json.gz").open("xb") as f:f.write(packed)
 need(gzip.decompress(read(R/"complete-reports.json.gz"))==payload and all(pin(read(p))=={k:records[n][k] for k in ("bytes","sha256")} for n,p in sources),"entire original report archive and source bytes unchanged")
 manifest=dict(schema="heptatorch.triple3410.complete-original-reports.transfer.v1",files={n:{k:r[k] for k in ("source","bytes","sha256")} for n,r in records.items()},archive=pin(packed),payload=pin(payload),reports=len(records),all_original_report_bytes_preserved=True,all_command_frame_files_included=False,native_or_Torch_reexecuted=False)
 save(R/"archive-manifest.json",manifest);result["complete_original_reports_archive"]=pin(packed);result["archive_manifest"]=pin(read(R/"archive-manifest.json"));result["original_reports_preserved"]=len(records)
except BaseException:result["archive_error"]=traceback.format_exc()
save(R/"report.json",result);print(json.dumps({k:result.get(k) for k in ("status","cases","tensor_snapshots","field_comparisons","differences","complete_original_reports_archive","error","archive_error")}),flush=True)
raise SystemExit(int(result["status"]!="PASS_COMPLETE_STRICT_COLD_CUSTODY_NUMERIC_JOIN" or "archive_error" in result))
