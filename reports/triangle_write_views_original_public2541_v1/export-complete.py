import sys,json,hashlib,gzip,struct,importlib.util,stat
from pathlib import Path
def need(x,m):
 if not x:raise ValueError(m)
def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):return Path(path).read_bytes()
def save(path,obj):Path(path).write_text(json.dumps(obj,sort_keys=True,indent=2)+"\n")
data=json.loads(sys.stdin.read())
repo=Path("/data/heptatorch-26f138-public2541-v3/repository")
root=Path("/data/heptatorch-26f138-public2541-actual-v1")
out=Path("/data/heptatorch-26f138-public2541-publication-v1");out.mkdir(exist_ok=False)
raw=read(root/"report.json");need(ident(raw)==dict(bytes=155205,sha256="5b85e46eb13b546768d5bbc32394fc550fb070be855101696221a3122ade8433"),"frozen complete baseline")
report=json.loads(raw);need(report["status"]=="OPEN_ORIGINAL_PUBLIC2541_WITH_RETAINED_FAILURES" and report["counts"]["failed_cases"]==5 and report["counts"]["cases"]==2541,"actual full original failure")
package=repo/"tests/triangle_write_views_original_public2541_v1";sys.path.insert(0,str(package))
import entry
admission,profile,driver,unused,native=entry.install(root/"config.json")
inputs=driver.Inputs();wire=driver.load_wire(repo,inputs.bind)
transport=sys.modules["half_logical.native"]
attempts=[]
def audit(event,args):
 if event in {"subprocess.Popen","os.system","os.exec","os.posix_spawn","os.posix_spawnp","os.fork","os.forkpty"}:
  attempts.append(event);raise RuntimeError("diagnostic is pure")
 if event=="import" and args and (args[0]=="torch" or args[0].startswith("torch.")):raise RuntimeError("no Torch diagnostic import")
sys.addaudithook(audit)
sessions=[]
original_source=inputs.bind(repo/"tests/public_f64_arithmetic/run.py",entry.PINS["tests/public_f64_arithmetic/run.py"])
expected_labels={name:("successful mixed public F64 arithmetic then invalid suffix rolls back allocation",4) for name in ("case-003","case-011","case-019","case-027")}
expected_labels["case-2532"]=("original FE prefix plus invalid suffix restores complete owner",4)
for name,(label,expected) in expected_labels.items():
 directory=root/"native"/name
 observation_raw=inputs.bind(directory/"observation.json");observation=json.loads(observation_raw)
 need(observation["status"]=="FAIL" and observation["error"]["message"]==label,"same original failed assertion")
 need(original_source.count(("n.check('"+label+"',refused,"+str(expected)+")").encode())==1,"literal original expected status")
 requests_raw=inputs.bind(directory/"raw/requests.frames.bin")
 responses_raw=inputs.bind(directory/"raw/responses.frames.bin")
 requests=transport.split_frames(requests_raw,b"HTOWNR01")
 responses=transport.split_frames(responses_raw,b"HTOWNS01")
 need(len(requests)==len(responses)==observation["finish"]["frames"],"complete original physical frame count")
 rows=[]
 for index,(request,response) in enumerate(zip(requests,responses),1):
  need(request[:8]==b"HTORCH03","original framed HIA request")
  count,size,reserved=struct.unpack_from("<3Q",request,8)
  need(size==len(request) and reserved==0 and len(request)>=32+64*count,"complete raw request extent")
  commands=[list(struct.unpack_from("<8Q",request,32+64*k)) for k in range(count)]
  status,records=wire.parse(response)
  rows.append(dict(frame=index,commands=commands,status=status,response_records=len(records),
   request=ident(request),response=ident(response)))
 last=rows[-1];need(last["status"]!=expected,"same retained original mismatch")
 (out/(name+"-observation.json")).write_bytes(observation_raw)
 sessions.append(dict(name=name,original_expected_status=expected,observed_final_status=last["status"],
  original_assertion=label,original_observation=ident(observation_raw),
  frames=rows,last_request_hex=requests[-1].hex(),last_response_hex=responses[-1].hex(),
  whole_request_stream=dict(path=str(directory/"raw/requests.frames.bin"),**ident(requests_raw)),
  whole_response_stream=dict(path=str(directory/"raw/responses.frames.bin"),**ident(responses_raw))))
