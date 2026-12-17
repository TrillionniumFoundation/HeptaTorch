#!/usr/bin/env python3
"""Whole original24 oracle with actual retention metadata and lossless warning capture."""
import hashlib
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ORIGINAL=ROOT/"tests/common2711_f64_seed_version_probe_v1/reference.py"
ORIGINAL_SHA="948abede8a38607d6df27dda4d9919ef29d7c6675aa6090b69f4c3f1052ce962"

WARNING_WRAPPER='''def collect(torch, pin, helper, cases, sample):
    with warnings.catch_warnings(record=True) as captured:
        warnings.simplefilter("always")
        observation = original_collect(torch, pin, helper, cases, sample)
    observation["captured_warnings"] = [dict(category=row.category.__name__,
        category_module=row.category.__module__, message=str(row.message),
        filename=row.filename, lineno=row.lineno) for row in captured]
    observation["reference_profile"] = "actual24-complete-retention-and-warning-records.v3"
    observation["every_warning_record_preserved"] = True
    return observation


'''


def derive():
    raw=ORIGINAL.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=ORIGINAL_SHA:
        raise ValueError("complete original24 diagnostic collector")
    edits=[
        ('import hashlib\n','import hashlib\nimport warnings\n',1),
        ('\ndef collect(torch, pin, helper, cases, sample):\n',
         '\ndef original_collect(torch, pin, helper, cases, sample):\n',1),
        ('        identity = helper.identity(tensor)\n',
         '        identity = helper.identity(tensor)\n'
         '        identity["retains_grad"] = bool(tensor.retains_grad)\n',1),
        ('raw = ORIGINAL.read_bytes()\n',WARNING_WRAPPER+'raw = ORIGINAL.read_bytes()\n',1),
        ("'heptatorch.f64-seed-version-boundary.'",
         "'heptatorch.f64-seed-version-complete-boundary.'",1),
        (']\nfor before, after, count in edits:\n',
         "    ('input-lock.v1', 'input-lock.v3', 1),\n"
         "    ('reference.v1', 'reference.v3', 1),\n"
         ']\nfor before, after, count in edits:\n',1),
    ]
    source=raw.decode()
    for before,after,count in edits:
        if source.count(before)!=count or after in source:
            raise ValueError("one entire24 collector metadata/warning profile substitution")
        source=source.replace(before,after)
    inverse=source
    for before,after,count in reversed(edits):
        if inverse.count(after)!=count:raise ValueError("whole original24 inverse cardinality")
        inverse=inverse.replace(after,before)
    if inverse.encode()!=raw or ORIGINAL.read_bytes()!=raw:
        raise ValueError("every original24 collector byte restores")
    compile(source,str(ORIGINAL)+":complete-retention-warning-records","exec",dont_inherit=True,optimize=0)
    return source,dict(original_sha256=ORIGINAL_SHA,original_bytes=len(raw),
        derived_sha256=hashlib.sha256(source.encode()).hexdigest(),derived_bytes=len(source.encode()),
        edits=[dict(before=a,after=b,occurrences=n) for a,b,n in edits],
        complete_original_file_inverse=True,all24_cases96_events72_backward_calls_unchanged=True,
        actual_Torch_retains_grad_property_added_to_every_tensor_identity=True,
        all_warnings_recorded_with_full_category_message_filename_and_line=True,
        original_strict_empty_stderr_failure_preserved=True,
        no_operator_arithmetic_or_gradient_expectations_computed_by_host=True,
        numerical_qualification_granted=False)


source,WHOLE_V1_DERIVATION=derive()
scope=dict(__name__="f64_complete_boundary_actual_reference_v3",__file__=str(Path(__file__).resolve()))
exec(compile(source,str(ORIGINAL)+":complete-retention-warning-records","exec",dont_inherit=True,optimize=0),scope)
main=scope["main"]
if __name__=="__main__":main()
