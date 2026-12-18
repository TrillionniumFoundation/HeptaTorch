"""Freeze and check the separate complete-reader derivation package, without a full bind."""
import ast,hashlib,json,shutil,sys,types
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'optimized-bind-package-v2'
RESULT=ROOT/'optimized-bind-source-controls-v2'
assert not OUT.exists() and not RESULT.exists()
OUT.mkdir(mode=0o755);RESULT.mkdir(mode=0o755)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):
    raw=value if type(value) is bytes else (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
    with path.open('xb') as stream:stream.write(raw)
    path.chmod(0o644);assert path.read_bytes()==raw
def load(raw,path,name):
    module=types.ModuleType(name);module.__file__=str(path)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
    return module
mapping={'optimized_bind.py':'optimized_bind_v2.py','adapter.py':'optimized_adapter.py','custody_read_once.py':'custody_read_once.py',
         'retained_graphs.py':'retained_graphs.py','basis-binding.py':'basis-binding.py','basis-custody.py':'basis-custody.py','basis-source.py':'basis-source.py'}
rows={}
for target,source in mapping.items():
    raw=(ROOT/source).read_bytes();compile(raw,str(OUT/target),'exec',dont_inherit=True,optimize=0)
    save(OUT/target,raw);rows[target]=dict(pin(raw),mode='100644')
lock=dict(schema='heptatorch.noalias3485.explicit-optimized-full-bind-inputs.v1',files=rows,
          profile='EXPLICIT_SOURCE_DERIVED_COMPLETE_READER_WITH_PIN_AND_LOCAL_GRAPH_REUSE',
          original_consumer_lock_sha256='2b335d98d95f941f818564f40373d84446117ea3000250d2ffd61d431ae95fe5',
          full_binding_qualified=False,pair_qualified=False,numerical_qualification_transferred=False)
save(OUT/'inputs.json',lock);lock_sha=pin((OUT/'inputs.json').read_bytes())['sha256']
E=load((OUT/'optimized_bind.py').read_bytes(),OUT/'optimized_bind.py','source_only_entry')
sources,before=E.bootstrap(lock_sha)
P=load(sources['custody_read_once.py'],OUT/'custody_read_once.py','source_only_pin')
G=load(sources['retained_graphs.py'],OUT/'retained_graphs.py','source_only_graphs')
A=load(sources['adapter.py'],OUT/'adapter.py','source_only_adapter');adapter=A.Adapter(P,G)
subject,executed,proof=adapter.binding_module(sources['basis-binding.py'],OUT/'basis-binding.py')
old,new=G.source_functions(sources['basis-binding.py']),G.source_functions(executed)
assert [n for n in old if old[n]!=new[n]]==['custody','bind']
assert old['main']==new['main'] and old['pair']==new['pair'] and old['artifact_bind']==new['artifact_bind']
K=load(sources['basis-custody.py'],OUT/'basis-custody.py','source_only_original_custody')
source_reader=adapter.source_reader(K,OUT/'basis-source.py','source_only_derived_source')
assert len(adapter.source_proofs)==1 and not adapter.custody_proofs
assert callable(source_reader.verify) and callable(subject.main)
after_sources,after=E.bootstrap(lock_sha)
assert sources==after_sources and E.canonical(before)==E.canonical(after)
refusals=[]
def refused(label,fn):
    try:fn()
    except (AssertionError,ValueError,FileNotFoundError,KeyError,TypeError) as error:
        refusals.append(dict(case=label,exception_type=type(error).__name__,message=str(error)))
    else:raise AssertionError('invalid fixed source accepted: '+label)
refused('wrong-original-binding',lambda:adapter.binding_module(sources['basis-binding.py']+b'\n',OUT/'basis-binding.py'))
refused('wrong-original-custody',lambda:adapter.custody(sources['basis-custody.py']+b'\n'))
refused('wrong-lock',lambda:E.bootstrap('0'*64))
for index,name in enumerate(sorted(mapping)):
    directory=RESULT/('mutated-'+str(index));shutil.copytree(OUT,directory)
    (directory/name).write_bytes((directory/name).read_bytes()+b'\n')
    # The unchanged trusted entry is compiled with the mutated package as its logical root.
    entry=load(sources['optimized_bind.py'],directory/'optimized_bind.py','finite_changed_source_'+str(index))
    refused('modified-'+name,lambda entry=entry:entry.bootstrap(lock_sha))
for label,change in [('mode',lambda p:(p/'adapter.py').chmod(0o600)),
                     ('missing',lambda p:(p/'adapter.py').unlink())]:
    directory=RESULT/label;shutil.copytree(OUT,directory);change(directory)
    entry=load(sources['optimized_bind.py'],directory/'optimized_bind.py','finite_'+label)
    refused(label,lambda entry=entry:entry.bootstrap(lock_sha))
for label,newlock in [('extra-role',dict(lock,files=dict(rows,extra=rows['adapter.py']))),
                      ('missing-role',dict(lock,files={n:r for n,r in rows.items() if n!='adapter.py'}))]:
    directory=RESULT/label;shutil.copytree(OUT,directory)
    (directory/'inputs.json').write_bytes((json.dumps(newlock,indent=2,sort_keys=True)+'\n').encode())
    changed_sha=pin((directory/'inputs.json').read_bytes())['sha256']
    entry=load(sources['optimized_bind.py'],directory/'optimized_bind.py','finite_'+label)
    refused(label,lambda entry=entry,changed_sha=changed_sha:entry.bootstrap(changed_sha))
report=dict(schema='heptatorch.noalias3485.optimized-bind-source-controls.v1',status='PASS_COMPLETE_FIXED_ADAPTER_SOURCE_ADMISSION_ONLY',
            lock=pin((OUT/'inputs.json').read_bytes()),inputs_before=before,inputs_after=after,whole_binding_derivation=proof,
            actual_source_loader_derivation=adapter.source_proofs,refusals=refusals,
            original_main_pair_artifact_functions_byte_identical=True,source_definitions_loaded_only=True,
            original_cold_tree_accessed=False,full_binding_executed=False,source_verify_executed=False,pair_executed=False,
            compiler_executed=False,native_executed=False,Torch_executed=False)
save(RESULT/'executed-binding.py',executed);save(RESULT/'report.json',report)
save(RESULT/'declared-source-inverse.json',proof)
print(json.dumps(dict(status=report['status'],lock=report['lock'],rejections=len(refusals)),sort_keys=True),flush=True)
