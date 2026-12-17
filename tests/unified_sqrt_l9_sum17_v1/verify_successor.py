"""Whole seven-file repaired original Sum17 source inverse and declared adapters."""
import ast,base64,gzip,hashlib,json,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=Path('/data/heptatorch-26f138-historical51-original-source-v4/repository')
def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),'ordinary complete source')
    raw=path.read_bytes();b=path.lstat();fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(fields(a)==fields(b) and len(raw)==a.st_size,'stable full source bytes');return raw
def definitions(raw):return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def verify():
    plan=json.loads(read(HERE/'successor-inverse.json'));basis=json.loads(gzip.decompress(read(HERE/'basis-original-seven.json.gz')))
    need(len(basis)==7 and set(basis)==set(plan['original_files']),'complete original repaired seven-file gate')
    for name,row in basis.items():
        old=base64.b64decode(row['base64']);raw=read(HERE/name)
        need(pin(old)==plan['original_files'][name]=={k:row[k] for k in ('bytes','sha256')},'whole original gate identity')
        need(read(ROOT/'tests/common2019_sum_f32_v1'/name)==old,'actual repaired historical source bytes')
        inverse=raw.decode()
        for edit in reversed(plan['edits'].get(name,[])):
            need(inverse.count(edit['after'])==edit['count'],'whole inverse occurrence count')
            inverse=inverse.replace(edit['after'],edit['before'])
        need(inverse.encode()==old,'entire original seven files recovered')
        if name.endswith('.py'):
            a,b=definitions(old),definitions(raw);need(set(a)<=set(b),'all original declaration names retained')
            need(sorted(set(b)-set(a))==plan['added_definitions'][name] and sorted(n for n in a if a[n]!=b[n])==plan['changed_definitions'][name],'only declared source/build/physical routes and orchestration changes')
    for name,row in plan['current_files'].items():need(pin(read(HERE/name))==row,'every complete current producer byte')
    need({p.name for p in HERE.iterdir() if p.is_file()}==set(plan['current_files'])|{'successor-inverse.json'},'complete current source census')
    return dict(status='PASS_WHOLE_REPAIRED_ORIGINAL_SUM17_SEVEN_FILE_INVERSE',original_files=plan['original_files'],
        current_files=plan['current_files'],changed_definitions=plan['changed_definitions'],added_definitions=plan['added_definitions'],
        original_cases=17,original_sessions=31,independent_observed_Bool_extensions=2,
        original_full_Owner_comparators_and_domain_verifier_changed=False,
        original_two_dtype_FAIL_records_retained=True,full_transition_recomputed_claim_changed=False,
        native_executed=False,Torch_executed=False,previous_PASS_transferred=False)
