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

def prove(source,canonical,bind=None):
    parent,relation=C.chain(source,canonical,bind)
    path=C.HERE/'basis/policy/source_policy.py';raw=C.read(path,bind=bind)
    old=C.load(path,bind,'E48_original_complete_parameter_policy')
    original=old.prove(parent,canonical)
    # Only the whole-file identity at the outer entry changes; every guard,
    # complete original required-function loop and actual-root VM reexecutes.
    current=raw;edits=[]
    for before,after in [(C.PARENT['sha256'],C.SOURCE['sha256']),
                         (str(C.PARENT['bytes']),str(C.SOURCE['bytes']))]:
        need(current.count(before.encode())==1,'one complete parameter-source identity literal')
        at=current.index(before.encode());edits.append(dict(offset=at,before=before,after=after))
        current=current[:at]+after.encode()+current[at+len(before):]
    inverse=current
    for e in reversed(edits):
        at=e['offset'];need(inverse[at:at+len(e['after'])]==e['after'].encode(),'whole policy inverse position')
        inverse=inverse[:at]+e['before'].encode()+inverse[at+len(e['after']):]
    need(inverse==raw,'whole original policy producer inverse')
    derived=types.ModuleType('E48_actual_complete_parameter_policy');derived.__file__=str(path)
    exec(compile(current,str(path),'exec',dont_inherit=True,optimize=0),derived.__dict__)
    actual=derived.prove(source,canonical)
    need(actual['source_sha256']==SOURCE and actual['functions']==3485
         and actual['original_parameter_admission_opcodes']==[125,127]
         and actual['native_execution_performed'] is False,'complete direct actual parameter proof')
    actual.update(explicit_parent_proof=original,actual_source_relation=relation,
        whole_original_producer_inverse=dict(original=C.pin(raw),derived=C.pin(current),edits=edits,
        whole_inverse_exact=True,all_predicate_functions_unchanged=True))
    return actual

def verify_policy(source,repository,bind):
    repository=Path(repository)
    need(repository.is_absolute() and repository.resolve(strict=True)==repository,'real observer repository')
    for path in source_paths():C.read(path,bind=bind)
    canonical=C.read(repository/'tools/current_runtime/source/runtime.hepta',CANONICAL,bind)
    return prove(source,canonical,bind)

def derive(raw,rewrite):
    old=C.read(C.HERE/'basis/original-gates/source_policy_old.py')
    need(raw==old,'whole original parameter policy helper before adaptation')
    before=C.function(raw,'verify_policy')
    prefix=before[:before.index('    command = functions["command"]')]
    # Preserve real runtime.profile and all original four-function pins before
    # the actual-root domain is checked through the new explicit source layer.
    loader=C.loader('policy_bridge.py').replace('HERE.parent','here.parent')
    after=prefix+loader+'    result = implementation.verify_policy(source, repository, bind)\n'
    after+='    need(result["source_sha256"] == profile["source_sha256"], "actual policy and cold profile source agree")\n'
    after+='    result["units"] = profile["units"]\n    return result'
    return rewrite.derive(raw,[dict(label='complete actual E48 125/127 domain after original runtime and required-function pins',
        before=before,after=after,count=1)],['verify_policy'])
