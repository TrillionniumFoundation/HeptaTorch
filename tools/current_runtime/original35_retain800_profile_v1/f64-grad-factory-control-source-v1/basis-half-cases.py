"""The two unchanged original Half/BF16 factory and direct-view requests."""
import hashlib
import json

CASES=tuple(dict(name='canonical800-refused-half-view-111-successor-dtype%d'%dtype,
    native_dtype=dtype,factory=dict(native_dtype=dtype,shape=[1],raw_hex='0000'),
    original_request=dict(opcode=111,shape=[1],strides=[1],offset=0),
    mutation=dict(index=0,value=1.0,raw_word=0x3c00 if dtype==5 else 0x3f80)) for dtype in (5,6))
CASE_SHA256=hashlib.sha256((json.dumps(CASES,sort_keys=True,separators=(',',':'))+'\n').encode()).hexdigest()
LOCATOR='build/canonical933-f64-half-reference.json'
PACKET_CENSUS=dict(frames=94,owner_reads=81,mapping_reads=4)
ORIGINAL_PACKET_CENSUS=dict(frames=44,owner_reads=41,mapping_reads=4)
SUCCESS_CENSUS=dict(frames=28,owner_reads=22,mapping_reads=0)
ORIGINAL_SUCCESS_SLOT_CENSUS=dict(frames=3,owner_reads=2,mapping_reads=0)
