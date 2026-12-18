"""Explicit E48 original35 source bridge. No build or numerical qualification."""
import hashlib
from pathlib import Path
import types
_HERE=Path(__file__).resolve().parent
_ctx_path=_HERE/'context.py'
_ctx_raw=_ctx_path.read_bytes()
if hashlib.sha256(_ctx_raw).hexdigest()!='b338d5a3fe496e558a29da572dc0a11b1470db0d9ade459e447b49dc42e9cc1a':
    raise ValueError('whole E48 source context')
C=types.ModuleType('E48_materializer_context');C.__file__=str(_ctx_path)
exec(compile(_ctx_raw,str(_ctx_path),'exec',dont_inherit=True,optimize=0),C.__dict__)
need=C.need
sha=C.sha
SOURCE=C.SOURCE['sha256']
CANONICAL=C.CANONICAL['sha256']

def source_paths():return [Path(__file__).resolve(),*C.source_paths()]
def bind_dependencies(bind=None):return C.dependencies(bind)

import json
import sys

def local(name):
    path=C.HERE/name;raw=C.read(path)
    value=types.ModuleType('E48_materializer_'+name.replace('.','_'));value.__file__=str(path)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),value.__dict__)
    need(C.read(path)==raw,'complete current producer unchanged')
    return value

def source_paths():
    paths=[Path(__file__).resolve(),C.HERE/'prepare_execution.py',*C.source_paths(),
           C.HERE/'basis/original-gates/constructor-domain-pins.json']
    paths.extend(C.HERE/name for name in ('dispatch_bridge.py','resource_bridge.py','policy_bridge.py',
                                        'fe_bridge.py','generator_bridge.py','profile_interface.py'))
    paths.extend(local('profile_origin.py').source_paths())
    return list(dict.fromkeys(paths))

def derive_profile_interface():
    raw=C.read(C.OLD/'profile_interface.py')
    rows=[
      ('explicit E48 real cold profile namespace',
       'tools/current_runtime/f64_factory3485_final_profile_v1/profile.py',
       'tools/current_runtime/f64_factory3485_noalias_profile_v1/profile.py'),
      ('actual E48 source identity',C.PARENT['sha256'],C.SOURCE['sha256']),
      ('entire actual E48 source length','len(source) == 11582508','len(source) == 11598882')]
    current,proof=C.adapt(raw,rows)
    return current,proof

def derive_generator_bridge():
    raw=C.read(C.OLD/'generator_bridge.py')
    rows=[
      ('actual full runtime source reader namespace',
       'tools/current_runtime/f64_factory3485_final_profile_v1/runtime_binding.py',
       'tools/current_runtime/f64_factory3485_noalias_profile_v1/runtime_binding.py'),
      ('actual E48 full cold profile namespace',
       'tools/current_runtime/f64_factory3485_final_profile_v1/profile.py',
       'tools/current_runtime/f64_factory3485_noalias_profile_v1/profile.py'),
      ('whole fixed E48 profile producer',
       '1bd1f847ea24d4700155831aa54fbd1ea7191c2710697e31202741614464f560',
       '8e841c8885195b65ad7b7bb73879ae792015eb65ef8b1b087872c3a9e27fe607'),
      ('whole actual profile producer length','len(profile) == 28023','len(profile) == 31627')]
    return C.adapt(raw,rows)

