#!/usr/bin/env python3
"""Explicit supervisor identity for the unchanged complete fixed-reference custody reader."""
import ast,hashlib,json,stat,sys,types
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent
ROOT=Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch");T=ROOT/"tools/current_runtime"
PARENT=T/"logsoftmax_private_nan1257_runtime_qualification_v2"
PARENT_CONTRACT="488f7032f8370208b2cb1a9a5f93b2bc3ff39962d62849a24583df5235a938c1"
PARENT_PROFILE="f8db9027b1140f0d31a0275b6c5580ace0e61cbce0db516f9b87a0a96622f63c"
PARENT_RUN="67c576c1a10ecc6c7901ddb2042cf4251755f8335e70108a98896b358f138760"
CUSTODY=ROOT/"tests/pinned_reference_custody.py"
CUSTODY_SHA="fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
READ_SHA="709592da679c78297e6207f1d0d33eaeaa47b7833c9d079a2a495e1327354c78"
DERIVED_READ_SHA="f733b09f4eab71e2d92b05cc6f90ffcf7cfc95b30f5f2f39b9b832b7d91587c5"
TRANSFORMED_MODULE_SHA="256294d09daa1e299661a6be3752f36635f289c41972e1cde25364f466271d94"
SOURCE="7b29179f6f56c95f7cc05a2090e3574ba12f927507cb4f1f9a9afc07871ff51e"
BUILD_SHA="5340b2bbbf9d7c6ce26b6b5b07d7e93ff79da7305129636d8084a329af4a678d"
IMAGE="0c748a2ac78b4d397fc779b8a49e4551640ca057f2108362889b6524bb50da05"
CANONICAL="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
RUN_REL="tools/current_runtime/logsoftmax_private_nan1257_runtime_qualification_v3/run.py"
LOCAL={"source_profile.py","custody_reader.py","custody-read-derivation.json","run.py","run-derivation.json",
 "source_controls.py","source-controls-derivation.json","origin/run.py","origin/source_profile.py",
 "origin/source-contract.json","origin/pinned_reference_custody.py","origin/check-supervisor-identity.py","README.md"}
EDITS=[
 ("parent_script==bind(repo/PurePosixPath(script_relative).with_name('run.py'))",
  "parent_script==bind(repo/_declared_runner_relative,_declared_runner_sha256)"),
 ("parent['script']['path']==paths['repository']+'/'+str(PurePosixPath(script_relative).with_name('run.py'))",
  "parent['script']['path']==paths['repository']+'/'+_declared_runner_relative")]
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(ok,message):
 if not ok:raise ValueError("explicit1257 reference supervisor identity: "+message)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(items):
 out={}
 for k,v in items:need(k not in out,"duplicate JSON key");out[k]=v
 return out
def decode(raw):return json.loads(raw,object_pairs_hook=unique)
def read_source(path,pin=None):
 path=Path(path);before=path.lstat()
 need(path.is_absolute()and path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode)and before.st_nlink==1,"canonical complete source "+str(path))
 raw=path.read_bytes();after=path.lstat()
 fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(fields(before)==fields(after)and len(raw)==before.st_size and(pin is None or sha(raw)==pin),"stable entire source "+str(path))
 return raw
def capture(bind,path,pin=None):
 raw=read_source(path,pin);need(bind(Path(path),pin)==raw,"every complete source byte captured "+str(path));return raw
