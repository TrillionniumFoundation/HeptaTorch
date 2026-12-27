import ast,base64,hashlib,json,os,sys,traceback,types
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 b=p.read_bytes();assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
Q=json.loads(base64.b64decode(sys.stdin.buffer.read()));root=Path(Q["new_root"]);oldroot=Path(Q["old_root"])
out=root.parent/"operator-adapter-static-v2";out.mkdir(parents=True,exist_ok=False)
def put(name,b):
 p=out/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
def defs(raw):
 t=ast.parse(raw);lines=raw.splitlines(keepends=True)
 return {n.name:b"".join(lines[n.lineno-1:n.end_lineno])for n in t.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
R=dict(schema="r47.original318.operator-adapter-actual-static.v2",status="STARTED",native_executed=False,compiler_executed=False,actual_final_generic_source=None,actual_new_cold=None,actual318=None)
try:
 files={n:read(dict(path=str(root/n),**e))for n,e in Q["files"].items()}
 for name,b in files.items():ast.parse(b,filename=name);compile(b,name,"exec")
 originals={n:read(e)for n,e in Q["original_operator"].items()}
 oldbinder=(oldroot/"SOURCE_COLD_BINDING.py").read_bytes();oldprepare=(oldroot/"PREPARE_CONTROLS.py").read_bytes()
 assert pin(oldbinder)=={"bytes":9786,"sha256":"bceb953e365a856e6d44268ce4890158529432f2e89bd89f18a3cc28b9b6bc47"}
 assert pin(oldprepare)=={"bytes":11562,"sha256":"44568cc1bea2d5c26a9d1ddd9d9e0072cff61f24fba908d09ed46a7d6c53437f"}
 allinverse={}
 for label,b,a in(("binding",oldbinder,files["SOURCE_COLD_BINDING.py"]),("preparer",oldprepare,files["PREPARE_CONTROLS.py"]),("operator_observer",originals["observer"],files["LOCAL_TASK_STAGE_ENTRY.py"]),("operator_supervisor",originals["runner"],files["RUN_LOCAL_TASK.py"])):
  inverse=dict(before=pin(b),after=pin(a),whole_before_utf8=b.decode(),whole_after_utf8=a.decode(),
   forward=dict(remove_complete_utf8=b.decode(),insert_complete_utf8=a.decode()),
   reverse=dict(remove_complete_utf8=a.decode(),insert_complete_utf8=b.decode()))
  assert inverse["forward"]["remove_complete_utf8"].encode()==b and inverse["forward"]["insert_complete_utf8"].encode()==a
  assert inverse["reverse"]["remove_complete_utf8"].encode()==a and inverse["reverse"]["insert_complete_utf8"].encode()==b
  allinverse[label]=inverse
 inverse_pin=put("COMPLETE_CONTROL_FORWARD_REVERSE.json",enc(allinverse))
 revision=json.loads(read(Q["interface_revision"]));published=read(Q["published_apply"])
 assert pin(published)=={"bytes":14403,"sha256":"d2dc986a480b4ad1c2798fd434b0c1b5fc77ed123a5fb9c9a22a66fe87674bcc"}
 for name,row in revision["files"].items():
  prior=row["whole_before_utf8"].encode();after=row["whole_after_utf8"].encode()
  assert pin(prior)=={k:row["before"][k]for k in("bytes","sha256")}and pin(after)=={k:row["after"][k]for k in("bytes","sha256")}
  assert files[name]==after
  value=prior
  for e in row["changes"]:
   a,b=e["before"].encode(),e["after"].encode();assert value.count(a)==1;value=value.replace(a,b,1)
  assert value==after
  for e in reversed(row["changes"]):
   a,b=e["before"].encode(),e["after"].encode();assert value.count(b)==1;value=value.replace(b,a,1)
  assert value==prior
 G=types.ModuleType("generic_source_chain_current");exec(compile(files["GENERIC_SOURCE_CHAIN.py"],"GENERIC_SOURCE_CHAIN.py","exec"),G.__dict__)
 assert G.APPLY==pin(published)
 generic=files["GENERIC_SOURCE_CHAIN.py"].decode()
 prior_generic=revision["files"]["GENERIC_SOURCE_CHAIN.py"]["whole_before_utf8"]
 import_guard='  for name,sig in prior["imports"].items():need(unit["imports"][name]==sig,"all old imports retained")'
 assert generic.count(import_guard)==prior_generic.count(import_guard)==1
 block=generic[generic.index(' nested_schema='):generic.index(' def parent_bind(path,digest):')]
 block="".join(line[1:]+"\n"for line in block.splitlines())
 def counts(value):
  local=dict(parent_index=value,need=G.need);exec(compile(block,"exact_parent_count_selection","exec"),local,local);return local["parent_counts"]
 values=dict(unit_count=64,functions=1,blocks=2,instructions=3,external_calls=4)
 nested=dict(schema="r47.half-complex-draft-source-index.v2",counts=dict(values))
 assert counts(nested)==values and counts(dict(values))==values
 same=dict(nested,**values);assert counts(same)==values
 count_negatives=[]
 trials=[
  ("nested_count_missing",{k:v for k,v in nested.items()if k!="counts"}),
  ("nested_conflicting_flat",dict(nested,functions=999)),
  ("nested_wrong_unit",dict(nested,counts=dict(values,unit_count=63))),
  ("nested_missing_member",dict(nested,counts={k:v for k,v in values.items()if k!="external_calls"})),
  ("nested_wrong_type",dict(nested,counts=[])),
  ("other_schema_not_rebound",dict(nested,schema="unknown"))]
 for label,value in trials:
  try:counts(value)
  except (ValueError,KeyError,TypeError):count_negatives.append(label)
  else:raise AssertionError(label)
 legacy=Q["legacy_region"]
 new=files["SOURCE_COLD_BINDING.py"].decode()
 assert legacy in oldbinder.decode()
 indented="".join(" "+line+"\n"for line in legacy.splitlines())
 assert new.count(indented)==1
 oldtail=oldbinder.decode()[oldbinder.decode().index(' need(J["status"]=='):oldbinder.decode().index(' fact={')]
 assert oldtail in new
 parse_calls={}
 for name in("SOURCE_COLD_BINDING.py","GENERIC_SOURCE_CHAIN.py"):
  parse_calls[name]=[ast.unparse(n)for n in ast.walk(ast.parse(files[name]))if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr=="parse_source"]
 assert parse_calls["SOURCE_COLD_BINDING.py"]==["m.parse_source(runtime)"]
 assert set(parse_calls["GENERIC_SOURCE_CHAIN.py"])=={"builder.parse_source(before['source82'][RT])","builder.parse_source(source[RT])","builder.parse_source(group[path], unit=True)"}
 V=types.ModuleType("actual_local_receipt");V.__file__=str(root/"OPERATOR_RECORDS.py");exec(compile(files["OPERATOR_RECORDS.py"],V.__file__,"exec"),V.__dict__)
 test=Q["record_test"];fact=V.verify(read,test["declaration"],test["expected"])
 assert fact["actual_exit_code"]==1 and fact["original_task_passed"]is False
 negatives=[]
 for name,key,val in(("timeout","timeout_seconds",600),("memory","memory_max_bytes",4294967296),("env","env",{}),("exit","exit_code",0),("cwd","cwd","/home/qq")):
  expected=dict(test["expected"]);expected[key]=val
  try:V.verify(read,test["declaration"],expected)
  except (ValueError,AssertionError):negatives.append(name)
  else:raise AssertionError(name)
 for name in("manager_query","kill_own_unit","read","put"):
  assert defs(originals["runner"])[name]==defs(files["RUN_LOCAL_TASK.py"])[name]
 original_manifest_raw=(oldroot/"PACKAGE_MANIFEST.json").read_bytes();assert pin(original_manifest_raw)==Q["old_manifest"]
 M=json.loads(original_manifest_raw);controls=out/"controls";controls.mkdir()
 frozen={}
 for name,e in M["files"].items():
  b=read(dict(path=str(oldroot/name),**e));frozen[name]=b
 for name,b in files.items():frozen[name]=b
 manifest=dict(schema="r47.original318.operator-controls.v1",files={n:pin(b)for n,b in frozen.items()},parent_manifest=Q["old_manifest"])
 mb=enc(manifest);lb=enc(dict(schema="r47.original318.operator-controls-lock.v1",manifest=pin(mb),status="AWAIT_ACTUAL_FINAL_GENERIC_SOURCE_AND_COLD",native_executed=False))
 frozen["PACKAGE_MANIFEST.json"]=mb;frozen["LOCK.json"]=lb
 for name,b in frozen.items():put("controls/"+name,b)
 P=types.ModuleType("pending_rejection");P.__file__=str(controls/"PREPARE_CONTROLS.py");exec(compile(files["PREPARE_CONTROLS.py"],P.__file__,"exec"),P.__dict__)
 oldargv=sys.argv[:]
 try:
  ep=controls/"PENDING_ENDPOINT.json"
  sys.argv=[P.__file__,"--endpoint",str(ep),"--endpoint-sha256",pin(ep.read_bytes())["sha256"],"--output",str(out/"pending-rejection"),"--idempotency-prefix","r47-original318-operator-pending-static"]
  code=P.main()
 finally:sys.argv=oldargv
 failure=json.loads((out/"pending-rejection/FAILURE_REPORT.json").read_bytes())
 assert code==1 and failure["status"]=="FAIL_ORIGINAL318_CONTROL_PREPARATION"and failure["native_executed"]is False
 R.update(status="PASS_PYTHON_INTERFACES_ORIGINAL_RECORD_CHECK_AND_PENDING_REJECTION_ONLY",files={n:dict(path=str(root/n),**pin(b))for n,b in files.items()},
  complete_inverse=inverse_pin,original_legacy_H_predicates_preserved=True,original64_object_link_stack_tail_unchanged=True,
  original_manager_read_write_helpers_unchanged=True,full_envelope_parser_calls=parse_calls,record_fact=fact,negative_checks=negatives,
  pending_rejection=dict(exit_code=code,report=dict(path=str(out/"pending-rejection/FAILURE_REPORT.json"),**pin((out/"pending-rejection/FAILURE_REPORT.json").read_bytes()))),
  ready_operator_supervisor=files["RUN_LOCAL_TASK.py"].decode().count("RuntimeMaxSec=")==1,
  source_runtime_gate_executed=False,interface_revision=Q["interface_revision"],published_generic_apply=Q["published_apply"],nested_parent_count_selection=dict(positive_cases=3,negative_cases=count_negatives,scope="exact schema-selection block only; not a full source gate"),old_import_preservation_unchanged=True)
except BaseException as e:R.update(status="FAIL_OPERATOR_STATIC_CHECK",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc())
rp=put("REPORT.json",enc(R));print("R47_OPERATOR_STATIC_V2 "+json.dumps(dict(report=rp,report_base64=base64.b64encode(enc(R)).decode()),separators=(",",":")),flush=True)
raise SystemExit(0 if R["status"].startswith("PASS")else 1)