def derive_command_routes(original,source,canonical,bind=None):
    parent,relation=C.chain(source,canonical,bind)
    basis=C.old('derive.py',bind)
    historical,prior=basis.derive_command_routes(original,parent,canonical,bind)
    before_runtime=C.function(historical,'runtime')
    old_loader=basis.route_loader(sha(C.read(C.OLD/'dispatch_bridge.py')))
    need(before_runtime.count(old_loader)==1,'complete old generated dispatch loader')
    after_runtime=before_runtime.replace(old_loader,C.loader('dispatch_bridge.py'),1)
    rows=[('actual E48 dependency closure at the real runtime boundary',before_runtime,after_runtime)]
    for name,signature,body,module_name in [
        ('prove_routes','source, canonical, group','return implementation.prove_routes(source, canonical, group)','dispatch_bridge.py'),
        ('resource_binary_path','actual, canonical','return implementation.binary_route(actual, canonical)','dispatch_bridge.py'),
        ('resource_half_audit_path','actual, canonical, rt, bind','return implementation.resource_half_audit_path(actual, canonical, rt, bind)','resource_bridge.py'),
        ('resource_original_domain','bind','return implementation.resource_original_domain(rt, bind)','resource_bridge.py')]:
        after='def '+name+'('+signature+'):\n'
        if name=='resource_original_domain':after+='    rt = runtime(bind)\n'
        after+=C.loader(module_name)+'    '+body
        rows.append(('whole generated actual E48 entry '+name,C.function(historical,name),after))
    current,stage=C.adapt(historical,rows)
    replacements=[*prior['replacements'],*stage['replacements']]
    rw=basis.rewrite_module()
    old_defs,new_defs=rw.definitions(original),rw.definitions(current)
    changed=sorted(k for k in old_defs if old_defs[k]!=new_defs[k])
    rebuilt,whole=rw.derive(original,replacements,changed)
    need(rebuilt==current,'all old generated stages and full original inverse compose exactly')
    hook=local('dispatch_bridge.py').actual_hook(source,parent,prior['actual_root_to_retained_hook'])
    whole.update(actual_root_to_retained_hook=hook,actual_source_relation=relation,
        complete_explicit_c755_parent_stage=prior,current_E48_stage=stage,
        source_sha256=SOURCE,canonical_source_sha256=CANONICAL,
        original_runtime_transition_schema_preserved=True,
        generated_complete_resource_execution_required=True,actual_cold_profile_admitted=False,
        native_executed=False,Torch_executed=False,original33_source_gates_passed=False,
        full_original35_qualified=False)
    return current,whole

