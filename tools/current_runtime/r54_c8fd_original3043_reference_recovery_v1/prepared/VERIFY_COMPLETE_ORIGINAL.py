import ast,base64,hashlib,json,lzma,os,resource,signal,time,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
R=Path("/tmp/heptatorch_sgd_agent_client_factory_v1/original3043_reference_recovery_v1");S=R/"source"
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(name,b):
 p=R/name;p.parent.mkdir(exist_ok=True,parents=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole new local file");return dict(path=str(p),git_sha=git(b),**pin(b))
beg=time.monotonic();cpu=time.process_time()
manifest=json.loads((S/"PACKAGE_MANIFEST.json").read_bytes());idx=json.loads((S/"records/INDEX.json").read_bytes())
need(pin((S/"records/INDEX.json").read_bytes())==manifest["files"]["records/INDEX.json"],"whole published index")
names=["REFERENCE_OBSERVATIONS.json","REFERENCE_REPORT.json","ACTUALS.json","EXPECTED_ACTUALS.json","RECORD_INPUTS.json"];reports={};logical={};part_rows=[]
for name in names:
 row=idx["members"][name];packed=[]
 for part in row["parts"]:
  b=(S/part).read_bytes();need(pin(b)==manifest["files"][part],"whole original part");packed.append(base64.b64decode(b,validate=True));part_rows.append(dict(path=part,git_sha=git(b),**pin(b)))
 packed=b"".join(packed);need(pin(packed)==row["xz"],"whole original XZ")
 dec=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=67108864);h=hashlib.sha256();gh=hashlib.sha1(b"blob "+str(row["original"]["bytes"]).encode()+b"\0");total=0;pieces=[]
 incoming=packed
 while True:
  block=dec.decompress(incoming,max_length=1048576);incoming=b"";total+=len(block)
  need(total<=row["original"]["bytes"],"decoded exact bound");h.update(block);gh.update(block)
  if name!="REFERENCE_OBSERVATIONS.json":pieces.append(block)
  if dec.eof:break
  need(not dec.needs_input,"full original XZ EOF")
 need(not dec.unused_data and dict(bytes=total,sha256=h.hexdigest())==row["original"],"whole complete original decoded identity")
 reports[name]=dict(original=row["original"],decoded_git_sha=gh.hexdigest(),xz=row["xz"],parts=len(row["parts"]),decoded_streaming_complete=True)
 if name=="REFERENCE_OBSERVATIONS.json":reports[name]["local_xz"]=put("REFERENCE_OBSERVATIONS.original.xz",packed)
 else:
  raw=b"".join(pieces);logical[name]=raw;reports[name]["local_original"]=put("decoded/"+name,raw)
current=json.loads((R/"CURRENT_REFERENCE_BINDING.json").read_bytes())
A=json.loads(logical["ACTUALS.json"]);E=json.loads(logical["EXPECTED_ACTUALS.json"]);Q=json.loads(logical["RECORD_INPUTS.json"]);ref=json.loads(logical["REFERENCE_REPORT.json"])
module=types.ModuleType("_exact_historical_actual_verifier");source=(S/"VERIFY_RECORDS.py").read_bytes()
need(pin(source)==manifest["files"]["VERIFY_RECORDS.py"],"whole original authority verifier");exec(compile(source,"historical-VERIFY_RECORDS.py","exec"),module.__dict__)
terminal=module.actual(A["reference"],E["reference"])
need(A["reference"]["job_id"]==current["reference_authority"]["job_id"]and A["reference"]["nonce"]==current["reference_authority"]["nonce"],"same original job/nonce")
need(A["reference"]["whole_six_utf8"]==current["reference_authority"]["whole_six_utf8"]and A["reference"]["six"]==current["reference_authority"]["six"],"all six original records byte exact current request")
need(terminal["report"]==current["reference"]==Q["reference"] and pin(logical["REFERENCE_REPORT.json"])=={k:current["reference"][k]for k in("bytes","sha256")},"original actual report matches current worker")
need(ref["status"]=="PASS_FIXED_TORCH_CAST_AUTOGRAD_OBSERVATIONS_ONLY"and len(ref["eleven_checks"])==11 and all(ref["eleven_checks"].values()),"original reference provenance record")
need(ref["observations"]==terminal["observations"]==dict(path="/home/qq/HeptaTorch-work/r46-rankn-cast-autograd-cast-v1/reference-v1/OBSERVATIONS.json",**idx["members"]["REFERENCE_OBSERVATIONS.json"]["original"]),"exact missing original file")
need(ref["plan"]==current["plan"]and ref["common"]==current["common"]and ref["controller"]==current["reference_controller"],"original authority input identities")
result=dict(schema="r54.c8fd.original3043.exact-reference-recovery-local-proof.v1",status="PASS_COMPLETE_ORIGINAL_BYTES_AND_ORIGINAL_AUTHORITY_ONLY",logical=reports,whole_original_git_parts=part_rows,original_reference_job=A["reference"]["job_id"],original_reference_nonce=A["reference"]["nonce"],all_six_original_records_identical_to_current_bound_request=True,original_actual_verifier_called=True,original_reference_report=ref,original_last_stdout=terminal,original_actual_request=E["reference"],current_reference_binding=pin((R/"CURRENT_REFERENCE_BINDING.json").read_bytes()),resource=dict(cpu_seconds=15,wall_alarm_seconds=30,memory_max_bytes=268435456),elapsed_seconds=time.monotonic()-beg,cpu_seconds=time.process_time()-cpu,max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,H_processes_started=0,H_files_written=0,Torch_executed=False,native_executed=False,original_reference_recomputed=False)
row=put("LOCAL_COMPLETE_RECOVERY_PROOF.json",enc(result));signal.alarm(0);print(json.dumps(dict(status=result["status"],report=row,reference=reports["REFERENCE_OBSERVATIONS.json"],elapsed_seconds=result["elapsed_seconds"],cpu_seconds=result["cpu_seconds"],max_rss_kib=result["max_rss_kib"]),sort_keys=True))
