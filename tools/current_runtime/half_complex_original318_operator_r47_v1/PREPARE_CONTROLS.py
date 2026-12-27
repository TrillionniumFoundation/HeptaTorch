#!/usr/bin/env python3
"""Prepare two pinned original318 requests; never launch native or compiler processes."""
import argparse,ast,hashlib,json,os,re,stat,sys,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
READS={}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return{k:e[k]for k in("bytes","sha256")}
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  def physical(v):return tuple(getattr(v,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns"))
  s=os.fstat(f.fileno());assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
  before=physical(s);b=f.read();assert before==physical(os.fstat(f.fileno()))==physical(p.stat())
 assert pin(b)==ident(e);READS[str(p)]=dict(e);return b
def put(p,x):
 b=x if isinstance(x,bytes)else enc(x);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def definition(raw,name):
 nodes=[n for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==name];assert len(nodes)==1
 n=nodes[0];return b"".join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
def invert_dict(before,after):
 changes=[]
 for key in sorted(set(before)|set(after)):
  if (key in before)!=(key in after)or before.get(key)!=after.get(key):
   changes.append(dict(key=key,before_present=key in before,after_present=key in after,before=before.get(key),after=after.get(key)))
 f=dict(before);r=dict(after)
 for c in changes:
  if c["after_present"]:f[c["key"]]=c["after"]
  else:f.pop(c["key"])
 for c in reversed(changes):
  if c["before_present"]:r[c["key"]]=c["before"]
  else:r.pop(c["key"])
 assert f==after and r==before
 return changes
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument("--endpoint",type=Path,required=True);ap.add_argument("--endpoint-sha256",required=True)
 ap.add_argument("--read-map",type=Path);ap.add_argument("--read-map-sha256")
 ap.add_argument("--python",type=Path);ap.add_argument("--output",type=Path,required=True)
 ap.add_argument("--idempotency-prefix",required=True)
 a=ap.parse_args();assert not sys.flags.optimize
 assert re.fullmatch(r"[0-9a-f]{64}",a.endpoint_sha256)
 assert re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]{0,150}",a.idempotency_prefix)
 output=a.output.resolve();output.mkdir(parents=True,exist_ok=False)
 report=dict(schema="r47.half-complex-original318-controls-preparation.v1",status="STARTED",native_executed=False,compiler_executed=False,actual318=None)
 try:
  lock_raw=(HERE/"LOCK.json").read_bytes();lock=json.loads(lock_raw)
  manifest_raw=(HERE/"PACKAGE_MANIFEST.json").read_bytes();assert pin(manifest_raw)==lock["manifest"]
  manifest=json.loads(manifest_raw);files={}
  for rel,e in manifest["files"].items():
   p=(HERE/rel).resolve();assert p.is_relative_to(HERE)
   files[rel]=read(dict(path=str(p),**e))
  old=files["original/NATIVE_LOW_RANK_HALF318.py"];new=files["NATIVE_LOW_RANK_HALF318.py"]
  original_q_raw=files["original/REQUEST.raw.json"];original_l_raw=files["original/LAUNCH.json"]
  oq=json.loads(original_q_raw);ol=json.loads(original_l_raw);X=json.loads(files["CONTROLLER_INVERSE.json"])
  assert X["whole_before_utf8"].encode()==old and X["whole_after_utf8"].encode()==new
  forward=old.decode()
  for c in X["exact_edits"]:
   assert forward.count(c["before"])==1;forward=forward.replace(c["before"],c["after"],1)
  assert forward.encode()==new
  for c in reversed(X["exact_edits"]):
   assert forward.count(c["after"])==1;forward=forward.replace(c["after"],c["before"],1)
  assert forward.encode()==old
  ast.parse(new);ast.parse(files["SOURCE_COLD_BINDING.py"])
  for name in("GENERIC_SOURCE_CHAIN.py","OPERATOR_RECORDS.py"):ast.parse(files[name])
  for name,p in X["original_functions"].items():
   b=definition(old,name);assert b==definition(new,name)and pin(b)==p
  assert ol["stdin"].encode()==original_q_raw
  assert ol["timeout_seconds"]==1200 and ol["memory_max_bytes"]==4294967296 and ol["env"]=={"PYTHONHASHSEED":"0"}and ol["cwd"]=="/home/qq/HeptaTorch-work"
  endpoint_path=a.endpoint.resolve(strict=True);endpoint_raw=read(dict(path=str(endpoint_path),bytes=endpoint_path.stat().st_size,sha256=a.endpoint_sha256));endpoint=json.loads(endpoint_raw)
  assert endpoint["status"]=="FROZEN_ACTUAL_SOURCE_COLD_NOT_318"
  assert all(endpoint.get(k)is not None for k in("source_index","cold_source_index","native","cold_report","cold_authority","cold_request","cold_report_status","cold_original_executable","cold_original_args","cold_original_cwd","product_spec","tools"))
  mapping={}
  if a.read_map is not None:
   assert a.read_map_sha256 and re.fullmatch(r"[0-9a-f]{64}",a.read_map_sha256)
   p=a.read_map.resolve(strict=True);map_raw=read(dict(path=str(p),bytes=p.stat().st_size,sha256=a.read_map_sha256))
   mapping=json.loads(map_raw);put(output/"ORIGINAL_READ_MAP.json",map_raw)
  else:assert a.read_map_sha256 is None
  for old_path,row in mapping.items():
   assert set(row)=={"original","current"} and set(row["original"])==set(row["current"])=={"path","bytes","sha256"}
   assert row["original"]["path"]==old_path and ident(row["original"])==ident(row["current"])
  parent_q=put(output/"original"/"REQUEST.raw.json",original_q_raw)
  parent_c=put(output/"original"/"NATIVE_LOW_RANK_HALF318.py",old)
  put(output/"original"/"LAUNCH.json",original_l_raw)
  worker=put(output/"NATIVE_LOW_RANK_HALF318.py",new)
  control_inverse=put(output/"CONTROLLER_INVERSE.json",files["CONTROLLER_INVERSE.json"])
  binding=put(output/"SOURCE_COLD_BINDING.py",files["SOURCE_COLD_BINDING.py"])
  adapter_files={name:put(output/name,files[name])for name in("GENERIC_SOURCE_CHAIN.py","OPERATOR_RECORDS.py")}
  endpoint_pin=put(output/"ENDPOINT.json",endpoint_raw)
  def add_map(original,current):
   assert ident(original)==ident(current)
   if original["path"]in mapping:
    row=mapping[original["path"]];assert row["original"]==original and read(row["current"])==read(current)
   else:mapping[original["path"]]=dict(original=original,current=current)
  if endpoint.get("source_variant")=="final_generic_fill":
   add_map(endpoint["generic_chain"]["module"],adapter_files["GENERIC_SOURCE_CHAIN.py"])
  if endpoint.get("cold_authority_kind")=="local_operator_v1":
   add_map(endpoint["cold_operator"]["verifier"],adapter_files["OPERATOR_RECORDS.py"])
  add_map(oq["worker"],parent_c)
  fixed=json.loads(files["FIXED_INPUTS.json"])
  for name,rel in(("population","original/POPULATION318.json"),("strict_comparer","original/STRICT_SCALAR_PROTOCOL_COMPARE.py"),("reference_report","original/REFERENCE_REPORT.json")):
   current=put(output/rel,files[rel]);add_map(fixed[name],current)
  python_path=(a.python or Path(oq["python"]["path"])).resolve(strict=True)
  python_pin=dict(path=str(python_path),**ident(oq["python"]));read(python_pin);add_map(oq["python"],python_pin)
  def rebound(e):
   row=mapping.get(e["path"])
   if row is None:return read(e)
   assert {k:e[k]for k in("path","bytes","sha256")}==row["original"]
   return read(row["current"])
  module=types.ModuleType("current_original318_source_cold_preflight")
  module.__file__=binding["path"];exec(compile(files["SOURCE_COLD_BINDING.py"],binding["path"],"exec"),module.__dict__)
  current_index,fact=module.verify(rebound,endpoint)
  assert current_index==json.loads(rebound(endpoint["source_index"]))
  fact_pin=put(output/"READ_BOUND_SOURCE_COLD_CLIENT_FACT.json",fact)
  resources={"timeout_seconds":1200,"memory_max_bytes":4294967296,"cwd":"/home/qq/HeptaTorch-work","env":{"PYTHONHASHSEED":"0"},"batch_size":128,"native_timeout_seconds":30,"replay_timeout_seconds":10}
  roles={};inverses={}
  for role in("matching","canonical"):
   request=dict(schema="r47.half-complex-original318-native-request.v1",output=str(output/"native"/role),client_kind=role,
    worker=worker,original_worker=parent_c,original_request=parent_q,controller_inverse=control_inverse,
    endpoint=endpoint_pin,current_binding=binding,read_rebindings=mapping,original_resources=resources,
    purpose="Complete original318 on one explicitly bound new source/cold/native with the "+role+" client14; no inherited native passes")
   qraw=enc(request);qp=put(output/role/"REQUEST.raw.json",qraw)
   launch=dict(ol,executable=str(python_path),args=["-I","-S","-B",worker["path"]],
    idempotency_key=a.idempotency_prefix+"-"+role,stdin=qraw.decode())
   assert all(launch[k]==ol[k]for k in ol if k not in("executable","args","idempotency_key","stdin"))
   lp=put(output/role/"LAUNCH.json",launch)
   launch_raw=Path(lp["path"]).read_bytes()
   inverses[role]=dict(request=dict(before=fixed["native_request"],after=qp,whole_before_utf8=original_q_raw.decode(),whole_after_utf8=qraw.decode(),changes=invert_dict(oq,request)),
    launch=dict(before=fixed["native_launch"],after=lp,whole_before_utf8=original_l_raw.decode(),whole_after_utf8=launch_raw.decode(),changes=invert_dict(ol,launch)),
    selected_client14=current_index["canonical_client14"if role=="canonical"else"client14"],original_resources_preserved=True)
   roles[role]=dict(request=qp,launch=lp,actual_job=None,actual318=None)
  original_reference_check=files["original/REFERENCE_CHECK.py"]
  assert original_reference_check in old
  reference_namespace=dict(json=json,read=rebound,pin=pin,enc=enc,q=oq)
  exec(compile(definition(old,"authority"),"original-authority-function","exec"),reference_namespace)
  exec(compile(original_reference_check,"original-complete-reference-check","exec"),reference_namespace)
  assert len(reference_namespace["selected_cases"])==len(reference_namespace["selected_expected"])==318
  assert reference_namespace["population"]["original_case_ids"]==json.loads(files["original/POPULATION318.json"])["original_case_ids"]
  for key in("common","fixed_reference_controller","reference_controller","strict_comparer"):
   ast.parse(rebound(oq[key]),filename=oq[key]["path"])
  for e in oq["owner_dependencies"].values():
   assert e["path"]not in mapping or mapping[e["path"]]["current"]["path"]==e["path"]
   ast.parse(rebound(e),filename=e["path"])
  inverse_pin=put(output/"COMPLETE_TWO_ROLE_CQL_FORWARD_INVERSE.json",dict(
   schema="r47.half-complex-original318-two-role-cql.v1",controller=control_inverse,roles=inverses,
   original_resources=resources,reference_check_bytes=pin(original_reference_check),
   all_original_observation_functions_unchanged=True,all_reference_and_population_bytes_checked=True,
   native_execution_performed=False))
  report.update(status="PREPARED_ORIGINAL318_REQUESTS_NATIVE_NOT_RUN",endpoint=endpoint_pin,source_cold_fact=fact_pin,
   roles=roles,complete_cql_inverse=inverse_pin,reference=dict(report=oq["reference"],
   observations=reference_namespace["ref"]["observations"],population=oq["half_subset_population"],
   common=oq["common"],strict_comparer=oq["strict_comparer"],original_reference_authority=oq["reference_authority"]),
   native_scope_each_role=318,prior_native_result_inherited=False,original_14_functions_unchanged=True,
   package_manifest=lock["manifest"],original_resources=resources)
  for e in list(READS.values()):read(e)
  report["all_read_inputs_unchanged"]=True;report["inputs"]=READS
  rp=put(output/"REPORT.json",report);hp=put(output/"HANDOFF.json",dict(report=rp,roles=roles,complete_cql_inverse=inverse_pin,native_execution_performed=False))
  print(json.dumps(dict(status=report["status"],handoff=hp,report=rp),sort_keys=True));return 0
 except BaseException as exc:
  report.update(status="FAIL_ORIGINAL318_CONTROL_PREPARATION",error_type=type(exc).__name__,error=str(exc),traceback=traceback.format_exc())
  rp=put(output/"FAILURE_REPORT.json",report)
  print(json.dumps(dict(status=report["status"],report=rp),sort_keys=True),file=sys.stderr);return 1
if __name__=="__main__":raise SystemExit(main())