def pin_ok(pin):return type(pin)is str and len(pin)==64 and all(c in"0123456789abcdef"for c in pin)
def validate_contract(c):
 fields={"schema","source_sha256","functions","build_sha256","native_sha256","canonical800_sha256",
 "parent_runtime_directory","parent_runtime_contract_sha256","parent_runtime_profile_sha256","parent_runtime_run_sha256",
 "reference_custody_path","reference_custody_sha256","runner_relative","original_cases","original_actual_autograd_cases",
 "original_protocol_controls","original_allocation_recoveries","original_native_sessions","whole_runtime_timeout_seconds",
 "reference_timeout_seconds","independent_complete_source_recomputations","source_proof_results_cached","cross_profile_input_cache",
 "source_admission_moved_outside_runtime_deadline","original_reference_modified","native_execution_performed",
 "native_qualification_transferred","full_pytorch_rewrite_complete","local_inputs","publication_scope"}
 need(type(c)is dict and set(c)==fields,"exact whole identity contract fields")
 exact={"schema":"heptatorch.logsoftmax1257.original-forward-nograd.explicit-reference-supervisor.v3",
 "source_sha256":SOURCE,"build_sha256":BUILD_SHA,"native_sha256":IMAGE,"canonical800_sha256":CANONICAL,
 "parent_runtime_directory":str(PARENT),"parent_runtime_contract_sha256":PARENT_CONTRACT,
 "parent_runtime_profile_sha256":PARENT_PROFILE,"parent_runtime_run_sha256":PARENT_RUN,
 "reference_custody_path":str(CUSTODY),"reference_custody_sha256":CUSTODY_SHA,"runner_relative":RUN_REL,
 "publication_scope":"SOURCE_ONLY_NO_RUNTIME_QUALIFICATION"}
 for k,v in exact.items():need(type(c[k])is type(v)and c[k]==v,"complete declared identity "+k)
 for k,v in {"functions":1257,"original_cases":462,"original_actual_autograd_cases":243,"original_protocol_controls":37,
 "original_allocation_recoveries":3,"original_native_sessions":465,"whole_runtime_timeout_seconds":1800,
 "reference_timeout_seconds":300,"independent_complete_source_recomputations":2}.items():
  need(type(c[k])is int and c[k]==v,"unchanged original count or budget "+k)
 for k in("source_proof_results_cached","cross_profile_input_cache","source_admission_moved_outside_runtime_deadline",
 "original_reference_modified","native_execution_performed","native_qualification_transferred","full_pytorch_rewrite_complete"):
  need(c[k]is False,"no acceptance transfer or reference/deadline change "+k)
 need(type(c["local_inputs"])is dict and set(c["local_inputs"])==LOCAL,"exact complete local source census")
 for n,pin in c["local_inputs"].items():need(pin_ok(pin),"full local source pin "+n)
 for n,pin in{"origin/run.py":PARENT_RUN,"origin/source_profile.py":PARENT_PROFILE,
 "origin/source-contract.json":PARENT_CONTRACT,"origin/pinned_reference_custody.py":CUSTODY_SHA,
 "origin/check-supervisor-identity.py":"ff33116b3d03696caccc3052f70533e93e26f2ca30747bb1ad16dcac8052a02e"}.items():
  need(c["local_inputs"][n]==pin,"unchanged complete original "+n)
 return c
def inverse(derived,origin,record):
 need(type(derived)is bytes and type(origin)is bytes and record["original_sha256"]==sha(origin)
  and record["derived_sha256"]==sha(derived),"whole inverse endpoints")
 text=derived.decode()
 for edit in reversed(record["edits"]):
  need(set(edit)=={"old","new","count"}and edit["count"]==1 and type(edit["old"])is str
   and type(edit["new"])is str and text.count(edit["new"])==1,"one bounded complete inverse anchor")
  text=text.replace(edit["new"],edit["old"],1)
 need(text.encode()==origin,"whole original source recovered without omitted bytes")
 return True
