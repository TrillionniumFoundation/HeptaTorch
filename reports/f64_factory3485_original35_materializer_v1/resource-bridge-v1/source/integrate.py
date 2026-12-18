from pathlib import Path
import ast,hashlib,importlib.util,json,sys
ROOT=Path(__file__).resolve().parent
PKG=ROOT/"repository/tools/current_runtime/f64_factory3485_original35_materializer_v1"
def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def load(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
def change(raw,rows):
 current=raw
 for label,before,after in rows:
  a,b=before.encode(),after.encode();assert current.count(a)==1 and a!=b and b not in current,label
  current=current.replace(a,b,1)
 restored=current
 for label,before,after in reversed(rows):
  assert restored.count(after.encode())==1,label
  restored=restored.replace(after.encode(),before.encode(),1)
 assert restored==raw
 compile(current,"<source-only-integration>","exec")
 return current,dict(original_sha256=sha(raw),derived_sha256=sha(current),whole_file_inverse_exact=True,
  edits=[dict(label=n,before=a,after=b,count=1) for n,a,b in rows])
def main():
 raw=(PKG/"derive.py").read_bytes()
 assert sha(raw)=="a6aa1826ebbeff49d2d73d3340a50c53389a13af1010915b84da7e2c82f91d6d"
 old='''    proof.update(actual_root_to_retained_hook=hook, complete_actual_source_certificate=certificate,
        original_resource_half_audit_body_unchanged=True,
        resource_half_audit_current_source_qualified=False,
        constructor_and_FE_gates_substituted=False, native_executed=False,
        original33_source_gates_passed=False, full_original35_qualified=False)
    return current, proof'''
 new='''    original_dispatch_stage = dict(proof)
    resource_path = HERE / "resource_bridge.py"
    resource_raw = resource_path.read_bytes()
    resource_bridge = module(resource_path, resource_raw, "original35_full_resource37_source_adapter")
    resource_contract = resource_bridge.reader_contract(bind)
    complete, resource_inverse = resource_bridge.derive(current, rewrite_module())
    replacements = [*proof["replacements"], *resource_inverse["replacements"]]
    old_defs = rewrite_module().definitions(original)
    complete_defs = rewrite_module().definitions(complete)
    changed = sorted(name for name in old_defs if old_defs[name] != complete_defs[name])
    restored, proof = rewrite_module().derive(original, replacements, changed)
    need(restored == complete and resource_path.read_bytes() == resource_raw,
         "whole original command reader and both independent source stages")
    proof.update(actual_root_to_retained_hook=hook, complete_actual_source_certificate=certificate,
        original_dispatch_stage_inverse=original_dispatch_stage,
        generated_resource37_adapter_inverse=resource_inverse,
        complete_resource_source_dependency_contract=resource_contract,
        original_resource_half_audit_body_unchanged=False,
        original_resource_half_audit_body_wholly_recoverable=True,
        resource_half_audit_current_source_qualified=False,
        generated_full_resource_entry_execution_pending=True,
        constructor_and_FE_gates_substituted=False, native_executed=False,
        original33_source_gates_passed=False, full_original35_qualified=False)
    return complete, proof'''
 old_sha='    generator_sha = sha((HERE / "generator_bridge.py").read_bytes())\n'
 new_sha=old_sha+'    resource_sha = sha((HERE / "resource_bridge.py").read_bytes())\n'
 old_profile='    source_bridge = module(bridge_path, bridge_raw, "final3485_actual_source_bridge")\n'
 new_profile=old_profile+'''    resource_path = PACKAGE / "resource_bridge.py"
    resource_raw = resource_path.read_bytes()
    need(sha(resource_raw) == '''+"' + repr(resource_sha) + '"+''', "complete fixed resource37 source bridge")
    resource_bridge = module(resource_path, resource_raw, "final3485_complete_resource_source_bridge")
'''
 # The inserted lines are inside the existing triple-quoted generated source.
 new_profile=new_profile.replace("' + repr(resource_sha) + '", "''' + repr(resource_sha) + '''")
 old_helpers='''    materializer_sources = list(dict.fromkeys([*source_bridge.source_paths(), interface_path,
                                              PACKAGE / "derive.py", PACKAGE / "generator_bridge.py",
                                              *profile_module.source_paths()]))'''
 new_helpers='''    materializer_sources = list(dict.fromkeys([*source_bridge.source_paths(), interface_path,
                                              PACKAGE / "derive.py", PACKAGE / "generator_bridge.py",
                                              *resource_bridge.source_paths(),
                                              *profile_module.source_paths()]))'''
 old_meta='        generator_source_bridge_sha256=generator_sha, original_generator_builder_binding_retained=True,\n'
 new_meta=old_meta+'''        resource_source_bridge_sha256=resource_sha,
        complete_fixed_resource_input_closure_copied=True,
        full_resource_join_execution_required_at_generated_entry=True,
'''
 newraw,inv=change(raw,[("independent complete37 stage after unchanged twelve-domain generation",old,new),
  ("bind entire resource source helper",old_sha,new_sha),
  ("explicit generated resource helper loader",old_profile,new_profile),
  ("copy every complete139 proof input without changing originals",old_helpers,new_helpers),
  ("record source-only resource adapter identity",old_meta,new_meta)])
 (PKG/"derive.py").write_bytes(newraw)
 (ROOT/"source-check-v1").mkdir()
 (ROOT/"source-check-v1/derive-parent-inverse.json").write_bytes(encoded(inv))
 deriv=load(PKG/"derive.py","_new_materializer_resource_deriver")
 previous=(ROOT/"basis/parent-prepare_execution.py").read_bytes()
 emitted,original_inverse=deriv.derive_prepare_execution((PKG/"basis/prepare_execution.py").read_bytes())
 # A separate whole-definition parent inverse keeps the prior Generator bridge intact.
 old_fn=deriv.function(previous,"prepare");new_fn=deriv.function(emitted,"prepare")
 roundtrip,prepare_inverse=deriv.rewrite_module().derive(previous,[dict(label="all fixed resource proof dependencies bound and copied",before=old_fn,after=new_fn,count=1)],["prepare"])
 assert roundtrip==emitted
 (PKG/"prepare_execution.py").write_bytes(emitted)
 (ROOT/"source-check-v1/prepare-parent-inverse.json").write_bytes(encoded(prepare_inverse))
 (ROOT/"source-check-v1/prepare-original-inverse.json").write_bytes(encoded(original_inverse))
 control_path=ROOT/"repository/tests/f64_factory3485_original35_materializer_v1/controls.py"
 control=control_path.read_bytes()
 assert sha(control)=="a24f764df80d95febd455d321ff41996267e18fb4df33ee4ca091d515872d946"
 old_paths='''    paths = [a.source, a.canonical, Path(__file__).resolve(), package / "derive.py",
             package / "profile_interface.py", package / "generator_bridge.py", *bridge.source_paths()]'''
 new_paths='''    resource_bridge = load(package / "resource_bridge.py", "_source_controls_full_resource_bridge")
    paths = [*dict.fromkeys([a.source, a.canonical, Path(__file__).resolve(), package / "derive.py",
             package / "profile_interface.py", package / "generator_bridge.py",
             *bridge.source_paths(), *resource_bridge.source_paths()])]'''
 old_audit='    need(derive.function(commands, "resource_half_audit_path") == derive.function(old_command, "resource_half_audit_path"), "whole original rejecting audit remains")\n'
 new_audit='''    resource_inverse = ci["generated_resource37_adapter_inverse"]
    previous_commands = commands
    for row in reversed(resource_inverse["replacements"]):
        need(previous_commands.count(row["after"].encode()) == 1, "one whole resource-stage inverse")
        previous_commands = previous_commands.replace(row["after"].encode(), row["before"].encode(), 1)
    need(sha(previous_commands) == resource_bridge.PARENT_SHA
         and derive.function(previous_commands, "resource_half_audit_path")
             == derive.function(old_command, "resource_half_audit_path"),
         "whole original rejecting audit is recovered exactly by the independent resource inverse")
    need(ci["original_resource_half_audit_body_wholly_recoverable"] is True
         and ci["generated_full_resource_entry_execution_pending"] is True,
         "source generation does not substitute for actual full resource execution")
'''
 control_new,control_inverse=change(control,[("bind the complete fixed resource package",old_paths,new_paths),
  ("restore the independent resource stage before old complete-body comparison",old_audit,new_audit)])
 control_path.write_bytes(control_new)
 (ROOT/"source-check-v1/original-controls-parent-inverse.json").write_bytes(encoded(control_inverse))
 report=dict(status="PASS_MATERIALIZER_RESOURCE_SOURCE_INTEGRATION_ONLY",derive=dict(bytes=len(newraw),sha256=sha(newraw)),
  prepare=dict(bytes=len(emitted),sha256=sha(emitted)),resource_bridge=dict(bytes=(PKG/"resource_bridge.py").stat().st_size,
  sha256=sha((PKG/"resource_bridge.py").read_bytes())),controls=dict(bytes=len(control_new),sha256=sha(control_new)),
  whole_parent_and_original_inverses=True,original_predicates_removed=False,actual_cold_profile_admitted=False,
  native_executed=False,Torch_executed=False,full_original35_qualified=False)
 (ROOT/"source-check-v1/report.json").write_bytes(encoded(report));print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
