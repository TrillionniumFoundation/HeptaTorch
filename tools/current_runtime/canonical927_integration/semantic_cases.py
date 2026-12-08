"""Literal old request mappings, with no calculated expected tensor values."""
import hashlib
import json
import struct

DTYPES={5:'float16',6:'bfloat16'}
UNARY={11:'sqrt',12:'exp',13:'log',14:'sigmoid',15:'tanh'}
LEGACY_ENTRY_SHA256='7b1db2c47be5e94c23455ea49fd4a74fde9184516f1e4c400a9d46538222fc0a'
LEGACY_ENTRY_BYTES=7497
LEGACY_REQUESTS=239


def literal(dtype,fe=False):
    return [1,2] if fe else [0x3c00 if dtype==5 else 0x3f80,0x8000]


def recipes():
    for dtype,index in ((5,369),(6,370)):
        for operation,name in UNARY.items():
            yield dict(group='half_neg',label='successor-unsupported-half%d-neg:unary-%d'%(dtype,operation),
                original_case_index=index,kind='unary',operation=operation,torch_operation=name,
                dtype=dtype,shape=[2],strides=[1],offset=0,words=literal(dtype),original_expected_status=7)
    for dtype in (5,6):
        yield dict(group='half47',label='unsupported-half%d-sqrt'%dtype,kind='unary',operation=11,
            torch_operation='sqrt',dtype=dtype,shape=[2],strides=[1],offset=0,
            words=literal(dtype),original_expected_status=7)
        for fe in (False,True):
            yield dict(group='half47',label=('same-frame-half-FE-view-%d' if fe else 'half-view-%d-111')%dtype,
                kind='view',operation=111,torch_operation='as_strided',same_frame_factory=fe,
                dtype=dtype,shape=[2],strides=[1],offset=0,words=literal(dtype,fe),original_expected_status=7)


CASES=list(recipes())
CASE_SHA256=hashlib.sha256((json.dumps(CASES,sort_keys=True,separators=(',',':'))+'\n').encode()).hexdigest()
COUNTS=dict(reference_rows=16,half_neg_original_case_count=371,half_neg_original_control_slots=46,
    half_neg_new_success_slots=10,half_neg_original_relu_success_slots=2,
    half_neg_added_frames=190,half_neg_added_owner_reads=60,half_neg_added_bitwise_elements=20,
    half47_original_requests=239,half47_previous_success_slots=88,
    half47_new_success_slots=6,half47_retained_refusals=145,half47_total_success_slots=94)


def raw_input(spec):
    return struct.pack('<2H',*spec['words'])
