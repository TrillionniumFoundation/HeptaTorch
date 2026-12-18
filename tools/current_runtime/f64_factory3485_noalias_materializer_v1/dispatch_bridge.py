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

def actual_hook(source,parent,previous):
    actual=C.functions(source);old=C.functions(parent)
    name=previous['retained']['name'];target=previous['target']['name']
    need(actual[name]==old[name] and actual[target]==old[target],
         'the complete retained hook and unary target are unchanged')
    need(actual['command']!=actual[name],'actual E48 root is not the retained alias')
    import re
    pattern=rb'v494:u64 = call\(v467,v469,v470,v474,v475\) \{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}'
    need(not re.findall(pattern,actual['command']) and re.findall(pattern,actual[name])==[target.encode()],
         'only the separately proved retained function contains the old v494 site')
    result=dict(previous)
    result.update(actual_root=dict(name='command',**C.pin(actual['command'])),
        actual_entry=dict(name='entry',**C.pin(actual['entry'])),
        previous_subject_hook=previous,actual_source=C.SOURCE,explicit_parent_subject=C.PARENT)
    return result

def prove(source,canonical,bind=None):
    parent,relation=C.chain(source,canonical,bind)
    old=C.old('dispatch_bridge.py',bind)
    original=old.prove(parent,canonical,bind)
    hook=actual_hook(source,parent,original['hook'])
    return dict(schema='heptatorch.E48.materializer.actual-root-domain-composition.v1',
        status='PASS_E48_ROOT_WITH_EXPLICIT_COMPLETE_PARENT_DOMAINS_SOURCE_ONLY',
        actual_source=C.SOURCE,canonical_source=C.CANONICAL,explicit_parent_subject=C.PARENT,
        actual_source_relation=relation,complete_explicit_parent_certificate=original,
        complete_twelve_domain_proof=original['complete_twelve_domain_proof'],
        twelve_domain_subject=C.PARENT,hook=hook,all_original_domain_conditions_retained=True,
        source_only=True,native_executed=False,Torch_executed=False,
        original33_source_gates_passed=False,full_original35_qualified=False)

def prove_routes(source,canonical,group):
    parent,relation=C.chain(source,canonical)
    original=C.old('dispatch_bridge.py').prove_routes(parent,canonical,group)
    actual=C.functions(source)
    composed=dict(schema='heptatorch.E48.original-command-domain-composition.v1',
        actual_source=C.SOURCE,explicit_parent_subject=C.PARENT,
        actual_source_relation=relation,
        complete_parent_proof=original['complete_actual_dispatch_source_proof'],
        domains=original['complete_actual_dispatch_source_proof']['domains'],
        domains_are_explicit_parent_subjects=True,
        native_executed=False,full_original35_qualified=False)
    result=dict(original)
    result.update(schema='heptatorch.E48.actual-original-command-route.v1',
        source_sha256=SOURCE,actual_entry_sha256=sha(actual['entry']),
        actual_command_sha256=sha(actual['command']),
        actual_to_command_sha256=sha(actual['to_command']),
        actual_predicate_command_sha256=sha(actual['predicate_command']),
        complete_actual_dispatch_source_proof=composed,
        actual_root_to_retained_hook=actual_hook(source,parent,original['actual_root_to_retained_hook']),
        complete_explicit_parent_route=original,explicit_parent_subject=C.PARENT,
        source_chain=relation,actual_root_and_historical_domain_subjects_separate=True)
    return result

def binary_route(actual,canonical):
    # The complete binary proof is executed directly on the actual complete maps.
    need(len(actual)==3485 and len(canonical)==800,'complete maps at original binary entry')
    return C.old('dispatch_bridge.py').binary_route(actual,canonical)
