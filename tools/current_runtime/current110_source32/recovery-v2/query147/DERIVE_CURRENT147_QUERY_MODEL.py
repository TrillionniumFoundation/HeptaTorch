"""Derive the current whole Query model from its complete original controllers.

This producer parses the complete current runtime but executes no HIA model,
compiler, native image, child process, or full SOURCE admission.
"""
import argparse, ast, copy, hashlib, importlib.util, json, os, resource, signal, time, types
from pathlib import Path

CURRENT_RUNTIME = {'bytes': 15697409, 'sha256': '38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6'}
BUILDER = {'bytes': 18797, 'sha256': '7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'}
PRIOR_FACTORY = {'bytes': 7924, 'sha256': 'a0e0b50f00bc78f65ccd0c3a2fad5cf2484206681738bd8c98fff92697ff80a4'}
PRIOR_COMPONENT = {'bytes': 4162, 'sha256': 'e4e76fde51e6f39c8cde84bfd99a338aa3d8607a82fde25910c2c50563ea0935'}
PRIOR_INTEGRATION = {'bytes': 173970, 'sha256': '661fddda2e3c6781e9f216666a807fe5098dea8959b0ecc60c563ed9c5c0ae9e'}
COUNTS = (4470, 44441, 210404)
BASE_COUNTS = (4470, 44438, 210404)
CURRENT_BASELINE = {'bytes': 15696602, 'sha256': 'da1e2b5ed473aee279b6ef01cbd0eea483f9c6f3d1fe69e7a0c579c1efce396e'}
CHANGED_CLOSURE = ['owned_rankn_adam_geometry', 'r45_leaf_view_route', 'rankn_views_geometry_valid',
 'ranknf64suffix_geometry', 'retainedlayout_leaf_valid', 'scanad3845_basic', 'tb220_grad_layout',
 'tosgd_momentum_layout', 'typed_autograd217_gradient_structure']

def need(v, m):
    if not v: raise AssertionError(m)

def pin(b):
    need(type(b) is bytes, 'complete immutable bytes')
    return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest())

