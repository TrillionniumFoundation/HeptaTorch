#!/usr/bin/env python3
"""Complete source/interface checks and refusal fixtures; executes neither Torch nor native."""
import argparse,ast,copy,hashlib,importlib.util,json,sys,types
from pathlib import Path

def need(v,m):
    if not v: raise ValueError(m)
def pin(v): return {'bytes':len(v),'sha256':hashlib.sha256(v).hexdigest()}
def enc(v): return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def module(p,n):
    s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def body(raw,name):
    text=raw.decode();lines=text.splitlines(keepends=True)
    n=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name==name)
    return ''.join(lines[n.lineno-1:n.end_lineno]).encode()
def relation(j):
    before=j['before']['whole_utf8'].encode();after=j['after']['whole_utf8'].encode()
    need(pin(before)=={k:j['before'][k]for k in('bytes','sha256')},'whole relation input')
    v=before
    for s in j['edits']:
        a,b,p=s['before_utf8'].encode(),s['after_utf8'].encode(),s['offset']
        need(pin(v)==s['whole_before']and v[p:p+len(a)]==a,'complete forward edit')
        v=v[:p]+b+v[p+len(a):];need(pin(v)==s['whole_after'],'complete forward result')
    need(v==after and pin(v)=={k:j['after'][k]for k in('bytes','sha256')},'entire derivative')
    for s in reversed(j['edits']):
        a,b,p=s['before_utf8'].encode(),s['after_utf8'].encode(),s['offset']
        need(pin(v)==s['whole_after']and v[p:p+len(b)]==b,'complete inverse edit')
        v=v[:p]+a+v[p+len(b):];need(pin(v)==s['whole_before'],'complete inverse result')
    need(v==before,'entire original restored');return before,after
