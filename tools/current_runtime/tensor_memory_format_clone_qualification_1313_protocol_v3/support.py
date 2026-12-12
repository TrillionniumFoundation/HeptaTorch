#!/usr/bin/env python3
"""Strict explicit continuation; old failed1190 job is never reclassified."""
from pathlib import Path
import ast,hashlib,importlib.util,json,stat,sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
B=ROOT.parent
OLDQ=ROOT/"tools/current_runtime/tensor_memory_format_clone_qualification_1313_v1"
OLD=B/"tensor-memory-format-clone1313-qualification-v1/native"
OLD_CONTRACT="65ddf23a8b8e7a778e363fb2d928e508a20c3b9233382e0844abd85e969102bb"
OLD_SUPPORT="f7cf1134b10545bc0023787cc7a33b7b5e6a9d718180f6899c809708f2a43992"
OLD_GATE="c3f13ada053f92a0b8f7b5123f7e5f91094d4041937bb4cb6a1915718670ff63"
NEW_GATE="36787efbaff8a73d336e809003875e4ddf5c85a1562355dda70b76e1aff9bd1e"
OLD_JOB="1a267b8c209-10ced-b40b"
OLD_AUTHORITY=B/"tensor-memory-format-clone1313-qualification-v1/actual-native-terminal-and-output-v1.json"
OLD_AUTHORITY_SHA="207d4162bf60e35233cfec655323c067d6283efdc03d22dcbae3bd70113dfa45"
DOC=ROOT/"tools/tensor_objects/PROTOCOL.md"
DOC_SHA="b4ca3270047c404a3ec01193093f60a025eb83ebcbebba2d05bbe52b70a4e757"
OLD_NATIVE_BUDGET=10800
NEW_PROTOCOL_BUDGET=900
PURE_BUDGET=7200
ORIGINAL_COUNTS=dict(cases=1190,success=840,rejected=350,backward_calls=240,output_mutations=840,release_checks=1190)
def need(v,m):
 if not v:raise AssertionError(m)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load_base():
 path=OLDQ/"support.py";raw=path.read_bytes();need(sha(raw)==OLD_SUPPORT,"whole frozen previous support")
 spec=importlib.util.spec_from_file_location("clone143_original1313_support",path);s=importlib.util.module_from_spec(spec);sys.modules[spec.name]=s
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),s.__dict__);return s
def check_contract(c):
 need(c["schema"]=="heptatorch.clone143-protocol-expectation-continuation.v2"
  and c["original_directory"]==str(OLDQ) and c["original_contract_sha256"]==OLD_CONTRACT
  and c["original_native_directory"]==str(OLD) and c["original_job_id"]==OLD_JOB
  and c["original_job_state"]=="failed" and c["original_job_exit_code"]==1
  and c["source_sha256"]=="95b74ae1bf719b74bbfd4255ce4801382589382a7d447cf5bac48647d40d9cce"
  and c["functions"]==1313 and c["native_sha256"]=="2e71410806e012f63962b87922811460915d9f10aa18580ee967ff245ed1d877"
  and c["build_sha256"]=="45935011405a552542984c55d695d05e34ec7d8fc310f9f4eabdcbc63818a843"
  and c["original_counts"]==ORIGINAL_COUNTS and c["original_cases_reexecuted"] is False
  and c["new_native_protocol_controls"]==10 and c["old_partial_protocol_frames"]==4
  and c["historical_failure_must_remain_failed"] is True and c["pure_replays_all_original_cases"] is True
  and c["public_error_convention"]==dict(path=str(DOC),sha256=DOC_SHA,invalid_argument_status=7)
  and c["budgets"]==dict(original_native_total_seconds=OLD_NATIVE_BUDGET,new_protocol_max_seconds=NEW_PROTOCOL_BUDGET,pure_seconds=PURE_BUDGET)
  and c["no_new_build"] is True and c["qualification_transferred"] is False,"strict continuation identities, original cases, public convention and budget")
