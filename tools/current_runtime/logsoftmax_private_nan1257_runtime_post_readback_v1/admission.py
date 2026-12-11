#!/usr/bin/env python3
"""Admit exact frozen v4 native records and call its unchanged qualifier after JSON serialization."""
import ast,hashlib,json,stat,sys,types
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");ROOT=B/"HeptaTorch";HERE=Path(__file__).resolve().parent
Q=ROOT/"tools/current_runtime/logsoftmax_private_nan1257_runtime_qualification_v4"
NATIVE=B/"logsoftmax1257-original462-runtime-unknown-suffix-v4/native"
OLD=NATIVE.parent
BUILD=B/"logsoftmax-private-nan1257-native-v2/full-native-build"
SOURCE="7b29179f6f56c95f7cc05a2090e3574ba12f927507cb4f1f9a9afc07871ff51e"
IMAGE="0c748a2ac78b4d397fc779b8a49e4551640ca057f2108362889b6524bb50da05"
BUILD_SHA="5340b2bbbf9d7c6ce26b6b5b07d7e93ff79da7305129636d8084a329af4a678d"
RUN_SHA="45355325128cc20327d04612bc88bf837cbe51f1e281cca334267fbeb122e59a"
RUNTIME_CONTRACT="972fe9bff20d90873e4d6303ce1ffdefceeaed24d5f568193ac6402b114607d4"
REPORT_SHA="56b13f01a71a3b287a7c5c59e841d27db9c4f63d09586afdbac3770e03d0c9ff"
PROCESS_SHA="28f8ba138833ad568c2f908a9ebf360ac4c41ebd655e7367e19be840769586c0"
MASTER_SHA="73d7ee73c4699a357905fda252d0b7af1fe03303797407d33d84d5aa90f63d46"
FAILURE_SHA="abf19cfdbffdc6e6b6205e72ae9b7b3143e608bd673c69d9a0c2af020f24fa7d"
OLD_JOB="1a2671b950a-10ced-ad5c"
OLD_AUTHORITY_SHA="42efd6bf12a4f335fc53e7743d5049e530482b20d2843d5cc66a7225b074ca98"
DIAG=B/"logsoftmax1257-runtime-report-serialization-diagnosis-v2"
DIAG_JOB="1a26731c95c-10ced-ae2e"
DIAG_SHA="a7e9c93f64bd3d303fb64a096e7862c9eae69d3d6a689fc1ca602aaa41107d63"
DIAG_AUTHORITY_SHA="9e93aadc306184bca1f1221d4703d7866929b54f9e9ea972a8e60014e90a5fae"
SRC=B/"logsoftmax1257-runtime-unknown-suffix-source-v4"
SRC_JOB="1a26716db2d-10ced-ad27"
SRC_SHA="751e6408c0eb84695e30cdb2a5ff1f413db144623f3ce31984b83ab1483e862f"
SRC_AUTHORITY_SHA="07ed7e92508999127f3b8da92ced5e1267e017b484a6e0942dad0b221c1b6999"
LOCAL={"admission.py","read_record.py","source_controls.py","invocation.json","README.md","origin/run.py","origin/source-contract.json"}
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise ValueError("post-readback: "+message)
def encode(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
class Bound:
 def __init__(self):self.files={}
 def bind(self,path,pin=None):
  path=Path(path).absolute();a=path.lstat()
  need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not path.is_symlink(),"regular single-link physical input")
  raw=path.read_bytes();b=path.lstat()
  key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
  need(key(a)==key(b)and len(raw)==a.st_size,"complete stable physical read")
  row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(a.st_mode))
  need(pin is None or row["sha256"]==pin,"whole exact physical SHA: "+str(path))
  need(str(path)not in self.files or self.files[str(path)]==row,"one immutable physical input")
  self.files[str(path)]=row;return raw
 def finish(self):
  for path,row in list(self.files.items()):need(self.bind(path,row["sha256"])is not None,"all actual input bytes unchanged")