def main(argv=None):
    p=argparse.ArgumentParser(allow_abbrev=False)
    for n in('controls','classification-bank','runtime','output'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args(argv);c=a.controls.resolve(strict=True);out=a.output.absolute()
    need(not out.exists()and out.parent.resolve(strict=True)==out.parent,'fresh isolated fixture root')
    out.mkdir(mode=0o700);checks=[]
    def yes(n,f):
        x=f();checks.append({'name':n,'passed':True});return x
    def no(n,f):
        try:f()
        except (ValueError,AssertionError,KeyError,FileNotFoundError,TypeError)as e:
            checks.append({'name':n,'rejected':True,'exception':type(e).__name__,'message':str(e)});return
        raise ValueError('fixture refusal unexpectedly accepted: '+n)
    source_files={}
    for path in sorted(c.iterdir()):
        if path.suffix=='.py':
            raw=path.read_bytes();ast.parse(raw);compile(raw,str(path),'exec',dont_inherit=True,optimize=0)
            source_files[path.name]=pin(raw)
    B=module(c/'BIND_CLASSIFICATION1799_REFERENCES.py','classifier_ref_factory_fixture')
    F=module(c/'BIND_CI_CLASSIFICATION1799.py','classifier_native_factory_fixture')
    A=module(c/'CI_CLASSIFICATION1799_AUTHORITY.py','classifier_authority_fixture')
    P=module(c/'CI_CLASSIFICATION1799_PROVENANCE.py','classifier_provenance_fixture')
    D=module(c/'RUN_CLASSIFICATION_REFERENCE_CI.py','classifier_ref_driver_fixture')
    N=module(c/'RUN_CI_CLASSIFICATION1799.py','classifier_native_driver_fixture')
    state={};sources,candidates,rows,original_relation=yes('all92 actual original sources and all1799 ordered cases',
        lambda:B.bind_reference_sources(types.SimpleNamespace(classification_bank=a.classification_bank),state,out/'source-fixture'))
    need(sources==candidates and len(sources)==92,'all92 original bytes unchanged')
    legacy=json.loads(state['classification_case_products']['ORIGINAL731_FIXED_INPUT.json'])
    added=json.loads(state['classification_case_products']['ADDITIONAL1068_FIXED_INPUT.json'])
    need(len(legacy)==731 and len(added)==1068 and sum(len(r['actions'])for r in legacy)==2193
         and sum(len(r['actions'])for r in added)==3204 and sum('gradient'in r for r in legacy)==93,
         'entire two real source populations and all93 gradient recipes')
    need(all(r['actions']==[1,2,3]for r in legacy+added),'every original classifier operation')
    checkpoint={n:sources['repository/tests/r54_smallint_classify_v1/'+n]for n in F.CHECKPOINT_PINS}
    bridges={n:(c/n).read_bytes()for n in F.BRIDGE_PINS}
    for n,w in F.CHECKPOINT_PINS.items():need(pin(checkpoint[n])==w,'whole checkpoint '+n)
    for n,w in F.BRIDGE_PINS.items():need(pin(bridges[n])==w,'whole bridge '+n)
    derived,relations=yes('complete three interface edits and whole reverse reconstruction',lambda:F.rewritten_sources(checkpoint,bridges))
    need(sum(derived[n]==checkpoint[n]for n in checkpoint)==7,'seven complete checkpoint files unchanged')
    for name in('derived_controls','run_original','execute_added','module','enc','functions'):
        yes('whole original numerical/control function '+name,lambda name=name:
            need(body(derived['native_compare.py'],name)==body(checkpoint['native_compare.py'],name),'original algorithm'))
    for name in('current_build.py','runtime_support.py','native_compare.py'):
        yes('whole checkpoint inverse '+name,lambda name=name:relation(relations[name]))
    for index,name in enumerate(sorted(relations)):
        for field in('offset','before_utf8','after_utf8'):
            altered=copy.deepcopy(json.loads(bridges['CLASSIFICATION_CHECKPOINT_WHOLE_RELATIONS.json']))
            step=altered['relations'][name]['edits'][0]
            step[field]=step[field]+1 if field=='offset'else step[field]+' '
            bad=dict(bridges,CLASSIFICATION_CHECKPOINT_WHOLE_RELATIONS=enc(altered))
            bad['CLASSIFICATION_CHECKPOINT_WHOLE_RELATIONS.json']=enc(altered)
            no('changed full checkpoint '+name+' '+field,lambda bad=bad:F.rewritten_sources(checkpoint,bad))
    compare=out/'comparison';compare.mkdir()
    for n,raw in {**derived,**bridges}.items():(compare/n).write_bytes(raw)
    producer_repo=Path(original_relation['original_complete_source_rows']['repository/tests/r54_smallint_classify_v1/adapters.py']['path']).parents[2]
    producer={'repository':str(producer_repo)}
    (compare/'PRODUCER_BINDING.json').write_bytes(enc(producer))
    runtime=module(compare/'runtime_support.py','classifier_complete_runtime_fixture')
    repository,strict,cases,scopes,manifest=yes('real complete original runtime.load and all66 sources',runtime.load)
    need(repository==producer_repo and len(manifest)==66 and len(cases.legacy)==731 and len(cases.added)==1068,
         'actual source paths and exact original66 contract')
    before=strict.source_inputs(repository,manifest)
    numerical=module(compare/'native_compare.py','classifier_complete_numerical_fixture')
    controls,control_proof=yes('both full original additive protocol and resource derivations',
        lambda:numerical.derived_controls(scopes.original_controls,scopes,cases,strict))
    need(set(controls)=={'controls','resources'}and all(r['complete_inverse']for r in control_proof.values()),
         'original full144 protocol and12 allocation controls')
    runtime.final_read(repository,strict,manifest,before)
    unbound=json.loads(sources['NATIVE_REQUEST.unbound.json'])
    no('complete native request refuses unbound actual input',lambda:numerical.input_rows(strict,unbound))
    no('genuine producer missing full evidence refuses',lambda:runtime.producer_inputs(strict))
    decl=dict(repo=producer_repo,head='a'*40,run_id='123',attempt='1',controls=c,
        reference_report=out/'not-actual-reference',reference_bytes=10,reference_sha256='b'*64,
        native_report=out/'not-actual-native',machine_report=out/'not-actual-machine')
    yes('closed non-executing declaration shape',lambda:F.declarations(types.SimpleNamespace(**decl)))
    for n in decl:
        bad=dict(decl);bad[n]=None
        no('unbound '+n+' refused before source access',lambda bad=bad:F.declarations(types.SimpleNamespace(**bad)))
    for n,v in(('head','x'*40),('run_id','0'),('attempt','x'),('reference_bytes',0),('reference_sha256','f')):
        bad=dict(decl);bad[n]=v
        no('malformed declaration '+n,lambda bad=bad:F.declarations(types.SimpleNamespace(**bad)))
    no('full factory refuses missing genuine physical reports',lambda:F.derive(types.SimpleNamespace(**decl),out/'not-ready'))
    actual_runtime=a.runtime.resolve(strict=True).read_bytes()
    runtime_row={'path':str(a.runtime.resolve(strict=True)),**pin(actual_runtime)}
    index={'source82':{'tools/current_runtime/source/runtime.hepta':runtime_row}}
    bodyraw=bridges['CLASSIFICATION_COMPLETE22_BODIES.json']
    bodyrow={'path':str(c/'CLASSIFICATION_COMPLETE22_BODIES.json'),**pin(bodyraw)}
    def take_fixture(row,tree=None):
        tree={runtime_row['path']:actual_runtime,bodyrow['path']:bodyraw}if tree is None else tree
        raw=tree[row['path']];need(pin(raw)=={k:row[k]for k in('bytes','sha256')},'fixture whole physical pin');return raw
    binding=yes('actual complete canonical runtime and22 classification functions',
        lambda:A.complete_classification_bodies(c,index,take_fixture))
    for name,item in binding['complete22_bodies'].items():
        b=item['whole_utf8'].encode();need(actual_runtime.count(b)==1,'one complete target function')
        altered=actual_runtime.replace(b,b.replace(b'\n',b' \n',1),1)
        idx=copy.deepcopy(index);idx['source82']['tools/current_runtime/source/runtime.hepta'].update(pin(altered))
        no('changed complete HIA body '+name,lambda altered=altered,idx=idx:A.complete_classification_bodies(
            c,idx,lambda row:take_fixture(row,{runtime_row['path']:altered,bodyrow['path']:bodyraw})))
    class FirstRead(Exception):pass
    original=N.observe_limits;scope=dict(original.__globals__)
    def stop(path):need(path=='/proc/self/cgroup','same first real read');raise FirstRead()
    scope['Path']=stop;cut=types.FunctionType(original.__code__,scope,original.__name__,original.__defaults__,original.__closure__)
    def service_ok():
        try:cut('heptatorch-classification1799-123-1',19)
        except FirstRead:return
        raise ValueError('actual service predicate not reached')
    yes('production native service predicate with unchanged code object',service_ok)
    for unit in('heptatorch-native975-123-1','heptatorch-classification1799-123','heptatorch-classification1799-x-1',
                 'heptatorch-classification1799-123-1.service','heptatorch-reference-original731-123-1'):
        no('wrong actual native service '+unit,lambda unit=unit:cut(unit,19))
    inverse_rows={}
    for path in sorted(c.glob('*COMPLETE_INVERSE.json')):
        j=json.loads(path.read_bytes())
        if set(('before','after','edits'))<=set(j):
            b,d=yes('entire source inverse '+path.name,lambda j=j:relation(j));inverse_rows[path.name]={'before':pin(b),'after':pin(d),'steps':len(j['edits'])}
    original_runner=json.loads((c/'CLASSIFICATION1799_RUNNER_COMPLETE_INVERSE.json').read_bytes())['before']['whole_utf8'].encode()
    derived_runner=(c/'RUN_CI_CLASSIFICATION1799.py').read_bytes()
    for name in('need','identity','plain_path','version','read','parse','save','duration_seconds','child',
                 'load_pinned_module','replay_reference_binding','validate_reference_arguments','pure_readback_guard',
                 'complete_tree','reference_readback'):
        yes('unchanged full supervising helper '+name,lambda name=name:
            need(body(original_runner,name)==body(derived_runner,name),'whole original supervising helper'))
    numeric=out/'numerical-report-fixture';numeric.mkdir()
    for role in('original731','additional1068'):(numeric/role).mkdir()
    request={'legacy_reference':{'fixture':True},'added_reference':{'fixture':True},
        'cold':{'native':{'path':'/fixture/no-native','bytes':1,'sha256':'0'*64},'supervised_report':{'fixture':True}}}
    legacy_result=dict(status='PASS_NATIVE_ACTUAL_TORCH_TYPED_CLASSIFY',cases=731,calls=2193,success_calls=2193,
        error_calls=0,gradient_input_cases=93,inline_gradient_leaves=36,output_first_unary_calls=9,
        protocol_refusals=36,inherited_gradient_domain_refusals=30,allocation_refusals=21)
    additional_result=dict(status='PASS_COMPLETE_ADDITIVE_NATIVE_ACTUAL_TORCH_COMPARISON',cases=1068,calls=3204,
        success_calls=3204,error_calls=0,protocol_refusals=144,
        protocol=[dict(dtype=d,protocol_refusals=36,request_local_successes=1,inherited_gradient_domain_refusals=0,
                       inherited_60018_and_60022_executed=False)for d in(9,10,11,12)],
        allocation=dict(failures=[{}for _ in range(12)],recoveries=[{}for _ in range(4)],smaller_recovery_calls=12),
        native_executed=True,actual_torch_comparison=True)
    total=dict(schema='heptatorch.r54.smallint-classify.complete-native.v1',
        status='PASS_ORIGINAL731_AND_ADDITIONAL1068_NATIVE_ACTUAL_TORCH',cases=1799,calls=5397,
        actual_torch_comparison=True,native_executed=True,source_changed_during_run=False,full_pytorch_rewrite_complete=False,
        reference_endpoints={k:request[k]for k in('legacy_reference','added_reference')},
        cold={'native':{k:request['cold']['native'][k]for k in('bytes','sha256')},
              'actual_supervised_original65':request['cold']['supervised_report'],'complete_cold_build_bound':True},
        original_invocation=dict(main_code_object_identical=True,all_other_globals_identical=True),
        complete_additive_control_relations={n:{'complete_inverse':True}for n in('additive_integer_protocol','additive_allocation_failures')})
    def write_results(l=legacy_result,r=additional_result,t=total):
        t=copy.deepcopy(t)
        for key,role,result in(('legacy','original731',l),('additional','additional1068',r)):
            raw=enc(result);path=numeric/role/'report.json';path.write_bytes(raw);t[key]={'path':str(path),**pin(raw)}
        (numeric/'REPORT.json').write_bytes(enc(t))
    def bind(path,expected=None):
        raw=path.read_bytes()
        if expected is not None:need(pin(raw)==dict(zip(('bytes','sha256'),expected)),'whole fixture result')
        return raw
    write_results();yes('all original result families accepted as a clearly synthetic metadata fixture',
        lambda:N.complete_numerical_outputs(numeric,request,bind))
    for family,original in(('legacy',legacy_result),('additional',additional_result),('total',total)):
        fields={'legacy':['cases','calls','success_calls','gradient_input_cases','inline_gradient_leaves',
                          'output_first_unary_calls','protocol_refusals','inherited_gradient_domain_refusals','allocation_refusals'],
                'additional':['cases','calls','success_calls','protocol_refusals'],
                'total':['cases','calls']}[family]
        for field in fields:
            bad=copy.deepcopy(original);bad[field]-=1
            write_results(bad if family=='legacy'else legacy_result,bad if family=='additional'else additional_result,
                          bad if family=='total'else total)
            no('reduced '+family+' '+field,lambda:N.complete_numerical_outputs(numeric,request,bind))
    for label,alter in(('allocation',lambda r:r['allocation']['failures'].pop()),
                       ('recovery',lambda r:r['allocation']['recoveries'].pop()),
                       ('recovery_calls',lambda r:r['allocation'].update(smaller_recovery_calls=4)),
                       ('dtype_protocol',lambda r:r['protocol'][0].update(protocol_refusals=30))):
        bad=copy.deepcopy(additional_result);alter(bad);write_results(legacy_result,bad)
        no('reduced original '+label,lambda:N.complete_numerical_outputs(numeric,request,bind))
    write_results();yes('complete metadata restored after all refusal controls',lambda:N.complete_numerical_outputs(numeric,request,bind))
    runtime.final_read(repository,strict,manifest,before)
    report={'schema':'heptatorch.classification1799.local-full-route-controls.v1',
        'status':'PASS_COMPLETE_SOURCE_AND_REFUSAL_FIXTURES_ONLY','checks':checks,'checks_count':len(checks),
        'refusals':sum(r.get('rejected',False)for r in checks),'sources':source_files,'inverses':inverse_rows,
        'original_source92':{n:pin(v)for n,v in sources.items()},'original66_complete_inputs':before,
        'cases':1799,'calls':5397,'original731':731,'original_calls':2193,'additional1068':1068,'additional_calls':3204,
        'complete_case_arrays':{n:pin(v)for n,v in state['classification_case_products'].items()},
        'complete22_classification_body_relation':binding,'complete_original_additive_relations':control_proof,
        'metadata_fixtures_are_synthetic':True,'fixture_native_status_strings_are_not_actual_results':True,
        'Torch_executed':False,'native_executed':False,'reference_qualification':None,'native_qualification':None}
    raw=enc(report);(out/'REPORT.json').write_bytes(raw)
    print(json.dumps({'status':report['status'],'checks':len(checks),'refusals':report['refusals'],'report':pin(raw)},sort_keys=True))
    return 0
if __name__=='__main__':raise SystemExit(main())
