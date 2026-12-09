"""Preserve the entire original clamp result/control gate with declared counts."""
import ast
from pathlib import Path
from capture_common import need, sha

ORIGINAL_CI='68c2aaf43071f20f02252f4a4585ef17104139fd0a1a5cd4b85db7cfc48ad098'
SOURCE='c0321ac4e9c03f3bd9be5b36c454b4fa94d7cbe15137e3f9fb67d9480e339cfe'
IMAGE='de31d30035417d8800f3f327d1fac8db23c421d485b884e6f710a07fbe1f539a'
PARENT_SOURCE='4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464'
PARENT_IMAGE='ef542783cd5532b0aebb13c6ccad29549a9f4ed9185df34fa8a5fabd9cf4e7a5'
MATRIX='eb54cb20263fb6cc650be1c51c40e8a0276c5224bbcc5226cb17475fa4cb6345'


def original_result_gate(repository,result,first,inputs):
    path=Path(repository)/'tools/current_runtime/clamp_activations_f32/ci.py'
    source=inputs.bind(path,ORIGINAL_CI).decode()
    start=source.index('    if (result["status"] != "PASS"')
    end=source.index('    for path, digest in watched.items():',start)
    original=source[start:end]
    derived=original
    edits=[('result["cases"] != 852','result["cases"] != 1044'),
           ('result["direct_leaf_cases"] != 368','result["direct_leaf_cases"] != 560'),
           ('result["backward_cases"] != 622','result["backward_cases"] != 814')]
    for before,after in edits:
        need(derived.count(before)==1,'one explicit original matrix denominator')
        derived=derived.replace(before,after,1)
    restored=derived
    for before,after in reversed(edits):
        need(restored.count(after)==1,'one exact inverse denominator')
        restored=restored.replace(after,before,1)
    need(restored==original,'entire original report/control gate retained')
    namespace={}
    exec(compile('def gate(result,first):\n'+derived+'    return control_counts\n',
                 str(path)+'#explicit-hard-successor-gate','exec',dont_inherit=True,optimize=0),namespace)
    controls=namespace['gate'](result,first)
    need(result['schema']=='heptatorch.hard-sigmoid-swish-f32-qualification.v1'
         and result['elements']==18184 and result['expected_frames']==2935
         and result['kinds']==[0,1] and result['native_executed'] is True
         and result['pytorch_executed'] is True and result['all_inputs_unchanged'] is True
         and result['canonical_credit'] is False and result['full_pytorch_rewrite_complete'] is False,
         'complete explicit Hard matrix and actual execution scope')
    need(first['source_sha256']==SOURCE and first['native_sha256']==IMAGE,
         'actual new978 source and native image')
    return dict(original_ci_sha256=ORIGINAL_CI,original_gate_sha256=sha(original.encode()),
        derived_gate_sha256=sha(derived.encode()),whole_original_gate_inverse_exact=True,
        edits=[dict(before=a,after=b) for a,b in edits],controls=controls,
        original_cases_retained=852,expanded_cases=1044,original_control_records_retained=38)
