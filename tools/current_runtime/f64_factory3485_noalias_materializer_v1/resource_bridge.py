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

class RuntimeCallbackAdapter:
    """Preserve original transition for its callers; explicitly adapt only this API."""
    def __init__(self,rt,bind):
        need(callable(bind) and all(callable(getattr(rt,n,None)) for n in
             ('actual_source','restore_canonical','read')),'real runtime source interface')
        self.rt=rt;self.bind=bind;self.transitions=[]
        self.read=rt.read

    def actual_source(self,bind):
        need(bind is self.bind,'same complete input binder')
        value=self.rt.actual_source(bind)
        need(C.pin(value)==C.SOURCE,'runtime really describes E48')
        return value

    def restore_canonical(self,source,bind):
        need(bind is self.bind and C.pin(source)==C.SOURCE,'whole actual source at inverse boundary')
        canonical,original=self.rt.restore_canonical(source,bind)
        need(C.pin(canonical)==C.CANONICAL and original['schema']==
             'heptatorch.canonical-current-to800-source-inverse.v1',
             'the entire unchanged original runtime transition contract')
        need(original['source_sha256']==SOURCE and original['canonical_source_sha256']==CANONICAL
             and original['functions']==3485 and original['canonical_functions']==800
             and original['unchanged_functions']==700
             and len(original['changed_functions'])==100 and len(original['added_functions'])==2685,
             'all original transition identities and function populations')
        need(all(original[k] is True for k in ('whole_source_inverse_exact','whole_round_trip_exact',
             'all_definitions_and_order_accounted_for','source_lineage_only'))
             and all(original[k] is False for k in ('numerical_qualification_transferred',
             'native_execution_performed','full_pytorch_rewrite_complete')),
             'all original transition predicates and qualification boundaries')
        complete=C.resource(bind);restored,callback=complete.runtime_callback(bind).verify(source,bind)
        complete.validate_actual_inverse(callback)
        need(restored==canonical and sorted(callback['modified'])==original['changed_functions']
             and sorted(callback['added'])==original['added_functions'],
             'both complete inverses agree on every canonical byte and definition')
        self.transitions.append(dict(original_runtime_transition=original,
            actual_fixed_callback=callback,both_complete_canonical_results_equal=True))
        return canonical,callback

def reader_contract(bind=None):
    C.dependencies(bind);module=C.resource(bind)
    import ast
    tree=ast.parse(C.read(module.__file__,bind=bind))
    for name,args in [('resource_original_domain',['rt','bind']),
                      ('resource_half_audit_path',['actual','canonical','rt','bind'])]:
        n=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name]
        need(len(n)==1 and [a.arg for a in n[0].args.args]==args,'whole resource API')
    return dict(resource_commit='d99dca4c1a8693955f8ca9b7374b68bc77d2e6b4',
        resource=C.pin(C.read(module.__file__)),original_runtime_schema_preserved=True,
        callback_contract_explicitly_adapted=True,source_contract_only=True,
        complete_resource_join_executed=False,native_executed=False,full_original35_qualified=False)

def resource_original_domain(rt,bind):
    before=C.dependencies(bind);adapter=RuntimeCallbackAdapter(rt,bind)
    module=C.resource(bind);result=module.resource_original_domain(adapter,bind)
    module.validate_result(result, module.implementations(bind)[0])
    need(len(adapter.transitions)==1,'one actual full source-transition call, not a proof summary')
    need(C.dependencies(bind)==before,'all original resource and materializer inputs unchanged')
    result['generated_original_runtime_adapter']=dict(
        complete_transition_calls=adapter.transitions,original_runtime_return_schema_unchanged=True,
        explicit_fixed_callback_boundary=True,full_resource_join_actually_executed=True,
        native_executed=False,original33_source_gates_passed=False,full_original35_qualified=False)
    return result

def resource_half_audit_path(actual,canonical,rt,bind):
    before=C.dependencies(bind);adapter=RuntimeCallbackAdapter(rt,bind)
    result=C.resource(bind).resource_half_audit_path(actual,canonical,adapter,bind)
    need(len(adapter.transitions)==1 and C.dependencies(bind)==before,
         'complete actual audit and whole source-transition consumption')
    result['generated_original_runtime_adapter']=dict(complete_transition_calls=adapter.transitions,
        original_runtime_return_schema_unchanged=True,native_executed=False,full_original35_qualified=False)
    return result