def exact_contract(c):
 expected=dict(schema="heptatorch.logsoftmax1257.separate-frozen-post-readback.v1",
  source_sha256=SOURCE,functions=1257,native_sha256=IMAGE,build_sha256=BUILD_SHA,
  original_directory=str(Q),original_run_sha256=RUN_SHA,original_contract_sha256=RUNTIME_CONTRACT,
  original_native_report_sha256=REPORT_SHA,original_native_report_bytes=13486764,
  original_failed_controller_job_id=OLD_JOB,original_failed_controller_reclassified=False,
  original_integrated_1800_gate_pass_claimed=False,separate_post_reader_timeout_seconds=1800,
  original_runtime_timeout_seconds=1800,original_reference_timeout_seconds=300,
  frozen_qualify_and_all_comparators_unchanged=True,report_loaded_from_original_JSON_bytes=True,
  report_fields_modified=False,source_profile_freshly_recomputed=True,source_proof_acceptance_cached=False,
  native_executed=False,Torch_executed=False,compiler_executed=False,
  cases=462,native_sessions=465,actual_autograd_cases=243,protocol_controls=37,allocation_recoveries=3)
 need(type(c)is dict and set(c)==set(expected)|{"local_inputs"},"entire explicit contract field set")
 for k,v in expected.items():need(type(c[k])is type(v)and c[k]==v,"exact contract "+k)
 need(type(c["local_inputs"])is dict and set(c["local_inputs"])==LOCAL,"entire source census")
 for n,pin in c["local_inputs"].items():need(type(pin)is str and len(pin)==64 and all(x in"0123456789abcdef"for x in pin),"complete local source pin")
 need(c["local_inputs"]["origin/run.py"]==RUN_SHA and c["local_inputs"]["origin/source-contract.json"]==RUNTIME_CONTRACT,"whole unchanged frozen source copies")
 return c
def unpack(value):
 need(type(value)is dict and value["isError"]is False and value["structuredContent"]is None
  and len(value["content"])==1 and value["content"][0]["type"]=="text","original complete H result")
 return json.loads(value["content"][0]["text"])
def authority(a,job,state,code):
 need(a["schema"]=="heptatorch.actual-h-terminal-and-output-original-text.v1"and a["job_id"]==job,"exact actual authority wrapper")
 s,o=unpack(a["terminal"]),unpack(a["output"])
 need(s["job_id"]==o["job_id"]==job and s["state"]==state and type(s["exit_code"])is int and s["exit_code"]==code
  and s["output_complete"]is True and s["output_durable"]is True and s["terminal_publication_confirmed"]is True
  and s["timed_out"]is False and s["cancelled"]is False and s["automatic_retry"]is False,"real exact terminal without timeout/retry")
 streams={}
 for name in("stdout","stderr"):
  x=o[name];raw=bytes.fromhex(x["bytes_hex"])
  need(x["offset"]==0 and x["eof"]is True and x["next_offset"]==x["size"]==len(raw)
   and s["log_bytes"][name]["seen"]==s["log_bytes"][name]["stored"]==len(raw)
   and s["log_synced"][name]is True and s["log_truncated"][name]is False and s["log_errors"][name]is None,"whole original stream "+name)
  streams[name]=raw
 need(streams["stderr"]==b"","clean original H stderr")
 return streams
def native_admission(r):
 exact=dict(schema="heptatorch.forward-nograd.native.v1",group="forward_nograd",status="PASS",
  source_sha256=SOURCE,native_sha256=IMAGE,actual_build_sha256=BUILD_SHA,runtime_source_contract_sha256=RUNTIME_CONTRACT,
  cases=462,expected_cases=462,native_executed=True,Torch_executed=True,compiler_executed=False,
  all_inputs_unchanged=True,host_expected_values_computed=False,original_reference_modified=False,
  allow_unverified_local=False,production_oracle_qualified=True,full_installation_provenance_verified=True,
  frames=12108,owner_reads=3609,mapping_reads=30,checks=48630)
 for k,v in exact.items():need(type(r[k])is type(v)and r[k]==v,"original actual native field "+k)
 need(r["failures"]==[] and len(r["results"])==465 and all(x["status"]=="PASS"for x in r["results"]),"every original session actually passed")
 need(r["totals"]==dict(frames=12108,owner_reads=3609,mapping_reads=30,checks=48630),"all original native totals")
 ordinary=r["results"][:462];extra=r["results"][462:]
 need(sum(x["result"]["gradient_checked"]for x in ordinary)==243 and sum(x["result"]["controls"]for x in ordinary)==37
  and len(extra)==3 and all(x["result"]["actual_allocation_failures"]==1 and x["result"]["identical_request_recovered"]is True for x in extra),"original backward/protocol/OOM actual denominators")
 d=r["source_input_diagnostics"]
 need(d["closed"]is True and d["input_nodes_executed"]==48 and d["source_verifications_actually_executed"]==56
  and d["source_proof_cache_used"]is False and d["cross_profile_cache_used"]is False
  and len(d["full_transaction_file_identity"])==1445
  and all(type(x)is list and len(x)==7 and all(type(v)is str for v in x)for x in d["full_transaction_file_identity"].values()),
  "actual serialized full diagnostic identities retained as recorded")
 return r
