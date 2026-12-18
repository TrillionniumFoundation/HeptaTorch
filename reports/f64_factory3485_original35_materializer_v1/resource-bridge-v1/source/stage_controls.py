"""Independent whole-stage source refusals for the generated current37 bridge."""
from pathlib import Path
import ast,hashlib,importlib.util,json,sys
ROOT=Path(__file__).resolve().parent
PKG=ROOT/"repository/tools/current_runtime/f64_factory3485_original35_materializer_v1"
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(p):
 b=p.read_bytes();s=p.lstat()
 return dict(bytes=len(b),sha256=sha(b),physical={k:getattr(s,k) for k in
  ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")})
def load(p,n):
 raw=p.read_bytes();s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);assert p.read_bytes()==raw;return m
def main():
 bridge=load(PKG/"resource_bridge.py","_resource_source_stage_controls")
 rewrite=load(PKG/"basis/rewrite.py","_unchanged_resource_source_inverse")
 raw=(ROOT/"basis/parent-generated-command-routes.py").read_bytes()
 paths=[Path(__file__).resolve(),ROOT/"basis/parent-generated-command-routes.py",
  PKG/"basis/rewrite.py",PKG/"basis/command_routes.py",*bridge.source_paths()]
 before={str(p):pin(p) for p in paths}
 out=ROOT/"stage-controls-actual-v1";out.mkdir()
 changed,inverse=bridge.derive(raw,rewrite)
 assert inverse["whole_file_inverse_exact"] and inverse["changed_definitions"]==[
  "resource_half_audit_path","resource_original_domain"]
 back=changed
 for row in reversed(inverse["replacements"]):
  assert back.count(row["after"].encode())==1
  back=back.replace(row["after"].encode(),row["before"].encode(),1)
 assert back==raw
 old=load(PKG/"basis/command_routes.py","_original_rejecting_audit")
 assert bridge.function(raw,"resource_half_audit_path")==bridge.function(
  (PKG/"basis/command_routes.py").read_bytes(),"resource_half_audit_path")
 rows=[]
 def reject(label,action):
  try:action()
  except (ValueError,AssertionError) as e:rows.append(dict(label=label,error=type(e).__name__,message=str(e)))
  else:raise AssertionError("accepted source mutation: "+label)
 for label,a,b in [
  ("changed-original-audit-body",b"unchanged original audit/lookup body: ",b"changed original audit/lookup body: "),
  ("missing-original-audit-call",b"audit=resource_half_audit_path(actual,historical,rt,bind)",b"audit={}"),
  ("wrong-source-argument",b"source=rt.actual_source(bind)",b"source=rt.actual_source(None)"),
  ("changed-source-restore",b"canonical,inverse=rt.restore_canonical(source,bind)",b"canonical,inverse=rt.restore_canonical(canonical,bind)"),
  ("changed-fusion-predicate",b"tuple(historical_proof['changed_R4_obligations'])==changed",b"True"),
  ("removed-runtime-source-binding",b"    rt=runtime(bind)\n    source=rt.actual_source(bind)\n    canonical,inverse=rt.restore_canonical(source,bind)\n    actual,historical=functions(source),functions(canonical)\n",
     b"    rt=runtime(None)\n    source=rt.actual_source(bind)\n    canonical,inverse=rt.restore_canonical(source,bind)\n    actual,historical=functions(source),functions(canonical)\n"),
 ]:
  assert a!=b and raw.count(a)>=1,label
  mutant=raw.replace(a,b,1)
  reject(label,lambda mutant=mutant:bridge.derive(mutant,rewrite))
 reject("truncated-whole-parent",lambda:bridge.derive(raw[:-1],rewrite))
 reject("extra-unaccounted-source-byte",lambda:bridge.derive(raw+b"\n",rewrite))
 reject("stage-reapplied-to-derived-file",lambda:bridge.derive(changed,rewrite))
 # Actual emitted AST: preserve rt from original runtime(bind), all audit arguments,
 # the complete original callback, and the full public join call.
 ast_rows={}
 for name,callee,args in (
  ("resource_original_domain","resource_original_domain",["rt","bind"]),
  ("resource_half_audit_path","resource_half_audit_path",["actual","canonical","rt","bind"])):
  body=bridge.function(changed,name)
  calls=[n for n in ast.walk(ast.parse(body)) if isinstance(n,ast.Call)
   and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name)
   and n.func.value.id=="implementation" and n.func.attr==callee]
  assert len(calls)==1 and [ast.unparse(n) for n in calls[0].args]==args and not calls[0].keywords
  ast_rows[name]=dict(bytes=len(body.encode()),sha256=sha(body.encode()),arguments=args)
 assert "rt = runtime(bind)" in bridge.function(changed,"resource_original_domain")
 assert len(rows)==9
 after={str(p):pin(p) for p in paths};assert after==before
 (out/"whole-stage-inverse.json").write_text(json.dumps(inverse,sort_keys=True,indent=2)+"\n")
 report=dict(status="PASS_CURRENT37_GENERATED_STAGE_SOURCE_CONTROLS_ONLY",positive_controls=3,
  rejected_controls=9,refusals=rows,emitted_call_arguments=ast_rows,
  parent=dict(bytes=len(raw),sha256=sha(raw)),derived=dict(bytes=len(changed),sha256=sha(changed)),
  whole_original_audit_definition_recovered=True,all_other_original_functions_unchanged=True,
  source_inputs_before=before,source_inputs_after=after,
  actual_cold_profile_supplied=False,complete_resource_join_executed=False,native_executed=False,
  Torch_executed=False,full_original35_qualified=False)
 (out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps(dict(status=report["status"],positive=3,refused=9,
  report=pin(out/"report.json")),sort_keys=True))
if __name__=="__main__":main()