def enc(v): return (json.dumps(v, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()

def module(raw, name):
    out=types.ModuleType(name); out.__file__='/immutable/current110/tools/current_runtime/'+name+'.py'
    exec(compile(raw, out.__file__, 'exec'), out.__dict__)
    return out

def whole_edits(original, edits):
    current=original; records=[]
    for label, old, new in edits:
        if type(old) is str: old=old.encode()
        if type(new) is str: new=new.encode()
        need(old != new and current.count(old)==1, 'one exact source preimage: '+label)
        prior=current; offset=prior.index(old); current=prior.replace(old,new,1)
        need(current.count(new)==1 and current.replace(new,old,1)==prior, 'whole immediate inverse: '+label)
        records.append(dict(label=label, offset=offset, before_utf8=old.decode(), after_utf8=new.decode(),
                            whole_before=pin(prior), whole_after=pin(current)))
    restored=current
    for row in reversed(records):
        old=row['before_utf8'].encode(); new=row['after_utf8'].encode()
        need(pin(restored)==row['whole_after'] and restored.count(new)==1, 'whole reverse source input')
        restored=restored.replace(new,old,1)
        need(pin(restored)==row['whole_before'], 'whole reverse source result')
    need(restored==original, 'complete original source restored')
    proof=dict(schema='heptatorch.current110.query147.whole-source-inverse.v1',
        before=dict(pin(original),whole_utf8=original.decode()), after=dict(pin(current),whole_utf8=current.decode()),
        edits=records, complete_forward_and_reverse=True)
    return current,proof

def derive(inputs):
    old_factory=inputs['factory']; old_component=inputs['component']; old_integration=inputs['integration']
    runtime=inputs['runtime']; builder_raw=inputs['builder']
    need(pin(old_factory)==PRIOR_FACTORY and pin(old_component)==PRIOR_COMPONENT and
         pin(old_integration)==PRIOR_INTEGRATION, 'complete original producer and integration identities')
    need(pin(runtime)==CURRENT_RUNTIME and pin(builder_raw)==BUILDER, 'complete canonical current source/parser')
    F=module(old_factory,'_query147_original_factory'); B=module(builder_raw,'_query147_original_parser')
    I=module(old_integration,'_query147_original_integration')
    parsed=B.parse_source(runtime)
    need(tuple(parsed[k]for k in('functions','blocks','instructions'))==COUNTS, 'complete actual current runtime shape')
    before=inputs['before']; after=inputs['after']; derivation=inputs['derivation']; original_model=inputs['original_model']
    need(pin(original_model)==F.ORIGINAL_MODEL and pin(before)==F.BEFORE and pin(after)==F.AFTER and
         pin(derivation)==F.DERIVATION, 'every whole original model and twelve-step input')
    names=F.closure(parsed,F.TARGET); graph=F.graph_rows(parsed,names)
    previous_graph=json.loads(inputs['prior_graph'])
    need(pin(inputs['prior_graph'])==I.K['closure_rows'], 'whole original unified closure graph')
    need(len(names)==395 and set(graph)==set(previous_graph), 'all original395 closure names retained')
    changed=sorted(n for n in graph if graph[n]!=previous_graph[n])
    need(changed==CHANGED_CLOSURE, 'exact nine whole current closure differences')
    expected_call_delta={'retainedlayout_leaf_valid':['strided60015_binding_valid'],
                         'scanad3845_basic':['so_slot_lookup','so_storage_live']}
    observed_call_delta={}
    for n in graph:
        need(graph[n]['header_utf8']==previous_graph[n]['header_utf8'], 'entire395 closure ABI retained: '+n)
        added=sorted(set(graph[n]['calls'])-set(previous_graph[n]['calls']))
        removed=sorted(set(previous_graph[n]['calls'])-set(graph[n]['calls']))
        need(not removed, 'no removed current Query closure call: '+n)
        if added: observed_call_delta[n]=added
    need(observed_call_delta==expected_call_delta, 'all three additional calls in exactly two complete current bodies')
    baseline=F.exact(runtime,after,before,'entire current target-only model baseline')
    need(pin(baseline)==CURRENT_BASELINE, 'whole current-derived baseline')
    base_parsed=B.parse_source(baseline)
    need(tuple(base_parsed[k]for k in('functions','blocks','instructions'))==BASE_COUNTS, 'actual complete baseline parser shape')
    need(set(parsed['definitions'])==set(base_parsed['definitions']) and parsed['signatures']==base_parsed['signatures'] and
         parsed['calls']==base_parsed['calls'], 'all4470 current/baseline names ABIs and direct-call sets')
    need([n for n in parsed['definitions'] if parsed['definitions'][n]!=base_parsed['definitions'][n]]==[F.TARGET],
         'exactly one whole current target changed in model baseline')
    model,model_inverse=whole_edits(original_model,[
      ('complete current runtime population', 'require(len(definitions) == 4461, "full runtime population changed")',
       'require(len(definitions) == 4470, "full runtime population changed")'),
      ('complete current target-only baseline shape', 'require(parsed["blocks"] == 44269 and parsed["instructions"] == 211637, "runtime shape")',
       'require(parsed["blocks"] == 44438 and parsed["instructions"] == 210404, "runtime shape")'),
      ('complete current unchanged closure population', 'require(len(closure) == 390, "original static callee closure changed")',
       'require(len(closure) == 395, "original static callee closure changed")')])
    factory,factory_inverse=whole_edits(old_factory,[
      ('complete current physical runtime identity', 'RUNTIME='+repr(F.RUNTIME), 'RUNTIME='+repr(CURRENT_RUNTIME)),
      ('complete derived model identity', 'CURRENT_MODEL='+repr(F.CURRENT_MODEL), 'CURRENT_MODEL='+repr(pin(model))),
      ('complete current full shape', 'CURRENT_COUNTS=(4470, 44359, 211317)', 'CURRENT_COUNTS='+repr(COUNTS)),
      ('complete baseline full shape', 'BEFORE_COUNTS=(4470, 44356, 211317)', 'BEFORE_COUNTS='+repr(BASE_COUNTS)),
      ('current full shape diagnostic', '"actual4470/44359/211317"', '"actual4470/44441/210404"'),
      ('complete baseline byte size', 'len(baseline)==15710468', 'len(baseline)==15696602'),
      ('exact model identity replacement', 'b\'require(parsed["blocks"] == 44356 and parsed["instructions"] == 211317, "runtime shape")\'',
       'b\'require(parsed["blocks"] == 44438 and parsed["instructions"] == 210404, "runtime shape")\'')])
    component,component_inverse=whole_edits(old_component,[
      ('current physical identity preserves complete original14 relation', '(4470,44361,211340)', '(4470,44441,210404)')])
    NF=module(factory,'_query147_current_factory'); C=module(component,'_query147_current_component')
    args=[original_model,runtime,parsed,before,after,derivation,graph]
    actual=NF.derive(*args)
    need(actual['model_bytes']==model and actual['baseline_bytes']==baseline, 'actual unmodified factory algorithm reproduces complete model and baseline')
    negatives=I.factory_binding_negatives(NF,args)
    need(len(negatives)==12 and all(r['rejected']is True for r in negatives), 'all original twelve factory rejections actually run')
    old_tree=ast.parse(original_model); new_tree=ast.parse(model)
    old_callables={n.name:ast.get_source_segment(original_model.decode(),n) for n in old_tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    new_callables={n.name:ast.get_source_segment(model.decode(),n) for n in new_tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    need(set(old_callables)==set(new_callables) and all(old_callables[n]==new_callables[n]for n in old_callables if n!='main'),
         'all original model non-main callables and complete VM unchanged')
    need(model[:F.ORIGINAL_PREFIX['bytes']]==original_model[:F.ORIGINAL_PREFIX['bytes']] and
         pin(model[:F.ORIGINAL_PREFIX['bytes']])==F.ORIGINAL_PREFIX, 'whole original38652-byte model prefix')
    need(pin(inputs['owner'])==I.K['owner_contract']['current_owner'], 'whole original unified owner unchanged')
    owner=B.parse_source(inputs['owner'],unit=True)
    need(len(owner['definitions'])==116 and len(owner['signatures'])==254 and len(owner['imports'])==138,
         'whole original current Owner population unchanged')
    spec=json.loads(inputs['original_spec'])
    need(pin(inputs['original_spec'])==C.SPEC, 'entire original14 component specification')
    legacy_fixture=dict(status='PASS_ALL_ORIGINAL_QUERY_AND_SEVEN_POPULATIONS',**C.POPULATION,
      all_actual_model_bodies_and_ABI_exact={n:dict(physical={k:r[k]for k in('bytes','sha256')},
       reference={k:r[k]for k in('bytes','sha256')},whole_utf8=r['whole_utf8'])for n,r in spec['functions'].items()},
      reference_all110_equal_independent_corner=True,original_complete_callables_and_VM_unchanged=True,
      whole_proofs_equal_original=True,all163_inputs_unchanged=True,physical_source_not_projected=True,
      qualification_transferred=False,native_qualification=None,outer_SOURCE_budget=dict(timeout_seconds=180,memory_max_bytes=2147483648))
    component_positive=C.verify(inputs['original_spec'],legacy_fixture,parsed,before,after)
    component_negatives=[]
    for label,mutate in [
      ('previous_c8fd_shape',lambda p:p.update(blocks=44361,instructions=211340)),
      ('previous_unified_shape',lambda p:p.update(blocks=44359,instructions=211317)),
      ('changed_current_instruction',lambda p:p.update(instructions=p['instructions']+1)),
      ('changed_current_namespace',lambda p:p['definitions'].pop(sorted(p['definitions'])[0])),
      ('changed_whole_query_target',lambda p:p['definitions'].__setitem__(F.TARGET,before))]:
        bad=dict(parsed,definitions=dict(parsed['definitions']),calls=dict(parsed['calls']));mutate(bad)
        try:C.verify(inputs['original_spec'],legacy_fixture,bad,before,after)
        except AssertionError as e:component_negatives.append(dict(name=label,rejected=True,error=str(e)))
        else:raise AssertionError('component accepted mutated identity: '+label)
    for name in sorted(set(spec['functions'])-{F.TARGET}):
        bad=dict(parsed,definitions=dict(parsed['definitions']),calls=dict(parsed['calls']))
        bad['definitions'][name]+=b'\n'
        try:C.verify(inputs['original_spec'],legacy_fixture,bad,before,after)
        except AssertionError as e:component_negatives.append(dict(name='changed_original_reader_'+name,rejected=True,error=str(e)))
        else:raise AssertionError('component accepted changed whole reader: '+name)
    graph_delta={n:dict(before=previous_graph[n],after=graph[n])for n in changed}
    payloads={'CURRENT_QUERY_SSA_FACTORY.py':factory,'CURRENT_QUERY_COMPONENT_RELATION.py':component,
      'PAGE_CURSOR_WHOLE_SSA_CONTROL.py':model,'CURRENT_QUERY395_GRAPH.json':enc(graph),
      'FACTORY_WHOLE_INVERSE.json':enc(factory_inverse),'COMPONENT_WHOLE_INVERSE.json':enc(component_inverse),
      'MODEL_WHOLE_INVERSE.json':enc(model_inverse),'COMPLETE_FACTORY_PROOF.json':enc(actual['proof']),
      'CURRENT_GRAPH_DELTA.json':enc(dict(original=pin(inputs['prior_graph']),current=pin(enc(graph)),
       whole_rows=graph_delta,unchanged_whole_rows=386,all395_names_ABI_retained=True,complete_call_additions=observed_call_delta,removed_calls=[]))}
    report=dict(schema='heptatorch.current110.query147.whole-model-preparation.v1',
      status='PASS_COMPLETE_CURRENT_MODEL_DERIVATION_AND_ORIGINAL_REJECTIONS_ONLY',
      input_pins={k:pin(v)for k,v in inputs.items()},output_pins={k:pin(v)for k,v in payloads.items()},
      runtime=CURRENT_RUNTIME,baseline=CURRENT_BASELINE,current_counts=list(COUNTS),baseline_counts=list(BASE_COUNTS),
      complete_namespace=4470,complete_query_closure=395,unchanged_query_closure_rows=386,changed_query_closure_names=changed,
      original_model_prefix=F.ORIGINAL_PREFIX,original_model_non_main_callables=len(old_callables)-1,
      complete_model_source_edits=3,complete_factory_source_edits=7,complete_component_source_edits=1,
      factory_rejections=negatives,component_rejections=component_negatives,
      component_positive_scope='synthetic complete legacy terminal fixture; original four models not executed here',
      all14_actual_component_bodies_rechecked=True,component_fixture_result=component_positive,
      original_populations=actual['proof']['original_populations'],original_model_predicates_except_exact_identity_unchanged=True,
      model_executed=False,full_SOURCE_admission=None,original32_qualification=None,compiler_executed=False,native_executed=False,
      original_total_SOURCE_resource=dict(cpu_seconds=180,outer_timeout_seconds=420,memory_max_bytes=2147483648))
    return payloads,report,baseline

def main():
    p=argparse.ArgumentParser();p.add_argument('--package',type=Path,required=True);p.add_argument('--assets',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);args=p.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
    start=time.monotonic();cpu=time.process_time();r=args.assets/'query-page-cursor-v1';x=r/'inputs';source=args.package/'source82/tools/current_runtime'
    paths=dict(factory=x/'CURRENT_QUERY_SSA_FACTORY.py',component=x/'CURRENT_QUERY_COMPONENT_RELATION.py',
      integration=r/'PAGE_CURSOR_QUERY_INTEGRATION.py',runtime=source/'source/runtime.hepta',builder=source/'build.py',
      before=x/'FUNCTION.before.hepta',after=x/'FUNCTION.after.hepta',derivation=x/'EXACT_DERIVATION.json',
      original_model=x/'ORIGINAL_QUERY_WHOLE_SSA.py',prior_graph=x/'CURRENT_QUERY395_GRAPH.json',
      owner=source/'source/units/scan3920v1_27.hepta',original_spec=x/'ORIGINAL_QUERY14_SPEC.json')
    inputs={k:p.read_bytes()for k,p in paths.items()};payloads,report,baseline=derive(inputs)
    need(all(p.read_bytes()==inputs[k]for k,p in paths.items()),'all complete source inputs unchanged after actual derivation')
    need(args.output.is_absolute()and not args.output.exists(),'fresh absolute output')
    args.output.mkdir(parents=True,exist_ok=False)
    for n,b in payloads.items():
        path=args.output/n
        with path.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
        need(path.read_bytes()==b,'whole create-only output readback')
    (args.output/'runtime.before.hepta').write_bytes(baseline)
    need((args.output/'runtime.before.hepta').read_bytes()==baseline,'whole derived baseline readback')
    report.update(local_cpu_seconds=time.process_time()-cpu,local_elapsed_seconds=time.monotonic()-start,
        local_maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        pure_preparation_resource=dict(cpu_seconds=60,alarm_seconds=90,memory_max_bytes=2147483648))
    (args.output/'REPORT.json').write_bytes(enc(report));print(json.dumps(dict(status=report['status'],report=pin(enc(report)),
      output=str(args.output),cpu_seconds=report['local_cpu_seconds'],model_executed=False),sort_keys=True))

if __name__=='__main__':main()