def process_admission(p):
 expected_argv=["/home/qq/heptatorch-work/20261210-96be4b2d/native-activation-oracle-v1/python-base/bin/python3.12","-I","-S","-B",str(Q/"run.py"),"--build-directory",str(BUILD),
  "--expected-build-sha256",BUILD_SHA,"--torch-python",str(B/"parallel-v3/oracle/bin/python"),
  "--expected-runtime-contract-sha256",RUNTIME_CONTRACT,"--output",str(NATIVE)]
 need(p["argv"]==expected_argv and p["started"]is True and type(p["exit_code"])is int and p["exit_code"]==1
  and p["timeout_seconds"]==1800 and 0<p["elapsed_seconds"]<1800
  and p["stdout_EOF"]is True and p["stderr_EOF"]is True and p["forced_cleanup"]is False
  and p["cleanup_errors"]==[] and p["terminated_process_groups"]==[] and p["running_descendants_after_cleanup"]==[]
  and not p.get("timed_out")and not p.get("error")and not p.get("execution_error")
  and p["stdout_bytes"]==879 and p["stdout_sha256"]=="6d4f1b1941fc3399577eecd2813e62057a9e3451617539df2c4773da63a6b7dc"
  and p["stderr_bytes"]==0 and p["stderr_sha256"]==sha(b""),"actual original failed integrated runtime receipt preserved")
 return p
def failure_admission(f,m):
 need(f["status"]=="FAIL"and f["error"]=="unchanged original native report"
  and "proof=qualify(report,ROOT,build" in f["traceback"]
  and "report==json.loads(inputs.bind(output/'report.json'))"in f["traceback"],"only the actual recorded whole-report identity failure")
 need(m["status"]=="FAIL"and m["runtime_command_started"]is True and m["new_cold_started"]is False
  and m["stage"]=="original462-reference-native-and-complete-pure-inside1800"
  and m["error"]["type"]=="ValueError"
  and m["error"]["message"]=="original complete runtime suite and replay really finished within1800","actual old controller failure remains failure")
def diagnosis_admission(d):
 exact=dict(status="PASS_READ_ONLY_CAUSE_COMPLETE_TUPLE_TO_JSON_IDENTITY_ONLY",
  source_sha256=SOURCE,native_sha256=IMAGE,original_native_report_sha256=REPORT_SHA,
  actual_native_cases=462,actual_native_sessions=465,actual_autograd_cases=243,actual_protocol_controls=37,
  actual_allocation_recoveries=3,actual_tuple_identity_count=1445,physical_inputs=1445,
  complete_original_report_canonical_bytes_equal=True,entire_original_session_observations_equal=True,
  whole_original_native_report_other_fields_equal=True,source_input_transaction_read_function_executed=True,
  physical_inputs_unchanged=True,actual_old_physical_replay_failed=True,old_failure_reclassified=False,
  full800_reexecuted=False,native_executed=False,Torch_executed=False,
  tuple_to_array_only_path="source_input_diagnostics.full_transaction_file_identity")
 for k,v in exact.items():need(type(d[k])is type(v)and d[k]==v,"complete read-only diagnosis "+k)
 return d
