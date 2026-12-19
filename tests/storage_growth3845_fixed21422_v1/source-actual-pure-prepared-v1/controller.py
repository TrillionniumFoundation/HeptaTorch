import hashlib,importlib.util,json,os,sys,traceback
from pathlib import Path
ROOT=Path("/tmp/HeptaTorch-storage-growth3845-fixed21422-complete-replay-H-v1")
SOURCE=Path("/tmp/HeptaTorch-storage-growth3845-fixed21422-pure-H-v1")
INDEX=dict(bytes=11960,sha256="2fde524797dd6635610e7aceadc38bba77b2872c4898d4cc27f1764d225d9a33")
SOURCE_PROOF=dict(bytes=20221,sha256="56c430059ac5948df439c5a7ed023939d09c2451544a52f54a04a8f456e5f607")
SUPERVISOR=Path("/tmp/HeptaTorch-storage-growth3845-original-controls-H-v1/control-package/basis-process.py")
SP=dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:f.write(b)
    p.chmod(0o644);need(p.read_bytes()==b,"whole newly saved original record")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"original isolated pure controller")
os.umask(0o022)
need(pin(SUPERVISOR.read_bytes())==SP and pin((SOURCE/"package/source-index.json").read_bytes())==INDEX,"full frozen original supervisor and source")
raw=(SOURCE/"source-actual/report.json").read_bytes();need(pin(raw)==SOURCE_PROOF,"whole actual source/custody gate")
p=json.loads(raw);need(p["status"]=="PASS_COMPLETE_SOURCE_AND80_REFERENCE_CAPTURE_WITH8_ROW_CONTROLS"
 and p["audit"]==dict(process_attempts=0,Torch_import_attempts=0)and len(p["controls"])==8,"all original source gate predicates")
ROOT.mkdir(parents=True,exist_ok=False)
save(ROOT/"original-source-proof.json",raw)
spec=importlib.util.spec_from_file_location("fixed21422_complete_original_supervisor",SUPERVISOR)
P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
argv=[sys.executable,"-I","-S","-B",str(SOURCE/"package/run.py"),"--source-index-sha256",INDEX["sha256"],
 "--native-root","/tmp/HeptaTorch-storage-growth3845-integer-H-v1/actual",
 "--protocol-root","/tmp/HeptaTorch-storage-growth3845-protocol-H-v1/actual",
 "--binary","/tmp/HeptaTorch-storage-growth3845-paired-native-H-v1/actual/native/native-first/heptatorch",
 "--admission","/tmp/HeptaTorch-storage-growth3845-complete-admission-H-v1/actual/admission.json",
 "--admission-sha256","eb0f27ccfc453aaabae40ae87f8836bb04392dc519391d4f1793ac5ff5ef8433",
 "--official-anchor",str(SOURCE/"official-wheel-members.json"),
 "--reference-root","/tmp/HeptaTorch-storage-growth3845-fixed-reference-restoration-H-v1/restored-v1/originals/reference",
 "--reference-transfer","/tmp/HeptaTorch-storage-growth3845-fixed-reference-restoration-H-v1/restored-v1/binding.json",
 "--reference-transfer-sha256","f60d25a895209c79f541708965863ed32a0f8f8329fbfab51dbe03d0789d5879",
 "--output",str(ROOT/"actual")]
save(ROOT/"request.json",js(dict(argv=argv,cwd=str(ROOT),timeout_seconds=7200,original_supervisor=SP,
 source_index=INDEX,complete_source_proof=SOURCE_PROOF,native_reexecuted=False,Torch_executed=False)))
control=ROOT/"control";control.mkdir()
report=dict(status="FAIL_COMPLETE_FIXED21422_PURE_REPLAY",source_index=INDEX,source_proof=SOURCE_PROOF,
 original_full_matrix_budget_seconds=7200,native_reexecuted=False,Torch_executed=False)
try:
    terminal=P.execute(argv,control,7200,cwd=ROOT,mirror_stderr=False);report["terminal"]=terminal
    need(terminal["started"]and terminal["exit_code"]==0 and terminal["stdout_EOF"]and terminal["stderr_EOF"]and terminal["stderr_bytes"]==0
      and not any(terminal.get(k)for k in("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),
      "entire original pure phase resource contract")
    raw=(ROOT/"actual/report.json").read_bytes();actual=json.loads(raw)
    need(actual["status"]=="PASS_COMPLETE21422_FIXED_TORCH_AND_EXPLICIT_PROTOCOL_SAVED_NATIVE_REPLAY"
      and actual["audit"]==dict(process_attempts=0,Torch_import_attempts=0)
      and actual["counts"]["cases"]==21422 and actual["counts"]["geometries"]==1666
      and actual["counts"]["success"]==14758 and actual["counts"]["rejected"]==6664
      and actual["numerical_frames"]==13328 and actual["owner_observations"]==51646 and actual["complete_snapshot_fields"]==17,
      "complete fixed reference and every actual saved public result")
    report.update(status="PASS_COMPLETE_FIXED21422_ACTUAL_NATIVE_SAVED_FRAME_REPLAY",actual_report=pin(raw),
      original_inputs=21422,geometries=1666,numerical_frames=13328,full_snapshot_comparisons=24754,
      unchanged_protocol_refusals=109,explicit_float_domain_changes=31)
except BaseException:report["traceback"]=traceback.format_exc()
save(ROOT/"report.json",js(report));print(json.dumps({k:v for k,v in report.items()if k not in("terminal","traceback")},sort_keys=True),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS_")else 1)
