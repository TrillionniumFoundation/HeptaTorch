"""Hydrate the published joint source and run its complete HIA admission."""
import gzip,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def read(path):
 path=Path(path);a=path.lstat()
 need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"ordinary input "+str(path))
 raw=path.read_bytes();b=path.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable input "+str(path))
 return raw
def save(path,value):
 with Path(path).open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def write(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as f:f.write(raw)
 path.chmod(0o644)
C=json.load(sys.stdin);os.umask(0o022);root=Path(C["output"]);root.mkdir(parents=True,exist_ok=False)
report={"schema":"heptatorch.joint-training3471.actual-source.v1","status":"FAIL_RETAINED","native_application_executed":False,"native_compilation_executed":False,"Torch_executed":False,"numerical_qualification_transferred":False,"full_pytorch_rewrite_complete":False}
try:
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source execution")
 save(root/"request-config.json",C);repo=root/"repository";repo.mkdir()
 need(len(C["files"])==68 and set(C["files"])==set(C["pins"]),"complete published source and builder population")
 inputs={}
 for name,content in C["files"].items():
  relative=Path(name);need(not relative.is_absolute() and ".." not in relative.parts,"contained source")
  raw=content.encode();need(pin(raw)==C["pins"][name],"complete published bytes "+name)
  target=repo/relative;write(target,raw);need(read(target)==raw,"published input readback")
  inputs[str(target)]=pin(raw)
 parent=Path(C["parent"]);need(pin(read(parent))==C["parent_pin"],"entire immutable Adam parent");inputs[str(parent)]=C["parent_pin"]
 sup=Path(C["supervisor"]);sup_raw=read(sup);need(pin(sup_raw)==C["supervisor_pin"],"entire original process helper");inputs[str(sup)]=pin(sup_raw)
 spec=importlib.util.spec_from_file_location("joint3471_original_process",sup);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
 logs=root/"source-process";logs.mkdir()
 argv=[sys.executable,"-I","-S","-B",str(repo/"tools/current_runtime/joint_training3471_v1/compose.py"),"--parent",str(parent),"--repository",str(repo),"--output",str(root/"source-v1")]
 save(logs/"request.json",{"argv":argv,"cwd":str(root),"timeout_seconds":600})
 terminal=P.execute(argv,logs,600,cwd=root,mirror_stderr=True);save(logs/"terminal.json",terminal);report["process"]=terminal
 for channel in ("stdout","stderr"):
  need(pin(read(logs/("runner."+channel)))=={"bytes":terminal[channel+"_bytes"],"sha256":terminal[channel+"_sha256"]},"complete process stream "+channel)
 need(terminal["started"] and terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr_bytes"]==0 and not any(terminal.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"complete source process")
 source=read(root/"source-v1/aggregate.hepta");proof_raw=read(root/"source-v1/source-admission.json");proof=json.loads(proof_raw);overlay=read(root/"source-v1/overlay.hepta")
 need(pin(source)==C["source"] and proof["source"]==C["source"] and proof["status"]=="PASS_COMPLETE_JOINT_TRAINING_SOURCE_ONLY" and proof["functions"]==3471,"exact complete joint source")
 for field in ("whole_candidate_to_joint3466_inverse","whole_candidate_to_class_index3432_inverse","all3471_original_SSA_checks","whole_previous_joint_producer_reexecuted","both_original_and_corrected_loss_producers_reexecuted","complete_rankn_and_I64_implementations_retained","all_inputs_unchanged"):
  need(proof[field] is True,"complete corrected admission "+field)
 old_proof=proof["original_joint_source_proof"]
 for field in ("whole_candidate_to_joint3444_inverse","whole_candidate_to_rankn3449_inverse","all3466_original_SSA_checks","original_joint_and_rankn_producers_reexecuted","complete_rankn_report_and_original_bodies_reproduced","all_inputs_unchanged"):
  need(old_proof[field] is True,"complete predecessor admission "+field)
 need(proof["original_SSA_ceiling"]==2047 and proof["highest_SSA_slot"]==1504,"original SSA capacity")
 for owner,field,count in ((old_proof["original_joint_source_proof"],"original_class_index_corruption_controls",9),(old_proof["original_joint_source_proof"],"joint_integration_corruption_controls",3),(old_proof,"joint_integration_corruption_controls",3),(proof,"corrected_loss_corruption_controls",14),(proof,"joint_corruption_controls",3)):
  need(len(owner[field])==count and all(x["status"]=="REJECTED" for x in owner[field]),"complete original negative controls "+field)
 need(all(pin(read(path))==want for path,want in inputs.items()),"all complete source inputs unchanged")
 packed_proof=gzip.compress(proof_raw,mtime=0)
 write(root/"source-v1/source-admission.json.gz",packed_proof)
 need(gzip.decompress(read(root/"source-v1/source-admission.json.gz"))==proof_raw,"whole compressed source proof readback")
 save(root/"complete-inputs.json",inputs)
 report.update(status="PASS_COMPLETE_JOINT_SOURCE_EXECUTION",source_ref=C["source_ref"],source=pin(source),source_proof=pin(proof_raw),source_proof_gzip=pin(packed_proof),overlay=pin(overlay),functions=3471,all_inputs_unchanged=True,complete_input_count=len(inputs),complete_inputs=pin(read(root/"complete-inputs.json")))
except BaseException:report["error"]=traceback.format_exc()
save(root/"report.json",report)
print(json.dumps({k:report.get(k) for k in ("status","source","functions","source_proof","error")}),flush=True)
raise SystemExit(int(report["status"]!="PASS_COMPLETE_JOINT_SOURCE_EXECUTION"))