def derive_prepare_execution(original):
    need(C.pin(original)==dict(bytes=31961,sha256='3d4abdd56d19b120e94a7b5f79e0053b8b5015eff467a47451bfcfd69711a633'),
         'whole immutable c755 materializer before this independent layer')
    rows=[]
    for name in ('dispatch_bridge.py','resource_bridge.py','profile_interface.py','generator_bridge.py'):
        old_sha=sha(C.read(C.OLD/name));new_sha=sha(C.read(C.HERE/name))
        rows.append(('complete current '+name+' identity',old_sha,new_sha))
    old='''                                              *resource_bridge.source_paths(),
                                              *profile_module.source_paths()]))'''
    new='''                                              *resource_bridge.source_paths(),
                                              *profile_module.source_paths(),
                                              PACKAGE / "context.py", PACKAGE / "policy_bridge.py",
                                              PACKAGE / "fe_bridge.py",
                                              PACKAGE / "basis/original-gates/constructor-domain-pins.json"]))'''
    rows.append(('all generated policy and FE bridges are complete physical inputs',old,new))
    old='''    need(type(expected_profile_sha256) is str and sha(profile_raw) == expected_profile_sha256,
         "the caller binds the actual complete profile implementation")'''
    new='''    need(expected_profile_sha256 == "882251cd128b73bd6ec606b8411da747f6bdff1660dd7b9c1a71d1ffc71a1597"
         and sha(profile_raw) == expected_profile_sha256,
         "the caller binds the complete frozen36bf E48 profile implementation")'''
    rows.append(('explicit real E48 profile implementation without a synthetic receipt',old,new))
    anchor='''    generator_path = PACKAGE / "generator_bridge.py"
'''
    insert='''    policy_path = PACKAGE / "policy_bridge.py"
    policy_bridge = module(policy_path, inputs.bind(policy_path, POLICY_PIN), "E48_complete_parameter_policy_bridge")
    policy_relative = "tools/current_runtime/successor_admission/source_policy.py"
    need(policy_relative in extra_files, "the complete original parameter policy is present")
    extra_files[policy_relative], policy_proof = policy_bridge.derive(extra_files[policy_relative], rewrite)
'''.replace('POLICY_PIN',repr(sha(C.read(C.HERE/'policy_bridge.py'))))+anchor
    rows.append(('whole original125/127 helper inverse after original controls and coordinator',anchor,insert))
    anchor='''    generated_runtime["fe_routes.py"] = fe
'''
    insert='''    fe_bridge_path = PACKAGE / "fe_bridge.py"
    fe_bridge = module(fe_bridge_path, inputs.bind(fe_bridge_path, FE_PIN), "E48_complete_FE99_bridge")
    fe_previous_proof = fe_proof
    fe, fe_stage = fe_bridge.derive(fe, rewrite)
    fe_rows = [*fe_previous_proof["replacements"], *fe_stage["replacements"]]
    fe, fe_proof = rewrite.derive(fe_raw, fe_rows, changed_definitions(rewrite, fe_raw, fe))
    fe_proof["original_profile_stage"] = fe_previous_proof
    fe_proof["actual_FE99_stage"] = fe_stage
    generated_runtime["fe_routes.py"] = fe
'''.replace('FE_PIN',repr(sha(C.read(C.HERE/'fe_bridge.py'))))
    rows.append(('complete FE99 actual wrapper bridge after original build binding edits',anchor,insert))
    anchor='''    generated_runtime["constructor.py"] = inputs.bind(HERE / "constructor.py")
'''
    insert=anchor+'''    generated_runtime["constructor_domain.py"] = inputs.bind(
        PACKAGE / "basis/original-gates/constructor_domain.py",
        "0111dcc06e5f4dbee7a2d38c6970b575707927d49011121c6883eca8c18aca6c")
    generated_runtime["constructor-domain-pins.json"] = inputs.bind(
        PACKAGE / "basis/original-gates/constructor-domain-pins.json",
        "7384461d4812308a4301cceecb675d0a37fc39b22d534f0126a2f678cbbf02fc")
'''
    rows.append(('copy the two entire original constructor dependencies at their actual generated paths',anchor,insert))
    old='''    write(output / "generator-source-derivations.json", encoded(generator_proof))
'''
    new=old+'''    write(output / "parameter-policy-source-derivations.json", encoded(policy_proof))
'''
    rows.append(('preserve the entire parameter-policy inverse report',old,new))
    old='''        generator_source_derivations_sha256=sha(encoded(generator_proof)),
'''
    new=old+'''        parameter_policy_source_derivations_sha256=sha(encoded(policy_proof)),
'''
    rows.append(('bind the complete additional policy inverse',old,new))
    rows.extend(local('profile_origin.py').prepare_edits())
    current,proof=C.adapt(original,rows)
    need(proof['changed_definitions']==['prepare'],'only actual preparation entry changed')
    proof.update(actual_source=C.SOURCE,whole_c755_inverse_exact=True,
        original206_and221_materialization_executed=False,original33_source_gates_passed=False,
        original35_groups=35,original35_cases=16365,f64_cases=1124,f64_sessions=1175,
        original_runtime_and_constructor_transition_schema_unchanged=True,
        all_original_time_memory_reference_Owner_and_numerical_predicates_preserved=True,
        actual_cold_profile_admitted=False,native_executed=False,Torch_executed=False,
        full_original35_qualified=False)
    return current,proof

def main():
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',required=True)
    args=parser.parse_args()
    out=Path(args.output);need(not out.exists(),'fresh source generation directory');out.mkdir(parents=True)
    before=C.dependencies()
    reports={}
    for name,fn in [('profile_interface.py',derive_profile_interface),('generator_bridge.py',derive_generator_bridge)]:
        raw,proof=fn();need(C.read(C.HERE/name)==raw,'frozen generated producer '+name)
        (out/name).write_bytes(raw);reports[name]=proof
    raw,proof=derive_prepare_execution(C.read(C.OLD/'prepare_execution.py'))
    need(C.read(C.HERE/'prepare_execution.py')==raw,'frozen generated actual materializer')
    (out/'prepare_execution.py').write_bytes(raw);reports['prepare_execution.py']=proof
    need(C.dependencies()==before,'all complete original sources unchanged')
    (out/'report.json').write_bytes(C.encoded(dict(status='PASS_COMPLETE_MATERIALIZER_GENERATOR_INVERSES_ONLY',
        derivations=reports,source=C.SOURCE,native_executed=False,actual_cold_profile_admitted=False,
        original206_materialized=False,original221_inputs_materialized=False,
        original33_source_gates_passed=False,full_original35_qualified=False)))

if __name__=='__main__':main()
