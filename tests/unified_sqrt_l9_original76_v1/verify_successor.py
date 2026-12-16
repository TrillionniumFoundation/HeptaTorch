"""Whole original76 gate inverse; every original numeric/Owner/frame predicate stays fixed."""
import ast,base64,gzip,hashlib,importlib.util,json,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=Path('/data/heptatorch-26f138-original35-remaining-source-v1/repository')
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),'ordinary complete source')
    raw=path.read_bytes();b=path.stat();fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(fields(a)==fields(b) and len(raw)==a.st_size,'stable complete source');return raw
def declarations(raw):return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def function(raw,name):
    node=next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef) and n.name==name)
    return b''.join(raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
def verify():
    plan=json.loads(read(HERE/'successor-inverse.json'));basis=json.loads(gzip.decompress(read(HERE/'basis-original-gate.json.gz')))
    need(len(basis)==10 and set(basis)==set(plan['original_files']),'entire fixed original10 source gate')
    for name,row in basis.items():
        old=base64.b64decode(row['base64']);raw=read(HERE/name)
        need(pin(old)=={k:row[k] for k in ('bytes','sha256')}==plan['original_files'][name],'whole original source identity')
        need(read(ROOT/'tests/common2019_original76_gradfn_v1'/name)==old,'all actual predecessor source files remain byte identical')
        text=raw.decode()
        for change in reversed(plan['edits'].get(name,[])):
            need(text.count(change['after'])==change['count'],'complete whole source inverse cardinality')
            text=text.replace(change['after'],change['before'])
        need(text.encode()==old,'entire original gate source recovered')
        if name.endswith('.py'):
            a,b=declarations(old),declarations(raw);need(set(a)==set(b),'complete original declaration census')
            need(sorted(n for n in a if a[n]!=b[n])==plan['changed_definitions'][name],'only explicit source/build admission or orchestration changes')
    original=read(HERE/'basis-current2662-binding.py');raw=read(HERE/'binding.py');text=raw.decode()
    need(pin(original)['sha256']=='75b60dbabfe9f7c370d15d09e9860447950b691be6bf4c10a041177b3ea9bd78','whole current17-source gate binding')
    for row in reversed(plan['binding_edits']):
        need(text.count(row['after'])==row['count'],'exact inherited binding source inverse');text=text.replace(row['after'],row['before'])
    need(text.encode()==original and declarations(original)==declarations(raw),'inherited complete20 binding functions unchanged')
    for filename,names in {'run.py':['frozen_sources','reference_inputs','build_binding'],
        'qualify.py':['child','frames','wire'],
        'original_qualifier.py':['require','qualify_legacy'],
        'observer_binding.py':['load_adapter','originals','verify_executed']}.items():
        old=base64.b64decode(basis[filename]['base64']);raw=read(HERE/filename)
        for name in names:need(function(old,name)==function(raw,name),'whole original numeric/Owner/transport/gradfn definition: '+filename+'/'+name)
    for name,row in plan['current_files'].items():need(pin(read(HERE/name))==row,'all complete current producer bytes')
    need({p.name for p in HERE.iterdir() if p.is_file()}==set(plan['current_files'])|{'successor-inverse.json'},'entire current package census')
    original_verifier=ROOT/'tests/common2019_original76_gradfn_v1/verify_migration.py'
    spec=importlib.util.spec_from_file_location('original76_whole_predecessor_source_verifier',original_verifier)
    legacy=importlib.util.module_from_spec(spec);spec.loader.exec_module(legacy);legacy_proof=legacy.verify()
    return dict(status='PASS_WHOLE_ORIGINAL10_GATE_AND_COMPLETE_COMMON2662_SOURCE_INVERSES',
        original_files=plan['original_files'],current_files=plan['current_files'],changed_definitions=plan['changed_definitions'],
        inherited_original_source_inverse=legacy_proof,cases=76,suite_cases=[26,32,14,4],
        all_original_numerical_Owner_frame_and_gradfn_comparison_predicates_unchanged=True,
        existing_explicit_gradfn_mode_preserved=True,native_executed=False,Torch_executed=False,runtime_qualified=False)
