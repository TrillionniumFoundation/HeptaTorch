"""Explicit E48 original35 source bridge. No build or numerical qualification."""
import hashlib
from pathlib import Path
import types
_HERE=Path(__file__).resolve().parent
_ctx_path=_HERE/'context.py'
_ctx_raw=_ctx_path.read_bytes()
if hashlib.sha256(_ctx_raw).hexdigest()!='b338d5a3fe496e558a29da572dc0a11b1470db0d9ade459e447b49dc42e9cc1a':
    raise ValueError('whole E48 source context')
C=types.ModuleType('E48_materializer_context');C.__file__=str(_ctx_path)
exec(compile(_ctx_raw,str(_ctx_path),'exec',dont_inherit=True,optimize=0),C.__dict__)
need=C.need
sha=C.sha
SOURCE=C.SOURCE['sha256']
CANONICAL=C.CANONICAL['sha256']

def source_paths():return [Path(__file__).resolve(),*C.source_paths()]
def bind_dependencies(bind=None):return C.dependencies(bind)

def prove_bodies(source,canonical,support,contract,tombstone,names):
    before=C.dependencies()
    original=C.load(C.HERE/'basis/fe/original/fe_domain.py',role='E48_original_complete_FE_reader')
    path=C.HERE/'basis/fe/current/fe_domain.py'
    actual=C.load(path,role='E48_current_complete_FE_reader')
    old_raw=C.read(original.__file__);new_raw=C.read(path)
    expected=old_raw
    for old,new in [('d21a92777d4be709d05872a6d7d838bc8c2016c4106ab634923ce6bcb4b15787',SOURCE),
                    ('11581825',str(C.SOURCE['bytes']))]:
        need(expected.count(old.encode())==1,'one original FE source admission literal')
        expected=expected.replace(old.encode(),new.encode(),1)
    need(expected==new_raw,'entire actual FE producer is exactly the existing two-literal derivation')
    need(C.pin(source)==C.SOURCE and C.pin(canonical)==C.CANONICAL,'complete FE source subjects')
    result=actual.prove_bodies(source,canonical,support,contract,tombstone,names)
    need(result['selected_functions']==99 and result['aggregate_functions']==97
         and result['linked_support_functions']==2 and len(result['unchanged_actual_body_sha256'])==88
         and len(result['changed_actual_body_identities'])==9
         and result['actual_FE_domain']['complete_guard_cases']==380
         and result['actual_FE_domain']['total_completed_leaves']==524,
         'the complete original FE population, changed-body proofs and every completed leaf')
    need(C.dependencies()==before,'whole physical FE closure unchanged')
    result['materializer_FE_source_entry']=dict(original=C.pin(old_raw),derived=C.pin(new_raw),
        original33_producer_files_preserved=True,all_original_FE_predicates_preserved=True,
        source_consumer_commit='212b5a800f6b9f08c507ffd6a4505c8ca605c643',
        source_only=True,native_executed=False,original33_source_gates_passed=False,full_original35_qualified=False)
    return result

def derive(raw,rewrite):
    original=C.read(C.OLD/'basis/fe_routes.py')
    need(C.function(raw,'prove_bodies')==C.function(original,'prove_bodies'),
         'the entire original rejecting FE body remains the inverse subject')
    before=C.function(raw,'prove_bodies')
    after='def prove_bodies(source, canonical, support, contract, tombstone, names):\n'
    after+=C.loader('fe_bridge.py')
    after+='    return implementation.prove_bodies(source, canonical, support, contract, tombstone, names)'
    return rewrite.derive(raw,[dict(label='complete E48 FE99 domain with original 380 guards and 524 leaves',
        before=before,after=after,count=1)],['prove_bodies'])
