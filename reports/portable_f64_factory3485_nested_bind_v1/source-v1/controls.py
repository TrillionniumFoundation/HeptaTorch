"""Finite whole-source and loader-path controls; never a complete bind."""
import argparse,hashlib,importlib.util,json,os,sys,tempfile,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load(path,name):
    raw=path.read_bytes();module=types.ModuleType(name);module.__file__=str(path)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
    return module
def save(path,value):
    raw=value if type(value) is bytes else (json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw)
    path.chmod(0o644);return pin(raw)
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument('--parser-package',type=Path,required=True)
    ap.add_argument('--parent-pin-package',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args();need(not args.output.exists(),'fresh finite control output')
    dependency_inputs={}
    for package,digest in ((args.parser_package,'3fdf8a3924c424eaface66de3f64082b4acac9d214b0db7d0fbc069b19a9d42d'),
                           (args.parent_pin_package,'3bb9b1cf10469dc3eef98fa0f03f4cb15f5dadfcfd56c8b25fa45aba20e673f7')):
        raw=(package/'inputs.json').read_bytes();need(pin(raw)['sha256']==digest,'published complete dependency lock')
        lock=json.loads(raw);dependency_inputs[str(package/'inputs.json')]=pin(raw)
        for name,want in lock['files'].items():
            p=package/name;b=p.read_bytes()
            need(pin(b)=={k:want[k] for k in ('bytes','sha256')} and (p.stat().st_mode&0o777)==0o644,'entire fixed dependency source')
            dependency_inputs[str(p)]=pin(b)
    rules=json.loads((HERE/'nested-loader-rules-v2.json').read_bytes())
    D=load(HERE/'nested_derivation.py','finite_nested_deriver')
    N=load(HERE/'nested_context.py','finite_nested_context')
    G=load(HERE/'basis/retained_graphs.py','finite_original_local_graph_deriver')
    P=load(args.parent_pin_package/'derive.py','finite_parent_read_deriver')
    J=load(args.parser_package/'derive.py','finite_parser_deriver')
    C=load(args.parser_package/'cache.py','finite_original_cache')
    bases={role:(HERE/'basis'/row['filename']).read_bytes() for role,row in rules.items()}
    bases['join3470']=(args.parser_package/'basis/join3470.py').read_bytes()
    original_inputs={str(p):pin(p.read_bytes()) for p in [HERE/'nested_derivation.py',HERE/'nested_context.py',
        HERE/'nested-loader-rules-v2.json',HERE/'basis/retained_graphs.py',args.parent_pin_package/'derive.py',
        args.parser_package/'derive.py',args.parser_package/'cache.py',args.parser_package/'basis/join3470.py']}
    original_inputs.update(dependency_inputs)
    original_inputs.update({str(HERE/'basis'/row['filename']):pin((HERE/'basis'/row['filename']).read_bytes()) for row in rules.values()})
    original_inputs[str(HERE/'controls.py')]=pin((HERE/'controls.py').read_bytes())
    accepted=[];rejected=[]
    def refuse(label,fn):
        try:fn()
        except (AssertionError,ValueError) as e:
            rejected.append(dict(name=label,type=type(e).__name__,message=str(e)))
        else:raise AssertionError('unexpected accept: '+label)
    for role,row in rules.items():
        prior=G.source if role=='final-source' else P.derive if role=='parent-custody' else None
        actual,proof=D.derive(bases[role],role,rules,prior)
        accepted.append(dict(name='whole-source-'+role,proof=proof))
        refuse('changed-full-source-'+role,lambda role=role,prior=prior:D.derive(bases[role]+b'\n',role,rules,prior))
    refuse('unknown-loader-role',lambda:D.derive(bases['final-source'],'unknown',rules))
    with tempfile.TemporaryDirectory(prefix='noalias-nested-loader-controls-') as temp:
        root=Path(temp).resolve();top={name:str(root/name) for name in (
            'successor_consumer_package','original_factory_consumer_package','e891_consumer_package',
            'parent_consumer_package','source_package','prepared_source_root')}
        paths=N.role_paths(top)
        for role,path in paths.items():save(path,bases[role])
        cache=C.MatchCache();context=N.Context(paths,rules,bases,D,G,P,J,cache)
        namespace={'__name__':'unknown_fixed_test','__file__':str(root/'unknown.py')}
        context.execute(b'value=(1,2,3)\n',root/'unknown.py',namespace)
        need(namespace['value']==(1,2,3) and '_explicit_nested_reader' not in namespace,'unknown modules execute unchanged')
        accepted.append(dict(name='unknown-role-original-execution'))
        refuse('wrong-declared-role',lambda:context.execute(bases['final-common'],paths['final-common'],{},'factory-common'))
        refuse('known-path-whole-mutation',lambda:context.execute(bases['final-common']+b'\n',paths['final-common'],{'__file__':str(paths['final-common'])}))
        refuse('known-path-logical-file-mismatch',lambda:context.execute(bases['final-common'],paths['final-common'],{'__file__':'wrong'}))
        common=load(paths['parent-common'],'finite_original_common')
        binding=load(paths['parent-source-binding'],'finite_original_readback_outputs')
        original=binding.ReadbackOutputs(common,root/'prepared',{'full_original_reports':{}})
        wrapped=context.wrap_outputs(original)
        need(wrapped.saved is original.saved and wrapped.reports is original.reports
             and wrapped.save==original.save and wrapped.save_report==original.save_report,
             'original complete output methods and mutable accounting retained')
        original_module_code=common.module.__code__
        sample=b'fn alpha(x:u64)->u64\nentry(x:u64)\n ret x\nend\nfn beta(y:u64)->u64\nentry(y:u64)\n ret y\nend\n'
        audit=[];active=[False]
        def watch(event,args):
            if active[0] and event=='open' and args and str(args[0])==str(paths['join3470']):
                audit.append([str(args[0]),str(args[1])])
        sys.addaudithook(watch)
        active[0]=True
        baseline=common.module(paths['join3470'],'finite_original_join')
        active[0]=False;original_opens=list(audit);audit.clear()
        expected=baseline.functions(sample,2)
        active[0]=True
        derived=wrapped.module(paths['join3470'],'finite_derived_join')
        active[0]=False;derived_opens=list(audit)
        need(original_opens==derived_opens and len(original_opens)==1,'original single full open preserved')
        value=derived.functions(sample,2);need(value==expected and list(value)==list(expected),'whole values and insertion order')
        value['alpha']=b'mutated caller value'
        need(derived.functions(sample,2)==expected,'fresh caller-owned dict on every hit')
        refuse('cached-original-count-guard',lambda:derived.functions(sample,3))
        duplicate=sample+sample.split(b'fn beta',1)[0]
        refuse('original-duplicate-miss',lambda:derived.functions(duplicate))
        refuse('original-duplicate-hit',lambda:derived.functions(duplicate))
        need(derived.functions.__code__.co_filename==baseline.functions.__code__.co_filename
             and derived.functions.__code__.co_firstlineno==baseline.functions.__code__.co_firstlineno,
             'fixed logical filename and parser line numbering')
        a=context.load_join(paths['join3470'],bases['join3470'],'finite_composer_join')
        need(sys.modules['finite_composer_join'] is a and a.__file__==str(paths['join3470'])
             and a.functions(sample,2)==expected,'original composer ModuleType/sys.modules/return convention')
        refuse('wrong-composer-basis-path',lambda:context.load_join(paths['final-common'],bases['join3470'],'wrong'))
        unknown=root/'unknown.py';save(unknown,b'value=(3,2,1)\n')
        untouched=wrapped.module(unknown,'finite_untouched_module')
        need(untouched.value==(3,2,1) and '_explicit_nested_reader' not in untouched.__dict__,'all other original modules unchanged')
        for role in ('compose3476','compose3478'):
            module=wrapped.module(paths[role],'finite_'+role)
            need(module.__file__==str(paths[role]) and callable(module.compose),'both complete original composer modules load')
        need(common.module.__code__ is original_module_code,'no global original common loader replacement')
        for role,path in paths.items():need(path.read_bytes()==bases[role],'all original physical source bytes retained')
        accepted.append(dict(name='three-path-forwarder-and-whole-loaders',original_open_events=original_opens,
                             derived_open_events=derived_opens,context=context.report()))
    for path,row in original_inputs.items():need(pin(Path(path).read_bytes())==row,'all actual source inputs unchanged')
    result=dict(schema='heptatorch.noalias3485.explicit-nested-loader-controls.v1',
        status='PASS_FINITE_WHOLE_SOURCE_AND_NESTED_LOADER_CONTROLS_ONLY',
        inputs=original_inputs,accepted=accepted,rejected=rejected,accepted_count=len(accepted),rejected_count=len(rejected),
        complete_reader_executed=False,performance_qualified=False,compiler_executed=False,native_executed=False,Torch_executed=False)
    row=save(args.output,result);print(json.dumps(dict(status=result['status'],report=row),sort_keys=True))
if __name__=='__main__':main()
