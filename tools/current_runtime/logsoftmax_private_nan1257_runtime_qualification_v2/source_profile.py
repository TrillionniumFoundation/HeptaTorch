#!/usr/bin/env python3
"""Explicit single-profile input sharing; every complete source inverse is executed afresh."""
import hashlib,json,stat,sys,time,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
ROOT=B/"HeptaTorch";T=ROOT/"tools/current_runtime"
ORIGIN=T/"logsoftmax_private_nan1257_runtime_qualification_v1"
ORIGINAL_PROFILE="c5a010fc9f018abc1d14677d2f5324cf3b7ceb1c4f466ccb8fd356e4f8d6c4a3"
ORIGINAL_CONTRACT="e5cb942f3665da9e593b6c14315e1e96c06bc679607210fcc2412e238aa5a793"
ORIGINAL_RUN="1660976035cd7330ac8d9b4634cec0d51f0796d1ba4ab3f50c54ba74039a2cbc"
SOURCE="7b29179f6f56c95f7cc05a2090e3574ba12f927507cb4f1f9a9afc07871ff51e"
CANONICAL="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
IMAGE="0c748a2ac78b4d397fc779b8a49e4551640ca057f2108362889b6524bb50da05"
BUILD=B/"logsoftmax-private-nan1257-native-v2/full-native-build"
BUILD_SHA="5340b2bbbf9d7c6ce26b6b5b07d7e93ff79da7305129636d8084a329af4a678d"
ENGINE="d694eb73ffb75a52431acb404c35a8de1efb1da4682d9217e9e79a4187f12569"
ORIGINAL_ENGINE="0cfe947c074034345ab37380f66c08dbcb86c57bc4eb24c2e49c1d69745688a0"
DAG="34173f9bce4bd578fd959e39b7bf902ca13880ade3348277bcedf261eb2729de"
ORIGINAL_TRANSACTION_CONTROLS="069b47d9054d580fd217fb04614b8020fe50cf956c3587c29d74c2b8d9b3f0d6"
BASELINE=B/"logsoftmax-private-nan1257-runtime-source-v1"
BASELINE_INPUTS="8c121f224ad026f90a2c634df5595f965f97e621d4b06af2b24005b14a31c5bb"
BASELINE_PROOF="c10f4e9df00c2392650a84dff4415a164c852882210122dff435c5ef3de9fcaf"
BASELINE_REPORT="93a235de61eb03ec4fa677eab23429277725ee69d150820ade76f2ae2a8b197d"
LOCAL={"source_profile.py","input_transaction.py","input-transaction-derivation.json",
 "source-input-dag.json","run.py","run-derivation.json","origin/run.py","origin/source_profile.py",
 "source_controls.py","transaction_controls.py","transaction-controls-derivation.json",
 "origin/input_transaction.py","origin/transaction_controls.py","README.md"}
FIXED_LOCAL={"input_transaction.py":ENGINE,"source-input-dag.json":DAG,
 "origin/run.py":ORIGINAL_RUN,"origin/source_profile.py":ORIGINAL_PROFILE,
 "origin/input_transaction.py":ORIGINAL_ENGINE,"origin/transaction_controls.py":ORIGINAL_TRANSACTION_CONTROLS,
 "input-transaction-derivation.json":"1e3d8b0aac4a2de72e2c14c300a2900968565c862c75518162b7e3f0aad9dc27"}
BASELINE_FILES={"input-manifest.json":BASELINE_INPUTS,"source-proof.json":BASELINE_PROOF,
 "canonical800.hepta":CANONICAL,"report.json":BASELINE_REPORT}
sha=lambda b:hashlib.sha256(b).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(ok,message):
 if not ok:raise ValueError("explicit1257 scoped-input runtime admission: "+message)
def unique(items):
 out={}
 for k,v in items:need(k not in out,"duplicate JSON key");out[k]=v
 return out
def decode(raw):return json.loads(raw,object_pairs_hook=unique)
def read(path,pin=None):
 p=Path(path);a=p.lstat()
 need(p.is_absolute() and p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"canonical single-link complete input "+str(p))
 raw=p.read_bytes();z=p.lstat();key=lambda q:(q.st_dev,q.st_ino,q.st_mode,q.st_nlink,q.st_size,q.st_mtime_ns,q.st_ctime_ns)
 need(key(a)==key(z) and len(raw)==a.st_size and(pin is None or sha(raw)==pin),"entire stable input "+str(p))
 return raw
def capture(bind,path,pin=None):
 raw=read(path,pin);need(bind(Path(path),pin)==raw,"caller captured every complete byte "+str(path));return raw
