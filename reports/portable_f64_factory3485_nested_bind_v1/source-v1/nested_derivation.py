"""Explicit whole-source loader inverses, retaining every other original body."""
import ast,hashlib

def need(ok,message):
    if not ok:raise AssertionError('explicit nested source reader: '+message)
def pin(raw):
    need(type(raw) is bytes,'whole immutable source bytes')
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def functions(raw):
    lines=raw.splitlines(keepends=True)
    rows=[n for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))]
    need(len(rows)==len({n.name for n in rows}),'unique complete definitions')
    return {n.name:b''.join(lines[n.lineno-1:n.end_lineno]) for n in rows}
def derive(raw,role,rules,prior=None):
    need(type(role) is str and role in rules,'fixed loader role')
    rule=rules[role];need(pin(raw)==rule['basis'],'whole original fixed role source')
    need(b'_explicit_nested_reader' not in raw,'new explicit loader capability')
    candidate,prior_proof=(raw,None) if prior is None else prior(raw)
    intermediate=candidate;edits=[]
    for row in rule['edits']:
        before,after=row['before'].encode(),row['after'].encode()
        need(before.count(b'\n')==after.count(b'\n')==1,'one physical loader line retained')
        need(candidate.count(before)==1,'unique complete original loader line')
        n=candidate.index(before);edits.append(dict(offset=n,before=row['before'],after=row['after']))
        candidate=candidate[:n]+after+candidate[n+len(before):]
    restored=candidate
    for row in reversed(edits):
        n=row['offset'];before=row['before'].encode();after=row['after'].encode()
        need(restored[n:n+len(after)]==after,'whole current loader inverse span')
        restored=restored[:n]+before+restored[n+len(after):]
    need(restored==intermediate,'all original intermediate bytes restored')
    old,new=functions(intermediate),functions(candidate)
    need(list(old)==list(new),'all original complete definitions and order')
    changed=[name for name in old if old[name]!=new[name]]
    need(set(changed)==set(rule['changed_functions']),'only declared loader definitions differ')
    need(intermediate.count(b'\n')==candidate.count(b'\n'),'whole loader layer line numbers preserved')
    compile(candidate,'explicit-nested-loader:'+role,'exec',dont_inherit=True,optimize=0)
    return candidate,dict(
        schema='heptatorch.noalias3485.explicit-nested-loader-derivation.v1',
        status='PASS_WHOLE_LOADER_SOURCE_INVERSE_ONLY',role=role,
        original=pin(raw),intermediate=pin(intermediate),candidate=pin(candidate),
        prior_complete_derivation=prior_proof,loader_edits=edits,
        intermediate_whole_inverse=pin(restored),changed_definitions=changed,
        all_other_definitions={name:pin(body) for name,body in old.items() if name not in changed},
        loader_line_numbers_preserved=True,physical_reads_skipped=False,
        original_disk_sources_modified=False,full_binding_executed=False,
        compiler_executed=False,native_executed=False,Torch_executed=False)