def framework(bind,contract_pin):
 raw=bind(HERE/"source-contract.json",contract_pin);c=exact_contract(json.loads(raw))
 need(encode(c)==raw,"canonical complete contract")
 files={n:bind(HERE/n,pin)for n,pin in c["local_inputs"].items()}
 original=bind(Q/"run.py",RUN_SHA);oc=bind(Q/"source-contract.json",RUNTIME_CONTRACT)
 need(files["origin/run.py"]==original and files["origin/source-contract.json"]==oc,"complete frozen production bytes exactly retained")
 q=json.loads(oc)
 for n,pin in q["local_inputs"].items():bind(Q/n,pin)
 invocation=json.loads(files["invocation.json"])
 need(invocation["original_run_sha256"]==RUN_SHA and invocation["original_contract_sha256"]==RUNTIME_CONTRACT
  and invocation["modified_original_functions"]==[] and invocation["original_module_globals_modified"]is False
  and invocation["original_native_main_called"]is False and invocation["report_fields_modified"]is False
  and invocation["original_in_memory_call"]=="qualify(report,ROOT,build,args.expected_build_sha256,output,replay_inputs,args.allow_unverified_local)"
  and invocation["new_call"]=="frozen.qualify(report,frozen.ROOT,guard.BUILD,guard.BUILD_SHA,guard.NATIVE,inputs,False)",
  "explicit whole original unchanged qualifier invocation boundary")
 tree=ast.parse(original)
 qnode=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="qualify")
 qbytes=ast.get_source_segment(original.decode(),qnode).encode()
 need(invocation["whole_qualify_function_sha256"]==sha(qbytes),"every complete qualifier/comparator byte unchanged")
 src=json.loads(bind(SRC/"report.json",SRC_SHA))
 sa=authority(json.loads(bind(SRC/"actual-terminal-and-output.json",SRC_AUTHORITY_SHA)),SRC_JOB,"succeeded",0)
 need(src["status"]=="PASS_ORIGINAL462_EXPLICIT_UNKNOWN65535_SOURCE_ONLY"and src["new_refusals"]==79
  and src["parent_refusals"]==188 and len(src["refusals"])==79 and src["parent_positive_controls"]==3
  and len(src["packet_comparisons"])==15 and src["runtime_source_contract_sha256"]==RUNTIME_CONTRACT
  and src["whole_original_native_inverse"]is True and src["whole_original_runner_inverse"]is True,"actual complete previous source controls")
 summary=json.loads(sa["stdout"])
 need(summary=={k:src[k]for k in("new_refusals","parent_refusals","seconds","source_sha256","status")},"actual complete source terminal report identity")
 return c,original
def evidence(bind):
 streams=authority(json.loads(bind(OLD/"actual-terminal-and-output.json",OLD_AUTHORITY_SHA)),OLD_JOB,"failed",1)
 process=process_admission(json.loads(bind(OLD/"actual-process.json",PROCESS_SHA)))
 for name in("stdout","stderr"):
  raw=bind(OLD/("execution/runner."+name),process[name+"_sha256"])
  need(len(raw)==process[name+"_bytes"],"whole original actual process stream "+name)
 f=json.loads(bind(NATIVE/"physical-qualification.json",FAILURE_SHA));m=json.loads(bind(OLD/"report.json",MASTER_SHA))
 failure_admission(f,m)
 raw=bind(NATIVE/"report.json",REPORT_SHA);need(len(raw)==13486764,"whole original report bytes")
 report=native_admission(json.loads(raw))
 d=diagnosis_admission(json.loads(bind(DIAG/"report.json",DIAG_SHA)))
 da=authority(json.loads(bind(DIAG/"actual-terminal-and-output.json",DIAG_AUTHORITY_SHA)),DIAG_JOB,"succeeded",0)
 ds=json.loads(da["stdout"])
 need(ds["report_sha256"]==DIAG_SHA and ds["status"]==d["status"],"complete diagnostic stdout identity")
 return report
def original_module(raw):
 need(sha(raw)==RUN_SHA,"entire original module before direct execution")
 name="frozen_logsoftmax1257_v4_pure_only_post_reader"
 m=types.ModuleType(name);m.__file__=str(Q/"run.py");sys.modules[name]=m
 exec(compile(raw,m.__file__,"exec",dont_inherit=True,optimize=0),m.__dict__)
 need(m.ADMISSION_DIRECTORY==Q and m.ROOT==ROOT,"unchanged original module path and globals")
 return m