def load(path,pin,name,bind):
 raw=capture(bind,path,pin);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def validate_contract(c):
 required={"schema","source_sha256","functions","build_directory","build_sha256","native_sha256",
 "canonical800_sha256","original_runtime_directory","original_runtime_contract_sha256",
 "original_runtime_profile_sha256","original_runtime_run_sha256","original_cases","original_actual_autograd_cases",
 "original_protocol_controls","original_allocation_recoveries","original_native_sessions",
 "whole_runtime_timeout_seconds","reference_timeout_seconds","independent_complete_source_recomputations",
 "source_proof_results_cached","cross_profile_input_cache","source_admission_moved_outside_runtime_deadline",
 "baseline_source_directory","baseline_source_inputs","local_inputs","native_execution_performed",
 "native_qualification_transferred","full_pytorch_rewrite_complete","publication_scope"}
 need(type(c)is dict and set(c)==required,"exact complete contract fields")
 exact={"schema":"heptatorch.logsoftmax1257.original-forward-nograd.scoped-input-source.v2",
 "source_sha256":SOURCE,"build_directory":str(BUILD),"build_sha256":BUILD_SHA,"native_sha256":IMAGE,
 "canonical800_sha256":CANONICAL,"original_runtime_directory":str(ORIGIN),
 "original_runtime_contract_sha256":ORIGINAL_CONTRACT,"original_runtime_profile_sha256":ORIGINAL_PROFILE,
 "original_runtime_run_sha256":ORIGINAL_RUN,"baseline_source_directory":str(BASELINE),
 "publication_scope":"SOURCE_ONLY_NO_RUNTIME_QUALIFICATION"}
 for k,v in exact.items():need(type(c[k])is type(v) and c[k]==v,"exact contract identity "+k)
 for k,v in {"functions":1257,"original_cases":462,"original_actual_autograd_cases":243,
 "original_protocol_controls":37,"original_allocation_recoveries":3,"original_native_sessions":465,
 "whole_runtime_timeout_seconds":1800,"reference_timeout_seconds":300,
 "independent_complete_source_recomputations":2}.items():
  need(type(c[k])is int and c[k]==v,"unchanged original count or deadline "+k)
 for k in ("source_proof_results_cached","cross_profile_input_cache","source_admission_moved_outside_runtime_deadline",
 "native_execution_performed","native_qualification_transferred","full_pytorch_rewrite_complete"):
  need(c[k]is False,"no transferred acceptance or deadline movement "+k)
 need(c["baseline_source_inputs"]==BASELINE_FILES,"complete original actual source evidence pins")
 need(type(c["local_inputs"])is dict and set(c["local_inputs"])==LOCAL,"exact fourteen-file local source census")
 for n,pin in c["local_inputs"].items():
  need(type(pin)is str and len(pin)==64 and all(x in "0123456789abcdef"for x in pin),"complete local SHA256 "+n)
 for n,pin in FIXED_LOCAL.items():need(c["local_inputs"][n]==pin,"exact unchanged input-sharing source "+n)
 return c
def inverse(derived,origin,record,old_key,new_key):
 need(type(derived)is bytes and type(origin)is bytes and record["original_sha256"]==sha(origin)
      and record["derived_sha256"]==sha(derived),"complete inverse endpoint identities")
 back=derived.decode()
 for row in reversed(record["edits"]):
  need(row["count"]==1 and type(row[old_key])is str and type(row[new_key])is str
       and back.count(row[new_key])==1,"one exact reversible source replacement")
  back=back.replace(row[new_key],row[old_key],1)
 need(back.encode()==origin,"whole original source byte inverse")
 return True
def verify_framework(bind):
 raw=capture(bind,HERE/"source-contract.json");c=validate_contract(decode(raw));need(enc(c)==raw,"canonical complete contract bytes")
 values={n:capture(bind,HERE/n,pin)for n,pin in c["local_inputs"].items()}
 inverse(values["run.py"],values["origin/run.py"],decode(values["run-derivation.json"]),"old","new")
 inverse(values["input_transaction.py"],values["origin/input_transaction.py"],
         decode(values["input-transaction-derivation.json"]),"before","after")
 inverse(values["transaction_controls.py"],values["origin/transaction_controls.py"],
         decode(values["transaction-controls-derivation.json"]),"old","new")
 need(values["origin/source_profile.py"]==capture(bind,ORIGIN/"source_profile.py",ORIGINAL_PROFILE),"whole original physical verifier unchanged")
 capture(bind,ORIGIN/"source-contract.json",ORIGINAL_CONTRACT)
 old=load(ORIGIN/"source_profile.py",ORIGINAL_PROFILE,"logsoftmax1257_actual_original_source_verifier",bind)
 old.verify_framework(bind)
 need(values["origin/run.py"]==capture(bind,ORIGIN/"run.py",ORIGINAL_RUN),"complete original actual runner unchanged")
 spec=decode(values["source-input-dag.json"])
 need(spec["whole_source_verifications_memoized"]is False and spec["cross_process_cache"]is False
      and len(spec["modules"])==83 and len(spec["physical_inputs"])==1758,"explicit pinned original input graph")
 baseline={n:capture(bind,BASELINE/n,pin)for n,pin in BASELINE_FILES.items()}
 need(spec["physical_inputs"]==decode(baseline["input-manifest.json"]),"every old physical input identity remains in graph")
 original_report=decode(baseline["report.json"])
 need(original_report["status"]=="PASS_EXACT1257_RUNTIME_SOURCE_AND_FULL800_ONLY"
      and original_report["complete800_inverse_executed"]is True and original_report["input_files"]==1758,
      "actual source-only original baseline, never runtime acceptance")
 return c,old,baseline