def inverse(s,c,bind):
 d=json.loads(bind(HERE/"derivation.json",c["local_inputs"]["derivation.json"]))
 need(d["old_gate_sha256"]==OLD_GATE and d["new_gate_sha256"]==NEW_GATE and len(d["edits"])==2
  and d["original_1190_case_or_predicate_changes"] is False and d["production_HIA_changed"] is False
  and d["public_protocol"]==c["public_error_convention"],"two documented extra-protocol expectation changes only")
 old=bind(OLDQ/"gate.py",OLD_GATE);new=bind(HERE/"gate.py",NEW_GATE)
 need(old==bind(HERE/"origin/gate.py",OLD_GATE),"whole failed gate preserved")
 restored=new
 for e in reversed(d["edits"]):
  a=e["after"].encode();b=e["before"].encode();need(restored.count(a)==1,"unique whole gate inverse");restored=restored.replace(a,b,1)
 need(restored==old,"complete original gate byte inverse")
 for name,row in d["framework"].items():
  restored=bind(HERE/name,row["after_sha256"])
  for e in reversed(row["edits"]):
   left=e["after"].encode();right=e["before"].encode();need(restored.count(left)==1,"unique entire framework inverse")
   restored=restored.replace(left,right,1)
  need(restored==bind(HERE/"origin"/name,row["before_sha256"]),"whole original producer/reader framework inverse")
 def funcs(raw):
  tree=ast.parse(raw);lines=raw.splitlines(keepends=True)
  return {n.name:b"".join(lines[n.lineno-1:n.end_lineno])for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
 before,after=funcs(old),funcs(new)
 need(before.keys()==after.keys()and[n for n in before if before[n]!=after[n]]==["protocol"],"all original numerical/layout/Owner/refusal350/release functions unchanged")
 for name,pin in d["original_modules"].items():
  need(bind(HERE/"origin"/name,pin)==bind(OLDQ/name,pin),"whole original module preserved")
 return d
def authority(s,envelope,job,expected_state,expected_exit,budget,expected_script):
 need(envelope["schema"]=="heptatorch.actual-h-terminal-and-output-original-text.v1" and envelope["job_id"]==job,"complete original H envelope")
 t=s.unpack_tool(envelope["terminal"]);launch=s.unpack_tool(envelope["launch"]);request=envelope["launch_arguments"];j=launch["job"]
 need(t["job_id"]==j["id"]==job and t["state"]==expected_state and t["exit_code"]==expected_exit
  and t["output_complete"] is t["output_durable"] is t["terminal_publication_confirmed"] is True
  and t["timed_out"] is t["cancelled"] is False,"original authoritative state, never inferred from report")
 need(j["launch_state"]=="launched" and j["launch_error"] is None and request["host"]=="ai395"
  and request["executable"]==str(s.B/"parallel-v3/oracle/bin/python") and j["executable"]==request["executable"]
  and request["cwd"]==j["cwd"]==str(s.ROOT) and request["args"]==j["args"]
  and request["idempotency_key"]==j["idempotency_key"] and request["timeout_seconds"]==budget
  and request["env"]==dict(ATEN_CPU_CAPABILITY="avx2",MKL_NUM_THREADS="1",OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",PYTHONDONTWRITEBYTECODE="1")
  and request["cpu_quota_percent"]==100 and request["memory_max_bytes"]==4294967296,"exact isolated launch environment and budget")
 args=request["args"]
 need(args[:2]==["-I","-B"] and args[2]==str(expected_script)
  and args[args.index("--oracle-lock")+1]==str(s.B/"parallel-v3/strict-oracle.lock"),"exact producer and paired original oracle lock")
 pages=envelope.get("output_pages",[envelope["output"]]if"output"in envelope else []);need(pages,"all output pages")
 positions={"stdout":0,"stderr":0};raws={"stdout":b"","stderr":b""}
 for page in pages:
  o=s.unpack_tool(page);need(o["job_id"]==job,"original output job")
  for channel in positions:
   r=o[channel];raw=bytes.fromhex(r["bytes_hex"])
   need(r["offset"]==positions[channel] and r["next_offset"]==positions[channel]+len(raw)
    and r["size"]==len(raw) and r["text"]==raw.decode(),"complete original stream byte extent and encoding")
   positions[channel]=r["next_offset"];raws[channel]+=raw
 for channel in positions:
  need(t["log_bytes"][channel]==dict(seen=positions[channel],stored=positions[channel])
   and t["log_synced"][channel] is True and t["log_truncated"][channel] is False
   and t["log_errors"][channel] is None and o[channel]["eof"] is True,"complete durable stdout/stderr EOF")
 elapsed=t["at_unix_ms"]-j["created_unix_ms"]
 need(type(elapsed)is int and 0<=elapsed<=budget*1000,"entire H elapsed within original budget")
 return dict(terminal=t,request=request,raws=raws,elapsed_milliseconds=elapsed)
def old_failure(s,bind):
 receipt=authority(s,json.loads(bind(OLD_AUTHORITY,OLD_AUTHORITY_SHA)),OLD_JOB,"failed",1,OLD_NATIVE_BUDGET,OLDQ/"qualify.py")
 need(receipt["elapsed_milliseconds"]==79410,"original failed elapsed79.410seconds")
 stdout,stderr=receipt["raws"]["stdout"],receipt["raws"]["stderr"]
 need(len(stdout)==5706 and len(stderr)==1770 and b"AssertionError: (7, 1)"in stderr,"full historical failed stderr")
 emitted=[json.loads(x)for x in stdout.splitlines()]
 need(len(emitted)==80 and [r["stage"]for r in emitted[:3]]==["eleven-original-provenance-checks-passed","before-installed-wheel-capture","after-installed-wheel-capture"]
  and [r["stage"]for r in emitted[-2:]]==["before-final-installed-wheel-capture","after-final-installed-wheel-capture"],"all five original strict custody progress records retained")
 for index in(0,1,2,78,79):
  r=emitted[index];need(r["pid"]==3372453 and set(r["memory"])=={"MemAvailable","Shmem","VmHWM","VmRSS","VmSize"}
   and all(type(v)is str and v.endswith(" kB")and v[:-3].isdigit()for v in r["memory"].values()),"actual captured strict process and complete OS memory fields")
 need(emitted[2]["installed_members"]==emitted[79]["installed_members"]==12567
  and all(set(emitted[i])==({"memory","pid","stage","installed_members"}if i in(2,79)else{"memory","pid","stage"})for i in(0,1,2,78,79)),"whole original before/after wheel capture fields")
 need(emitted[3:78]==[dict(stage="actual-clone143",completed=min(i+16,1190),cases=1190)for i in range(0,1190,16)],"all75 original batch completions between original custody records")
 failure=json.loads(bind(OLD/"failure.json","41e6c5c9bccea56a9d53250baec590b082c3f4402ad537a6c7672a52276de59a"))
 need(failure["status"]=="FAIL" and failure["stage"]=="actual-wire-controls" and failure["completed_cases"]==1190
  and failure["cleanup_errors"]==[] and len(failure["processes"])==75 and len(failure["owner_files"])==8378
  and "AssertionError: (7, 1)"in failure["traceback"],"entire original failure remains failure")
 processes=json.loads(bind(OLD/"native-processes.json","4d5f043b5c0c73f863e3c356691296fc4ab3c0c870713a378518cb36efbd5c72"))
 need(processes==failure["processes"] and len({r["pid"]for r in processes})==75,"every completed original child")
 for ordinal,r in enumerate(processes):
  first=ordinal*16
  need((r["path"],r["family"],r["first_case"],r["cases"],r["exit_code"],r["stdout_EOF"],r["stderr_EOF"])==
   ("native-%03d"%ordinal,"original1190",first,min(16,1190-first),0,True,True),"original ordered1190 partitions")
 raw=bind(OLD/"actual.jsonl","f8ba11a218d57123e2f9c8d08889fcbb0faceeb3c9ccbd3059b811ddce8649d9")
 need(raw.endswith(b"\n")and len(raw.splitlines())==1190,"complete actual1190 records")
 need(not(OLD/"report.json").exists()and not(OLD/"owner-manifest.json").exists(),"no invented successful original report")
 return failure,processes,receipt
def contract(s,expected,bind):
 c=json.loads(bind(HERE/"source-contract.json",expected));check_contract(c)
 need({str(p.relative_to(HERE))for p in HERE.rglob("*")if p.is_file()}==set(c["local_inputs"])|{"source-contract.json"},"entire source census")
 for name,pin in c["local_inputs"].items():bind(HERE/name,pin)
 doc=bind(DOC,DOC_SHA)
 need(b"| 7 | Invalid argument or incompatible owned-state format |"in doc
  and b"A failed frame returns only the 32-byte header, with the original error status"in doc,"independent public invalid-argument and rollback convention")
 inverse(s,c,bind)
 for name,row in c["original_evidence"].items():
  need(len(bind(OLD/name,row["sha256"]))==row["bytes"]and stat.S_IMODE((OLD/name).stat().st_mode)==row["mode"],"complete old metadata and mode")
 return c
def admit(s,expected,bind):
 c=contract(s,expected,bind);previous,rows,proof=s.admit(OLD_CONTRACT,bind);s.require_native_launch(previous)
 failure,processes,receipt=old_failure(s,bind)
 need(receipt["elapsed_milliseconds"]+NEW_PROTOCOL_BUDGET*1000<=OLD_NATIVE_BUDGET*1000,"new protocol budget is inside unchanged cumulative budget")
 return c,previous,rows,proof,failure,processes,receipt
def failed_protocol_process(s,bind):
 directory=OLD/"protocol-native";pins={
 "requests":"91d831ab8a49738c4ef7672c09c8e05f4cbea4225d5569ae3b37be5e60923b17",
 "responses":"3c05d1692843263bcb33340fe835e69a7ea8693e7e12e8709d202823594a8669",
 "owner_events":"45a50e0bd22ff99d9c7a147cb6b45e1d078b07bd51f89f1cff71e10fba77a2a1",
 "transport":"4281204145815c21e75823fdfcfc274248f7768b1244576d406593001000072f",
 "terminal":"f3a0b967b59b47f80ac8be3793adf2965309d70d23c0dbc83c230c848770eaaa"}
 names={"requests":"requests.frames.bin","responses":"responses.frames.bin","owner_events":"owner-events.jsonl","transport":"transport.json","terminal":"native-terminal.json"}
 raw={k:bind(directory/names[k],h)for k,h in pins.items()};t=json.loads(raw["terminal"])
 need(t["frames"]==4 and t["pid"]==3390545 and t["exit_code"]==0
  and t["stdout_EOF_observed_by_frozen_finish"] is t["stderr_EOF_observed_by_frozen_finish"] is True,"old partial child fully exited")
 row=dict(path="protocol-native",family="historical-failed-protocol",first_case=0,cases=0,pid=t["pid"],frames=4,exit_code=0,stdout_EOF=True,stderr_EOF=True)
 row.update({k+"_sha256":v for k,v in pins.items()});return row
