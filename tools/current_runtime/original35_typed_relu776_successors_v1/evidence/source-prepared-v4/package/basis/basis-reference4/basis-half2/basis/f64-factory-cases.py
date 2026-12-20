"""The complete unchanged original public97 request, with one new supported outcome."""
import hashlib,json
CASE=dict(name="original35-f64-requires-grad-factory-97",native_dtype=4,
 factory=dict(native_dtype=4,shape=[2],requires_grad=True,raw_hex="000000000000f03f0000000000000080"),
 original_request=dict(opcode=97,rank=1,requires_grad=1,shape=[2],reserved=[0,0,0],raw_offset=160,raw_bytes=16),
 original_expected_status=5)
CASES=(CASE,)
CASE_SHA256=hashlib.sha256((json.dumps(CASES,sort_keys=True,separators=(",",":"))+"\n").encode()).hexdigest()
LOCATOR="build/original35-f64-grad-factory-reference1.json"
ORIGINAL_SLOT_CENSUS=dict(frames=1,owner_reads=2,mapping_reads=0)
SUCCESS_CENSUS=dict(frames=9,owner_reads=8,mapping_reads=0)
PREVIOUS_PACKET_CENSUS=dict(frames=94,owner_reads=81,mapping_reads=4)
PACKET_CENSUS={key:PREVIOUS_PACKET_CENSUS[key]-ORIGINAL_SLOT_CENSUS[key]+SUCCESS_CENSUS[key] for key in PREVIOUS_PACKET_CENSUS}
