"""Run complete current client diagnostics with the frozen explicit warning-fixture adapter."""
import ast,hashlib,json,resource,signal,sys,time,traceback,types,zlib
from pathlib import Path
Q=json.loads("{\"output\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/current-client-original160-diagnostic-v5\",\"files\":{\"source\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/SOURCE.py\",\"bytes\":46957,\"sha256\":\"0c91b110f862e81b87ec960c02059ef1b4fbff6b28c102c0c083c23bd03a40d2\"},\"model\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1.CLIENT_SEMANTICS_CURRENT.v2.py\",\"bytes\":15832,\"sha256\":\"3112b2d1d57c30e2a6ce0536abe95e9947111e063143e7a1368471a96e539bac\"},\"fixture\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1.CLIENT_WARNING_FIXTURE.v4.py\",\"bytes\":11640,\"sha256\":\"70c965fdc5d04bda1756fc238ff8384361528fd0a859138b1011d81802766519\"},\"inverse\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1.CLIENT_SEMANTICS_CURRENT.WHOLE_INVERSE.v2.json\",\"bytes\":37113,\"sha256\":\"e4bb2da0decda42604429f6d83e1d81efc7163fb9bd99f630bc5aa8ba4c1d05e\"},\"spec\":{\"bytes\":35645,\"path\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/current-client-spec-factory-v1/CURRENT_CLIENT_SPEC.json\",\"sha256\":\"5f459dbc23cde1045325f57db4af9ed4780c673d85b466f1ac1d0d0df642ee9e\"},\"fields\":{\"bytes\":715227,\"path\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/current-client-spec-factory-v1/ORIGINAL_1428_FIELDS.json\",\"sha256\":\"ec6ee45e4cd4ba0371bada3a0f8b4b69bdbabafe9e25600ee743d92b4ab40c3e\"},\"selected\":{\"bytes\":18197236,\"path\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/current-client-spec-factory-v1/SELECTED_ORIGINAL_RECORDS.json\",\"sha256\":\"178ccfb3642d1c124a82ae2a7d7260cc015ae4b6dff6c642d4226b51b3b57b7c\"},\"support\":{\"bytes\":40320,\"path\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/current-client-spec-factory-v1/CURRENT_MODEL_SUPPORT_INDEX.json\",\"sha256\":\"a3544268c34a7d2a1338384d4b9382a5f9bd7779a6ab5ac95f41ac7386c203c1\"}}}")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(p):return {k:p[k]for k in("bytes","sha256")}
def need(v,m):
 if not v:raise AssertionError(m)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def module(name,b,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(b,str(path),"exec"),m.__dict__);return m
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(60)
clock=time.monotonic_ns();cpu=time.process_time_ns();out=Path(Q["output"]);out.mkdir(parents=True,exist_ok=False)
sr=Path(Q["files"]["source"]["path"]).read_bytes();need(pin(sr)==ident(Q["files"]["source"]),"whole original SOURCE reader")
S=module("_source_reader",sr,Q["files"]["source"]["path"]);inputs={n:S.read(p["path"],p)for n,p in Q["files"].items()};self_raw=S.read(Path(__file__))
R=dict(schema="r47.current47.complete-derived-client-original160-diagnostic.v1",status="FAIL_CURRENT_COMPLETE_CLIENT_ORIGINAL160_DIAGNOSTIC",controller=dict(path=str(Path(__file__).absolute()),**pin(self_raw)),inputs=Q["files"],original160_480_1428_216_required=True,original_native_client_helpers_unmodified=True,derived_fixture_and_trace_validator_explicit=True,byte_identical_original_callable=False,SOURCE_executed=False,native_executed=False,Torch_executed=False,full_SOURCE_admission=None,cold_qualification=None,native_qualification=None)
support=json.loads(inputs["support"]);support_bytes={}
for g in("source82","client14","canonical_client14"):
 for n,p in support[g].items():support_bytes[p["path"]]=S.read(p["path"],p)
try:
 inverse=json.loads(inputs["inverse"]);before=inverse["original"]["whole_utf8"].encode();after=inverse["derived"]["whole_utf8"].encode()
 need(pin(before)==ident(inverse["original"])and after==inputs["model"]and pin(after)==ident(inverse["derived"]),"complete old/new verifier byte identities")
 b=before
 for e in inverse["exact_edits"]:
  a=e["before"].encode();z=e["after"].encode();need(b.count(a)==1,"one complete adapter preimage");b=b.replace(a,z,1)
 need(b==after,"complete adapter forward")
 for e in reversed(inverse["exact_edits"]):
  a=e["after"].encode();z=e["before"].encode();need(b.count(a)==1,"one complete adapter inverse");b=b.replace(a,z,1)
 need(b==before,"entire original verifier restored")
 A=module("_current_warning_fixture",inputs["fixture"],Q["files"]["fixture"]["path"])
 C=module("_current_client_original_population",inputs["model"],Q["files"]["model"]["path"]);C.WARNING_ADAPTER=A
 mc=time.monotonic_ns();cc=time.process_time_ns()
 raw,counts,changes=C.verify(inputs["spec"].decode(),inputs["fields"].decode(),Q["files"]["selected"],out/"model-result")
 R["model_elapsed_ns"]=time.monotonic_ns()-mc;R["model_cpu_ns"]=time.process_time_ns()-cc
 model=json.loads(raw)
 for g,row in counts.items():
  need(row["original_cases"]==160 and row["original_backward_calls"]==480 and row["original_error_fields"]==1428 and row["changed_error_fields_since_b85abd37"]==216 and row["rejected_mutations"]==6,"all original model populations and guards")
 for row in model["clients"]:
  for proof in row["complete_warning_inspection_prefixes"]:
   need(proof["all_complete_prefix_frames_verified"]and proof["temporary_leases_balanced"],"every original run validates entire prefix")
 packed=zlib.compress(raw,6);need(zlib.decompress(packed)==raw,"complete model compression inverse")
 R.update(status="PASS_CURRENT_DERIVED_CLIENT_ALL_ORIGINAL160_POPULATIONS_DIAGNOSTIC_ONLY",complete_result=dict(compressed=S.put(out/"COMPLETE_CURRENT_CLIENT_MODEL.json.zlib",packed),decoded=pin(raw)),counts=counts,client_changes=changes,prefix_runs={r["role"]:len(r["complete_warning_inspection_prefixes"])for r in model["clients"]},balanced_graph_inspections={r["role"]:sum(bool(p["lease_events"])for p in r["complete_warning_inspection_prefixes"])for r in model["clients"]})
except BaseException as error:R.update(error=type(error).__name__+": "+str(error),traceback=traceback.format_exc())
for path,b in support_bytes.items():need(S.read(path,pin(b))==b,"entire current110 model support unchanged")
for n,b in inputs.items():need(S.read(Q["files"][n]["path"],Q["files"][n])==b,"complete verifier/model input unchanged")
need(S.read(Path(__file__),pin(self_raw))==self_raw,"complete diagnostic controller unchanged")
R.update(elapsed_ns=time.monotonic_ns()-clock,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,resource=dict(cpu_seconds=30,wall_alarm_seconds=60,memory_max_bytes=1073741824))
rp=S.put(out/"REPORT.json",R);print(json.dumps(dict(status=R["status"],report=rp),sort_keys=True),flush=True);signal.alarm(0)
raise SystemExit(0 if R["status"].startswith("PASS_")else 1)