inputs.recheck()
need(not attempts and "torch" not in sys.modules,"complete diagnostic source unchanged; no execution")
diagnosis=dict(schema="heptatorch.exact2350.original-public2541-retained-failure-diagnosis.v1",
 status="ORIGINAL_NUMERICAL_GATE_REMAINS_OPEN",source_sha256=entry.image.SOURCE,native_sha256=entry.image.IMAGE,
 original_cases=2541,passed_cases=2536,failed_cases=5,sessions=sessions,
 whole_original_compare_and_expected_constants_unchanged=True,
 all_failed_case_raw_request_response_frames_decoded_to_EOF=True,
 full_Owner_replay_already_qualified_separately=True,native_executed=False,Torch_executed=False,
 later_unreached_controls_inferred=False,failures_reclassified=False,
 scope="This independent pure diagnostic decodes every retained frame in all five failed children. It does not qualify success for the old rejected requests, invent later unexecuted controls, or rerun native/Torch.")
save(out/"failure-diagnosis.json",diagnosis)
for name,source in (("qualification-complete.json",root/"report.json"),
 ("native-complete.json",root/"native/report.json"),
 ("pure-complete.json",root/"pure/report.json"),
 ("source-stage.json",repo.parent/"source-stage.json")):
 original=read(source);compressed=gzip.compress(original,compresslevel=9,mtime=0)
 need(gzip.decompress(compressed)==original,"complete gzip inverse")
 (out/name).write_bytes(original);(out/(name+".gz")).write_bytes(compressed)
terminal=data["terminal"];stdout=data["stdout"].encode();stderr=data["stderr"].encode()
need(terminal["exit_code"]==2 and terminal["output_complete"] and terminal["output_durable"]
 and len(stdout)==terminal["log_bytes"]["stdout"]["stored"]==terminal["log_bytes"]["stdout"]["seen"]==36429
 and not stderr and not terminal["cancelled"] and not terminal["timed_out"],"original full intentional OPEN exit")
(out/"terminal.stdout.txt").write_bytes(stdout);(out/"terminal.stderr.txt").write_bytes(stderr)
save(out/"terminal.json",dict(schema="heptatorch.public2541.original-baseline-terminal.v1",request=data["request"],
 terminal=terminal,complete_streams=dict(stdout=ident(stdout),stderr=ident(stderr)),both_EOF=True,
 intentional_OPEN_exit2=True,numerical_PASS=False))
original_native=read(root/"native/report.json");pure_raw=read(root/"pure/report.json")
need(ident(original_native)==report["native_report"] and ident(pure_raw)==report["pure_report"],"whole bound original and pure reports")
pure=json.loads(pure_raw)
need(pure["original_native_status"]=="FAIL" and pure["original_native_failures"]==["case-003","case-011","case-019","case-027","case-2532"]
 and pure["status"]=="PASS_COMPLETE_ORIGINAL_PUBLIC2541_EVIDENCE_REPLAY_ON_EXACT2350"
 and pure["numerical_qualification_PASS"] is False and pure["all_original_files_and_modes_unchanged"] is True,
 "complete pure integrity PASS never changes numerical FAIL")
index={k:v for k,v in report.items() if k not in ("inputs","private_environment","stages")}
index.update(schema="heptatorch.exact2350.original-public2541-baseline.publication-index.v1",
 full_report=dict(path=str(root/"report.json"),**ident(raw)),
 full_original_native_report=dict(path=str(root/"native/report.json"),**ident(original_native)),
 full_original_pure_report=dict(path=str(root/"pure/report.json"),**ident(pure_raw)),
 complete_bound_inputs=len(report["inputs"]),complete_process_stages=len(report["stages"]),
 independent_pure_status=pure["status"],independent_pure_original_qualifier_rejection=pure["original_qualifier_rejection"],
 independent_pure_original_errors_reproduced=[r for r in pure["complete_original_case_outcomes"] if r["original_status"]=="FAIL"],
 private_before_after_equal=report["private_before_after_equal"],
 complete_report_gzip=ident(read(out/"qualification-complete.json.gz")),
 complete_native_report_gzip=ident(read(out/"native-complete.json.gz")),
 complete_pure_report_gzip=ident(read(out/"pure-complete.json.gz")),
 source_stage=dict(path=str(repo.parent/"source-stage.json"),**ident(read(repo.parent/"source-stage.json"))),
 failure_diagnosis=ident(read(out/"failure-diagnosis.json")),
 full_raw_Owner_archive_saved_to_Library=False,original2541_qualification_PASS=False,
 all35_qualified=False,default_runtime_promotion_qualified=False,full_pytorch_rewrite_complete=False)
save(out/"qualification-index.json",index)
files={p.name:dict(path=str(p),**ident(read(p))) for p in sorted(out.iterdir()) if p.is_file()}
save(out/"publication-files.json",files)
print(json.dumps(dict(status="PASS_LOSSLESS_BASELINE_REPORT_EXPORT_WITH_ORIGINAL_OPEN_UNCHANGED",
 files=files,failures=[dict(name=r["name"],expected=r["original_expected_status"],actual=r["observed_final_status"],last=r["frames"][-1]) for r in sessions])),flush=True)