class InvocationInputs:
 def __init__(self,outer):self.outer=outer;self.files={}
 def bind(self,path,expected=None):
  path=Path(path);raw=self.outer.bind(path,expected)
  row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(path.stat().st_mode))
  need(str(path)not in self.files or self.files[str(path)]==row,"complete original invocation input unchanged")
  self.files[str(path)]=row;return raw
def admit(repository,directory,expected,inputs):
 need(Path(repository)==ROOT and Path(directory).resolve(strict=True)==BUILD and expected==BUILD_SHA,
      "same original actual build and repository")
 started=time.monotonic();c,old,baseline=verify_framework(inputs.bind)
 engine=load(HERE/"input_transaction.py",ENGINE,"logsoftmax1257_explicit_fresh_input_transaction",inputs.bind)
 trace=InvocationInputs(inputs);transaction=engine.Transaction(HERE/"source-input-dag.json",DAG,trace.bind)
 built,canonical,proof=transaction.call(old.admit,repository,directory,expected,trace)
 actual=transaction.finish()
 need(trace.files==decode(baseline["input-manifest.json"]),"exact original1758 complete input map")
 need(canonical==baseline["canonical800.hepta"] and sha(canonical)==CANONICAL
      and proof==decode(baseline["source-proof.json"]) and enc(proof)==baseline["source-proof.json"],
      "fresh complete800 bytes and entire original proof object equal, without cached source acceptance")
 need(trace.candidate_source_inverse==proof and actual["closed"]is True
      and actual["source_proof_cache_used"]is False and actual["cross_profile_cache_used"]is False
      and actual["original_module_or_function_modified"]is False
      and actual["input_nodes_executed"]==48 and actual["input_map_full_byte_reread_reuses"]==70
      and actual["source_verifications_actually_executed"]==56,
      "all original source inverses executed inside this fresh invocation")
 need(all(x["complete_inverse"]is True for x in actual["complete_derivations"]),
      "every actual derived function and module has complete byte inverse")
 for n,pin in c["local_inputs"].items():capture(inputs.bind,HERE/n,pin)
 capture(inputs.bind,HERE/"source-contract.json",sha(enc(c)))
 for n,pin in BASELINE_FILES.items():need(capture(inputs.bind,BASELINE/n,pin)==baseline[n],"original evidence stable")
 inputs.candidate_source_inverse=proof;inputs.candidate_canonical800=canonical
 inputs.source_input_transaction=transaction;inputs.source_input_diagnostics=actual
 inputs.source_input_sharing=dict(schema="heptatorch.logsoftmax1257.independent-profile-input-sharing.v2",
  source_sha256=SOURCE,functions=1257,original_runtime_contract_sha256=ORIGINAL_CONTRACT,
  runtime_source_contract_sha256=sha(read(HERE/"source-contract.json")),input_transaction_sha256=ENGINE,
  input_graph_sha256=DAG,original_input_manifest_sha256=BASELINE_INPUTS,
  actual_input_manifest_sha256=sha(enc(trace.files)),canonical800_sha256=sha(canonical),
  complete_original_source_proof_sha256=sha(enc(proof)),input_nodes_executed=48,
  full_byte_reread_reuses=70,source_verifications_actually_executed=56,
  complete_function_inverse_sha256=sha(enc(actual["complete_derivations"])),
  source_proof_results_cached=False,cross_profile_input_cache=False,
  original_module_or_function_modified=False,closed=True,source_admission_moved_outside_runtime_deadline=False,
  whole_runtime_timeout_seconds=1800,reference_timeout_seconds=300,
  independently_recomputed_complete800_in_this_invocation=1)
 inputs.source_input_seconds=time.monotonic()-started
 return built,canonical,proof
