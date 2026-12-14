#!/usr/bin/env python3
"""Independently assemble final1542 SOURCE after preserved local137; no remote execution."""
from pathlib import Path
import ast,contextlib,hashlib,importlib.util,io,json,re,resource,stat,sys,time,types
HERE=Path(__file__).resolve().parent
PRIOR=HERE/"frozen-inputs"
Q=HERE/"source-package-final-v1"
OUT=HERE/"local-source-static-final-v1"
REMOTE_Q="/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_rankn_adview1542_source_v1"
REMOTE_O="/home/qq/heptatorch-work/20261210-96be4b2d/tensor-rankn-adview1542-draft-v1/source-v1"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,expected=None):
 p=Path(path);a=p.lstat();raw=p.read_bytes();b=p.lstat()
 fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and fields(a)==fields(b)and len(raw)==a.st_size,"complete stable single-link input "+str(p))
 if expected:
  for k,v in pin(raw).items():need(v==expected[k],"whole pin "+str(p)+" "+k)
 return raw
def emit(path,raw,mode=0o644):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw)
 path.chmod(mode);need(read(path)==raw and stat.S_IMODE(path.lstat().st_mode)==mode,"create-only exact output")
def module(path,name):
 raw=read(path);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def deny(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp","socket.connect","resource.prlimit","resource.setrlimit"):raise RuntimeError("local SOURCE-only review")
 if event=="import"and args and(args[0]=="torch"or args[0].startswith("torch.")):raise RuntimeError("no Torch")
def main():
 need(not Q.exists()and not OUT.exists(),"fresh local namespace");Q.mkdir();OUT.mkdir()
 sys.addaudithook(deny);started=time.monotonic()
 payload=json.loads(read(HERE/"parent-v2-payload.json"));actual=json.loads(read(HERE/"parent1584f-complete-root-closed.json"))
 authority_raw=read(HERE/"parent1584f-authority.json");authority=json.loads(authority_raw)
 copies=json.loads(authority["request"]["stdin"])["copy_files"];parent_rows={**copies,**payload["inline_files"]}
 need(len(parent_rows)==96,"complete parent96")
 for name,row in parent_rows.items():
  raw=read(HERE/"parent-package"/name,row);need(stat.S_IMODE((HERE/"parent-package"/name).lstat().st_mode)==row["mode"],"whole original parent mode")
  emit(Q/"history/parent1524"/name,raw,row["mode"])
 for name,row in payload["auxiliary_files"].items():emit(Q/"history/parent-tools"/name,read(HERE/"parent-auxiliary"/name,row),row["mode"])
 parent_namespace=str(json.loads(payload["inline_files"]["source-contract.json"]["text"])["planned_namespace"])
 parent_output=json.loads(authority["request"]["stdin"])["output"]
 complete_actual={}
 for row in actual["complete_physical_text_files"]:
  path=row["path"]
  if path==parent_namespace+"/source-contract.json":name="source-contract.json"
  else:
   need(path.startswith(parent_output+"/"),"one exact original output namespace");name=path[len(parent_output)+1:]
  raw=row["text"].encode();need(pin(raw)=={k:row[k]for k in pin(raw)}and row["eof"]and len(raw)==row["size"],"full actual parent body")
  emit(Q/"history/actual1584f"/name,raw);complete_actual[name]=dict(path=path,**pin(raw),version=row["version"])
 emit(Q/"history/actual1584f/authority.json",authority_raw)
 root_closure_raw=read(HERE/"parent1584f-root-closure.json",dict(bytes=3853,sha256="e8d9253d7c55fd0a48da200208f225e39dd8497da951329f484bd06cc45dffe8",git_blob_sha1="2d1bebf4c8a14b49e5cd59879fd5aba3f96967e4"))
 emit(Q/"history/actual1584f/root-closure.json",root_closure_raw)
 parent=read(PRIOR/"parent1524.hepta",dict(bytes=4991576,sha256="9c0a59b100f20802542da564dc0f70af326bcc6b1e62a634d276fd0f5ba71807",git_blob_sha1="ccf031b134cc5b66195447b4f620e55ffbb65070"))
 emit(Q/"origin/parent1524.hepta",parent)
 frozen={}
 for path in sorted((PRIOR/"frozen-source").rglob("*")):
  if not path.is_file():continue
  name=path.relative_to(PRIOR/"frozen-source").as_posix();raw=read(path);emit(Q/"frozen1542"/name,raw);frozen[name]=pin(raw)
 need(len(frozen)==46,"all46 existing frozen members")
 deriv=json.loads(read(Q/"frozen1542/source-draft-v2/whole-derivation.json"))
 cfg=dict(schema="heptatorch.rankn-adview1542.project-config.v1",planned_namespace=REMOTE_Q,planned_output=REMOTE_O,parent=pin(parent),candidate=deriv["candidate"],changed=deriv["changed_originals"],added=deriv["added_functions"],frozen=frozen,parent_job=authority["job_id"],parent_request_key=authority["request"]["idempotency_key"],parent_namespace=parent_namespace,parent_project_sha256=payload["inline_files"]["project.py"]["sha256"],parent_contract_sha256=payload["inline_files"]["source-contract.json"]["sha256"],parent_root_closure=pin(root_closure_raw))
 original_project=payload["inline_files"]["project.py"]["text"];tree=ast.parse(original_project);lines=original_project.splitlines(keepends=True)
 helpers=[]
 for name in ["need","sha","read","functions","module","git"]:
  matches=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name==name];need(len(matches)==1,"one original helper")
  n=matches[0];helpers.append("".join(lines[n.lineno-1:n.end_lineno]))
 project=read(HERE/"project-final-bound-template.py.in").decode().replace("__CONFIG__",repr(cfg)).replace("__PARENT_HELPERS__","\n".join(helpers))
 need("__CONFIG__"not in project and "__PARENT_HELPERS__"not in project,"whole project assembly")
 emit(Q/"project.py",project.encode());emit(Q/"composition.json",js(cfg));emit(Q/"source_controls.py",read(HERE/"source-controls-final-bound.py.in"))
 rows={}
 for path in sorted(Q.rglob("*")):
  if path.is_file():rows[path.relative_to(Q).as_posix()]={**pin(read(path)),"mode":stat.S_IMODE(path.lstat().st_mode)}
 contract=dict(schema="heptatorch.rankn-adview1542.source-contract.v1",planned_namespace=REMOTE_Q,planned_output=REMOTE_O,source_sha256=cfg["candidate"]["sha256"],source_bytes=cfg["candidate"]["bytes"],functions=1542,parent_source_sha256=cfg["parent"]["sha256"],parent_source_bytes=cfg["parent"]["bytes"],parent_functions=1524,unchanged_parent_functions=1514,changed_parent_functions=cfg["changed"],added_functions=cfg["added"],local_inputs={n:r["sha256"]for n,r in rows.items()},local_modes={n:r["mode"]for n,r in rows.items()},source_variants=28,source_identity_refusals=56,typed_SSA_bodies=28,parent_actual_SOURCE_job=authority["job_id"],parent_actual_SOURCE_variants=97,parent_actual_SOURCE_identity_refusals=194,parent_actual_SOURCE_typed_roundtrips=71,wire=165,AD_view_source_cases=[36,37,38,39],native_numerical_view_cases_executed=[],compiler_executed=False,native_executed=False,reference_executed=False,HIA_interpreted=False,native_qualification_transferred=False,full_upstream_contract_qualified=False,model_results_development_evidence_only=True,partition_count="computed by unchanged original partitioner; no prefilled result",original_fixed_parser_and_limits=True,unsupported=["typed numerical backward","nonleaf or nested differentiable view","differentiable view creation under no_grad","retained gradients or hooks"])
 emit(Q/"source-contract.json",js(contract))
 ast_rows=[]
 for path in sorted(Q.rglob("*.py")):
  parsed=ast.parse(read(path),filename=str(path));ast_rows.append(dict(path=path.relative_to(Q).as_posix(),functions=sum(isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))for n in ast.walk(parsed))))
 p=module(Q/"project.py","local1542_complete_project");inputs=p.verify_inputs()
 candidate,proof=p.compose();need(candidate==read(PRIOR/"candidate1542.hepta")and p.verify_source(candidate)==proof and p.recover_parent(candidate)==parent,"actual complete composition/verify/inverse")
 emit(OUT/"aggregate.hepta",candidate);emit(OUT/"whole-derivation.json",read(Q/"frozen1542/source-draft-v2/whole-derivation.json"));emit(OUT/"source-proof.json",js(proof))
 toolkit=Q/"history/parent-tools/portable/HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2"
 build=module(toolkit/"build_portable.py","local1542_frozen_original_build")
 part=module(toolkit/"partition_portable.py","local1542_frozen_original_partitioner")
 rng=read(Q/"history/parent-tools/portable/HeptaTorch/tools/current_runtime/source/units/rng03.hepta")
 owners=read(toolkit/"owners.hepta");need(hashlib.sha256(rng).hexdigest()==build.SUPPORT["rng03"]and hashlib.sha256(owners).hexdigest()==build.SUPPORT["owners"],"original support inputs")
 parent_build=json.loads(read(Q/"history/actual1584f/source-build-contract.json"));need(build.LIMITS==parent_build["limits"],"all exact original limits")
 parsed=build.parse_source(candidate);units=part.partition(candidate,rng,owners,"rankn_adview1542")
 partition=OUT/"partition";partition.mkdir();emit(partition/"runtime.hepta",candidate)
 entries=[]
 for name,raw in units:emit(partition/(name+".hepta"),raw);entries.append(dict(name=name,path=name+".hepta",sha256=hashlib.sha256(raw).hexdigest()))
 manifest=dict(schema="heptatorch.complete-runtime-source.v1",name="rankn_adview1542",runtime=dict(path="runtime.hepta",sha256=hashlib.sha256(candidate).hexdigest(),**{k:parsed[k]for k in("functions","blocks","instructions")}),units=entries)
 emit(partition/"manifest.json",js(manifest));checked,checked_units,summary=build.check_sources(manifest,partition,lambda path,digest:read(path,dict(bytes=(Path(path).stat().st_size),sha256=digest,git_blob_sha1=pin(read(path))["git_blob_sha1"])))
 need(checked==candidate and len(checked_units)==len(units)==len(manifest["units"])and summary["functions"]==summary["complete_core_bodies_matched"]==1542,"actual computed complete partition")
 emit(partition/"partition.json",js(dict(status="PASS_LOCAL_ORIGINAL_SOURCE_ENVELOPE_PARTITION_ONLY",summary=summary,limits=build.LIMITS,compiler_executed=False,HIA_executed=False)))
 checker=module(Q/"frozen1542/verify_changed_ssa.py","local1542_frozen_28_body_checker");oldargv=sys.argv;capture=io.StringIO()
 try:
  sys.argv=[str(Q/"frozen1542/verify_changed_ssa.py"),str(OUT),str(OUT/"typed-ssa28.json")]
  with contextlib.redirect_stdout(capture):checker.main()
 finally:sys.argv=oldargv
 emit(OUT/"typed-ssa28-stdout.txt",capture.getvalue().encode())
 typed_raw=read(OUT/"typed-ssa28.json");typed=json.loads(typed_raw);need(len(typed["checked_bodies"])==28 and typed["functions"]==1542 and typed["unchanged_parent_bodies"]==1514,"all new and changed bodies source checked")
 need(typed_raw==read(Q/"frozen1542/local-typed-ssa-draft-v2-result.json"),"entire28 SSA result equal frozen original development output")
 controls=module(Q/"source_controls.py","local1542_source_identities");identity=controls.run(p,inputs,candidate);emit(OUT/"source-identities.json",js(identity))
 rows["source-contract.json"]={**pin(read(Q/"source-contract.json")),"mode":420}
 for name,row in rows.items():
  current=read(Q/name,row);need(stat.S_IMODE((Q/name).lstat().st_mode)==row["mode"],"final whole physical package mode")
 need({p.relative_to(Q).as_posix()for p in Q.rglob("*")if p.is_file()}==set(rows),"final entire package census")
 for path,data in inputs.items():need(read(path)==data,"final full inherited physical byte equality")
 emit(OUT/"package-manifest.json",js(rows))
 result=dict(status="PASS_LOCAL1542_COMPLETE_SOURCE_ASSEMBLY_PARENT1584F_PARSER_PARTITION_28_BODY_ONLY",source=pin(candidate),package_files=len(rows),source_contract=pin(read(Q/"source-contract.json")),parent_actual=proof["parent_actual_SOURCE"],functions=1542,unchanged_parent_functions=1514,changed_functions=10,added_functions=18,computed_partition_units=len(units),partition_summary=summary,limits=build.LIMITS,typed_SSA_bodies=28,identity_variants=identity["source_variants"],identity_refusals=identity["source_identity_refusals"],AST_modules=ast_rows,source_template=pin(read(HERE/"project-final-bound-template.py.in")),whole_helpers_copied_from_parent=6,source_control_scope="same28 whole variants and two exact captured predicates after complete physical admission",final_all_inputs_unchanged=True,local_peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,prior_local_exit137_preserved=True,remote_SOURCE_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False,reference_executed=False,HIA_interpreted=False,seconds=time.monotonic()-started)
 emit(OUT/"report.json",js(result));print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