def framework(bind,expected_contract_sha256=None):
 raw=capture(bind,HERE/"source-contract.json",expected_contract_sha256)
 c=validate_contract(decode(raw));need(enc(c)==raw,"canonical complete contract")
 files={n:capture(bind,HERE/n,pin)for n,pin in c["local_inputs"].items()}
 for n,path,pin in[("origin/run.py",PARENT/"run.py",PARENT_RUN),
 ("origin/source_profile.py",PARENT/"source_profile.py",PARENT_PROFILE),
 ("origin/source-contract.json",PARENT/"source-contract.json",PARENT_CONTRACT),
 ("origin/pinned_reference_custody.py",CUSTODY,CUSTODY_SHA)]:
  need(files[n]==capture(bind,path,pin),"same original complete physical entity "+n)
 inverse(files["run.py"],files["origin/run.py"],decode(files["run-derivation.json"]))
 inverse(files["source_controls.py"],files["origin/check-supervisor-identity.py"],decode(files["source-controls-derivation.json"]))
 d=decode(files["custody-read-derivation.json"])
 need(set(d)=={"schema","original_module_sha256","original_body_sha256","derived_body_sha256","whole_transformed_module_sha256","edits",
 "complete_body_inverse","complete_module_inverse","original_source_object_modified"}
 and d["schema"]=="heptatorch.explicit-reference-supervisor-whole-source-identity.v3"
 and d["original_module_sha256"]==CUSTODY_SHA and d["original_body_sha256"]==READ_SHA
 and d["derived_body_sha256"]==DERIVED_READ_SHA and d["whole_transformed_module_sha256"]==TRANSFORMED_MODULE_SHA
 and d["edits"]==[dict(before=b,after=a,count=1)for b,a in EDITS]
 and d["complete_body_inverse"]is True and d["complete_module_inverse"]is True
 and d["original_source_object_modified"]is False,"exact complete two-expression reader inverse")
 identity=dict(schema="heptatorch.actual-reference-supervisor-declaration.v3",runtime_source_contract_sha256=sha(raw),
  runner_relative=RUN_REL,runner_sha256=c["local_inputs"]["run.py"],reference_custody_sha256=CUSTODY_SHA,
  original_read_sha256=READ_SHA,derived_read_sha256=DERIVED_READ_SHA,whole_transformed_module_sha256=TRANSFORMED_MODULE_SHA,
  original_reference_bytes_unchanged=True,entire_original_custody_checks_retained=True,original_module_or_function_modified=False)
 return c,identity
def derive_reader(original,raw,relative,pin):
 need(type(raw)is bytes and sha(raw)==CUSTODY_SHA and Path(original.__file__)==CUSTODY,"original complete fixed reference helper")
 need(type(relative)is str and pin_ok(pin),"explicit role and full runner SHA")
 path=PurePosixPath(relative)
 need(not path.is_absolute()and str(path)==relative and".."not in path.parts
  and relative.startswith("tools/current_runtime/")and relative.endswith("/run.py"),"explicit bounded producer role")
 original_read=original.read;original_globals=dict(original.__dict__)
 tree=ast.parse(raw);nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="read"]
 need(len(nodes)==1,"one complete original custody function")
 n=nodes[0];body="".join(raw.decode().splitlines(keepends=True)[n.lineno-1:n.end_lineno])
 need(sha(body.encode())==READ_SHA,"complete original read body")
 derived=body
 for before,after in EDITS:
  need(derived.count(before)==1,"one exact original role expression");derived=derived.replace(before,after,1)
 back=derived
 for before,after in reversed(EDITS):
  need(back.count(after)==1,"one exact derived role expression");back=back.replace(after,before,1)
 transformed=raw.replace(body.encode(),derived.encode(),1)
 need(back==body and raw.count(body.encode())==1
  and transformed.replace(derived.encode(),body.encode(),1)==raw
  and sha(derived.encode())==DERIVED_READ_SHA and sha(transformed)==TRANSFORMED_MODULE_SHA,
  "complete original body and module inverses")
 env=dict(original.__dict__,_declared_runner_relative=relative,_declared_runner_sha256=pin)
 exec(compile(derived,str(HERE/"custody_reader.py")+"::whole-derived-original-read","exec",dont_inherit=True,optimize=0),env)
 need(original.read is original_read and all(original.__dict__[k]is v for k,v in original_globals.items()),
  "original module and function objects unchanged")
 return env["read"]
def read(original,repository,directory,execution,report,bind,script_relative,allow,declared_identity):
 need(Path(repository)==ROOT and script_relative=="tests/forward_nograd/reference.py"and allow is False,
  "unchanged strict original reference role")
 need(type(declared_identity)is dict and pin_ok(declared_identity.get("runtime_source_contract_sha256")),
  "mandatory complete declaration from actual profile")
 c,identity=framework(bind,declared_identity["runtime_source_contract_sha256"])
 need(declared_identity==identity,"entire explicit identity is reproduced by pure reader")
 raw=capture(bind,CUSTODY,CUSTODY_SHA)
 reader=derive_reader(original,raw,c["runner_relative"],c["local_inputs"]["run.py"])
 proof=reader(repository,directory,execution,report,bind,script_relative,allow)
 need(proof["installed_wheel_members_verified"]==12567 and len(proof["original_checks"])==11
  and all(v is True for v in proof["original_checks"].values()),"all original complete custody predicates")
 return proof
