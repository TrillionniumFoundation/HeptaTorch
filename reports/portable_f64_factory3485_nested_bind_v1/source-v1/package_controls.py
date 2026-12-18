"""Exercise the complete new package admission and finite loader integration."""
import argparse,hashlib,json,tempfile,types
from pathlib import Path
def need(ok,message):
    if not ok:raise AssertionError(message)
def load(path,name):
    m=types.ModuleType(name);m.__file__=str(path)
    exec(compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0),m.__dict__)
    return m
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--package',type=Path,required=True);p.add_argument('--expected-lock-sha256',required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    E=load(a.package/'optimized_bind.py','finite_complete_nested_entry')
    sources,before=E.bootstrap(a.expected_lock_sha256)
    I=E.load(sources['integration.py'],a.package/'integration.py','finite_actual_nested_integration')
    N=E.load(sources['nested_context.py'],a.package/'nested_context.py','finite_actual_nested_context')
    A=E.load(sources['adapter.py'],a.package/'adapter.py','finite_actual_prior_adapter')
    P=E.load(sources['custody_read_once.py'],a.package/'custody_read_once.py','finite_actual_cold_pin_deriver')
    G=E.load(sources['retained_graphs.py'],a.package/'retained_graphs.py','finite_actual_graph_deriver')
    accepted=[dict(name='complete-48-file-bootstrap',files=len(before))];rejected=[]
    def refuse(name,fn):
        try:fn()
        except (AssertionError,ValueError) as e:rejected.append(dict(name=name,type=type(e).__name__,message=str(e)))
        else:raise AssertionError('unexpected accept: '+name)
    refuse('caller-lock-mismatch',lambda:E.bootstrap('0'*64))
    proof=E.parse(sources['consumer-inverse.json']);raw=sources['optimized_bind.py']
    for row in reversed(proof['edits']):
        n=row['offset'];old=row['before'].encode();new=row['after'].encode()
        need(raw[n:n+len(new)]==new,'complete current entry inverse anchor')
        raw=raw[:n]+old+raw[n+len(new):]
    need(raw==sources['basis-optimized/optimized_bind.py'],'entire original main and helper source restored')
    accepted.append(dict(name='whole-prior-eight-file-entry-inverse',proof=proof))
    with tempfile.TemporaryDirectory(prefix='noalias-complete-package-controls-') as tmp:
        root=Path(tmp).resolve();top={n:str(root/n) for n in (
            'successor_consumer_package','original_factory_consumer_package','e891_consumer_package',
            'parent_consumer_package','source_package','prepared_source_root')}
        top['consumer_package']=str(root/'cold-consumer');paths=N.role_paths(top)
        rules=E.parse(sources['nested-loader-rules.json'])
        for role,path in paths.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            name='parser/basis/join3470.py' if role=='join3470' else 'basis-nested/'+rules[role]['filename']
            E.save(path,sources[name])
        cold=root/'cold';cold.mkdir();E.save(cold/'build.json',top)
        original=root/'cold-consumer';original.mkdir()
        E.save(original/'binding.py',sources['basis-binding.py']);E.save(original/'custody.py',sources['basis-custody.py'])
        args=types.SimpleNamespace(build=cold,original_package=original,source_package=Path(top['source_package']))
        adapter,context,records=I.prepare(sources,a.package,args,A,P,G,E.read,E.parse,E.load,E.need,E.pin)
        subject,executed,derived=adapter.binding_module(sources['basis-binding.py'],original/'binding.py')
        need(callable(subject.main) and callable(subject.bind) and callable(subject.artifact_bind),'complete original binder entrypoints retained')
        K=subject.custody()
        reader=adapter.source_reader(K,paths['final-source'],'finite_actual_full_source_reader')
        common=reader.common()
        need(common.__file__==str(paths['final-common']) and callable(reader.verify),'actual source/common loading path retained')
        after=I.recheck(records,E.read,E.canonical,E.need)
        need(E.canonical(after)==E.canonical(records),'complete nested physical inputs unchanged')
        accepted.append(dict(name='actual-adapter-module-and-source-loader',derivation=derived,
                             source_derivations=adapter.source_proofs,context=context.report(),inputs=records))
        bad=E.parse(E.canonical(records).encode());bad['original_source_roles']['join3470']['sha256']='0'*64
        refuse('changed-declared-source-pin',lambda:I.recheck(bad,E.read,E.canonical,E.need))
        bad_identity=E.parse(E.canonical(records).encode())
        bad_identity['original_top']['physical_identity']['st_ino']+=1
        refuse('changed-original-top-inode',lambda:I.recheck(bad_identity,E.read,E.canonical,E.need))
        wrong=types.SimpleNamespace(build=cold,original_package=root/'wrong',source_package=args.source_package)
        refuse('different-original-cold-package',lambda:I.prepare(sources,a.package,wrong,A,P,G,E.read,E.parse,E.load,E.need,E.pin))
        refuse('wrong-complete-source-role',lambda:adapter.source_reader(K,paths['factory-source'],'finite_wrong_reader_role'))
    _,ending=E.bootstrap(a.expected_lock_sha256)
    need(E.canonical(before)==E.canonical(ending),'all new runtime bytes modes and physical identities unchanged')
    result=dict(schema='heptatorch.noalias3485.explicit-nested-package-controls.v1',
        status='PASS_COMPLETE_PACKAGE_AND_FINITE_LOADER_INTEGRATION_ONLY',
        accepted=accepted,rejected=rejected,accepted_count=len(accepted),rejected_count=len(rejected),
        inputs_before=before,inputs_after=ending,complete_bind_executed=False,pair_executed=False,
        compiler_executed=False,native_executed=False,Torch_executed=False,performance_qualified=False)
    record=E.save(a.output,result);print(json.dumps(dict(status=result['status'],report=record),sort_keys=True))
if __name__=='__main__':main()
