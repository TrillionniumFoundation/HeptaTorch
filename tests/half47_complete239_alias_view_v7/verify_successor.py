"""Whole previous v4 verification plus the new explicit full source inverse."""
import hashlib
import importlib.util
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01/source/tests/unified_sqrt_l9_half47_v4')
def verify(expected):
    path=HERE/'common.py';raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471':
        raise AssertionError('whole current common before import')
    spec=importlib.util.spec_from_file_location('original47_alias8_source_common',path)
    C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
    inputs=C.source_manifest(HERE,expected)
    derive=C.module(HERE/'derive.py','original47_alias8_whole_source_derivation')
    outputs,proof=derive.generate(C,HERE)
    for name,pin in proof['source13'].items():
        C.need(C.read(PARENT/name,C.simple(pin))==C.read(HERE/('basis-v4-'+name),C.simple(pin)),
               'all actual original v4 producer bytes retained at their real physical root')
    previous=C.module(PARENT/'verify_successor.py','unchanged_original_v4_source_guard',
        dict(bytes=5247,sha256='1715af71503430c4b806b92baccb36c6b2811bca874eb8695a37dde9986e5bf0')).verify()
    C.need(previous['status']=='PASS_WHOLE_ORIGINAL_HALF47_AND_V2_INVERSES_WITH_TWO_EXPLICIT_SQRT_SLOTS',
           'complete unmodified original v4/v3/v2/whole original47 source verification')
    for name,raw in outputs.items():
        C.need(C.read(HERE/name)==raw,'entire actual new physical source equals exact explicit derivation')
    C.unchanged(inputs)
    return dict(status='PASS_COMPLETE_ORIGINAL_V4_AND_EXPLICIT_ALIAS4_VIEW4_SOURCE_INVERSE',
        source_manifest_sha256=expected,whole_new_inputs=inputs,source_inverse=proof,
        complete_original_v4_source_guard=previous,original47_denominator=47,original239_denominator=239,
        original90_math_successors_retained=True,explicit_alias4_view4_added=True,
        original_opcode69_refusal_retained=True,original_v4_actual_failure_preserved=True,
        new_native_or_reference_executed=False,full_runtime_qualification_inferred=False)
