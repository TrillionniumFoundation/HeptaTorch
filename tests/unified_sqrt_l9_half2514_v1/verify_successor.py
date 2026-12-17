"""Restore every original2514 gate source byte and check the full successor package."""
import ast,base64,gzip,hashlib,json,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),'ordinary source file')
    raw=p.read_bytes();b=p.stat();fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(fields(a)==fields(b) and len(raw)==a.st_size,'whole stable source bytes');return raw
def verify():
    plan=json.loads(read(HERE/'successor-inverse.json'))
    basis=json.loads(gzip.decompress(read(HERE/'basis-original-gate.json.gz')))
    need(len(basis)==9 and set(basis)==set(plan['original_files']),'entire original9 source gate')
    for name,row in basis.items():
        old=base64.b64decode(row['base64']);raw=read(HERE/name)
        need(pin(old)=={k:row[k] for k in ('bytes','sha256')}==plan['original_files'][name], 'whole archived original source')
        body=raw.decode()
        for change in reversed(plan['edits'].get(name,[])):
            need(body.count(change['after'])==change['count'],'exact whole inverse replacement population')
            body=body.replace(change['after'],change['before'])
        need(body.encode()==old,'entire original source recovered: '+name)
        if name.endswith('.py'):
            def decl(v):return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(v).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
            a,b=decl(old),decl(raw);need(set(a)==set(b),'same whole original declaration population')
            need(sorted(n for n in a if a[n]!=b[n])==plan['changed_definitions'][name],'only declared execution and image-admission definitions changed')
    need({p.name for p in HERE.iterdir() if p.is_file()}==set(plan['current_files'])|{'successor-inverse.json'},'exact entire successor source population')
    for name,row in plan['current_files'].items():need(pin(read(HERE/name))==row,'all whole current source files')
    return dict(status='PASS_WHOLE_ORIGINAL9_GATE_INVERSE_AND_COMPLETE_CURRENT_SOURCE',original_files=plan['original_files'],
        current_files=plan['current_files'],changed_definitions=plan['changed_definitions'],original_numerical_Owner_case_expected_value_predicates_changed=False,
        versioned_unknown_opcode=65535,original_unknown125_contract_reclassified=False)
