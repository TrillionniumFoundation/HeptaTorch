#!/usr/bin/env python3
"""Complete original proof and input equality experiment, bounded600s; no runtime qualification."""
import hashlib,json,signal,sys,time,traceback,types
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");T=B/"HeptaTorch/tools/current_runtime";D=B/"logsoftmax1257-runtime-input-sharing-draft-v1";O=B/"logsoftmax1257-runtime-input-sharing-complete-comparison-v1"
sha=lambda b:hashlib.sha256(b).hexdigest()
def load(path,pin,name):
 raw=path.read_bytes();assert sha(raw)==pin
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def dump(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
class SampleEnding(BaseException):pass
def alarm(*args):raise SampleEnding("fixed600s complete-equivalence diagnostic limit; no qualification")
O.mkdir(exist_ok=False)
q=load(T/"logsoftmax_private_nan1257_runtime_qualification_v1/run.py","1660976035cd7330ac8d9b4634cec0d51f0796d1ba4ab3f50c54ba74039a2cbc","unchanged_original_numerical_gate_for_input_diagnostic")
profile=load(T/"logsoftmax_private_nan1257_runtime_qualification_v1/source_profile.py","c5a010fc9f018abc1d14677d2f5324cf3b7ceb1c4f466ccb8fd356e4f8d6c4a3","unchanged_complete_source_profile_for_input_diagnostic")
engine=load(D/"input_transaction.py","0cfe947c074034345ab37380f66c08dbcb86c57bc4eb24c2e49c1d69745688a0","explicit_scoped_input_transaction")
book=q.Inputs();ctx=engine.Transaction(D/"manifest.json","34173f9bce4bd578fd959e39b7bf902ca13880ade3348277bcedf261eb2729de",book.bind)
signal.signal(signal.SIGALRM,alarm);signal.setitimer(signal.ITIMER_REAL,600)
start=time.monotonic();cpu=time.process_time();status="DRAFT_DIAGNOSTIC_FAILED";error=None;comparison=None
try:
 built,canonical,proof=ctx.call(profile.admit,profile.ROOT,profile.BUILD,profile.BUILD_SHA,book)
 ctx.finish();book.finish()
 original=B/"logsoftmax-private-nan1257-runtime-source-v1"
 oldproof=(original/"source-proof.json").read_bytes();assert sha(oldproof)=="c10f4e9df00c2392650a84dff4415a164c852882210122dff435c5ef3de9fcaf"
 oldinputs=(original/"input-manifest.json").read_bytes();assert sha(oldinputs)=="8c121f224ad026f90a2c634df5595f965f97e621d4b06af2b24005b14a31c5bb"
 dump(O/"actual-source-proof.json",proof);(O/"actual-canonical800.hepta").write_bytes(canonical)
 assert proof==json.loads(oldproof) and canonical==(original/"canonical800.hepta").read_bytes()
 expected=json.loads(oldinputs)
 comparison=dict(complete_proof_object_equal=True,complete_canonical800_bytes_equal=True,inputs_equal=book.files==expected,actual_inputs=len(book.files),expected_inputs=len(expected),missing_inputs=sorted(set(expected)-set(book.files)),extra_inputs=sorted(set(book.files)-set(expected)),different_inputs=[p for p in expected.keys()&book.files.keys()if expected[p]!=book.files[p]])
 assert comparison["inputs_equal"],comparison
 status="DRAFT_COMPLETE_SOURCE_PROOF_AND_INPUT_EQUIVALENCE_OBSERVED"
except SampleEnding as exc:status="BOUNDED_DRAFT_DIAGNOSTIC_SAMPLE_ONLY";error=str(exc)
except BaseException as exc:error=repr(exc);(O/"traceback.txt").write_text(traceback.format_exc())
finally:signal.setitimer(signal.ITIMER_REAL,0)
elapsed=time.monotonic()-start;cpusec=time.process_time()-cpu
dump(O/"transaction.json",ctx.report());dump(O/"actual-inputs.json",book.files)
report=dict(status=status,error=error,wall_seconds=elapsed,cpu_seconds=cpusec,partial_or_complete_physical_inputs=len(book.files),input_nodes=len(ctx.snapshots),full_byte_reuses=ctx.reuses,source_verifications=ctx.source_executions,active_source_calls=[list(x[:2])for x in ctx.active],comparison=comparison,diagnostic_budget_seconds=600,qualification_granted=False,native_executed=False,Torch_executed=False,compiler_executed=False)
dump(O/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if status=="DRAFT_DIAGNOSTIC_FAILED":raise SystemExit(1)
