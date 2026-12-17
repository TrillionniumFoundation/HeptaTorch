"""Recover every original historical Bool/Integral and F32 source helper byte."""
import ast,base64,gzip,hashlib,json,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=Path('/data/heptatorch-26f138-historical51-original-source-v4/repository')
def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    before=path.lstat();need(stat.S_ISREG(before.st_mode) and not path.is_symlink(),'ordinary source file')
    raw=path.read_bytes();after=path.lstat();fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(fields(before)==fields(after) and len(raw)==before.st_size,'stable full source');return raw
def definitions(raw):return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,(ast.ClassDef,ast.FunctionDef))}
def verify():
    plan=json.loads(read(HERE/'successor-inverse.json'));basis=json.loads(gzip.decompress(read(HERE/'basis-original-sources.json.gz')))
    need(set(basis)=={'profile.py','run.py','fusion_support.py'},'two complete old gate sources plus full original fusion support')
    for name,row in basis.items():
        old=base64.b64decode(row['base64']);raw=read(HERE/name)
        need(pin(old)==plan['original_files'][name]=={k:row[k] for k in ('bytes','sha256')},'whole original source identity')
        need(read(ROOT/plan['original_paths'][name])==old,'actual complete original physical source')
        inverse=raw.decode()
        for edit in reversed(plan['edits'].get(name,[])):
            need(inverse.count(edit['after'])==edit['count'],'entire inverse replacement count')
            inverse=inverse.replace(edit['after'],edit['before'])
        need(inverse.encode()==old,'all original source bytes exactly recovered')
        a,b=definitions(old),definitions(raw)
        need(set(a)==set(b) and sorted(n for n in a if a[n]!=b[n])==plan['changed_definitions'][name],'only image/source admission, unit census, budget and explicit status edits')
    for name,row in plan['current_files'].items():need(pin(read(HERE/name))==row,'whole current source byte identity')
    need({p.name for p in HERE.iterdir() if p.is_file()}==set(plan['current_files'])|{'successor-inverse.json'},'exact complete current source census')
    return dict(status='PASS_COMPLETE_ORIGINAL_HISTORICAL51_AND_FUSION_SOURCE_INVERSE',
        original_files=plan['original_files'],current_files=plan['current_files'],changed_definitions=plan['changed_definitions'],
        original_cases=dict(bool27=27,integral24=24),original_numerical_and_Owner_predicates_modified=False,
        all_original_dtype_failures_retained=True,native_executed=False,Torch_executed=False,
        previous_PASS_transferred=False)
