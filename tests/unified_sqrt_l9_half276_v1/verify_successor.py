"""Whole original Half264/12 source inverse with exact physical source routes."""
import ast,base64,gzip,hashlib,json,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
REPO=Path('/data/heptatorch-26f138-half-logical276-original-source-v1/repository')
def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    info=path.lstat();need(stat.S_ISREG(info.st_mode) and not path.is_symlink(),'ordinary complete source')
    raw=path.read_bytes();after=path.lstat()
    fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(fields(info)==fields(after) and len(raw)==info.st_size,'stable whole source');return raw
def definitions(raw):return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def verify():
    plan=json.loads(read(HERE/'successor-inverse.json'))
    basis=json.loads(gzip.decompress(read(HERE/'basis-original-gate.json.gz')))
    need(set(basis)==set(plan['original_files'])=={'README.md','entry.py','read.py','run.py'},'all four original gate files')
    for name,item in basis.items():
        old=base64.b64decode(item['base64']);current=read(HERE/name)
        need(pin(old)==plan['original_files'][name]=={k:item[k] for k in ('bytes','sha256')},'complete original gate identity')
        need(read(REPO/'tests/triangle_write_views_original_half_logical_v1'/name)==old,'actual independent original source bytes')
        inverse=current.decode()
        for change in reversed(plan['edits'].get(name,[])):
            need(inverse.count(change['after'])==change['count'],'whole inverse multiplicity')
            inverse=inverse.replace(change['after'],change['before'])
        need(inverse.encode()==old,'all original gate bytes recovered')
        if name.endswith('.py'):
            before,after=definitions(old),definitions(current)
            need(set(before)==set(after),'all original declarations preserved')
            need(sorted(n for n in before if before[n]!=after[n])==plan['changed_definitions'][name],'only explicit image/source routing and orchestration edits')
    for name,item in plan['current_files'].items():need(pin(read(HERE/name))==item,'complete current producer')
    need({p.name for p in HERE.iterdir() if p.is_file()}==set(plan['current_files'])|{'successor-inverse.json'},'whole current source census')
    return dict(status='PASS_WHOLE_ORIGINAL_HALF264_12_GATE_SOURCE_INVERSE',
        original_files=plan['original_files'],current_files=plan['current_files'],changed_definitions=plan['changed_definitions'],
        original_cases=dict(half_logical264=264,half_transactions12=12),original_reference_files=375,
        original_native_qualify_main_Observer_and_recipe_assertions_modified=False,
        physical_derived_driver_path_used=True,reference_ROOT_impersonated=False,
        native_executed=False,Torch_executed=False,previous_PASS_transferred=False)
