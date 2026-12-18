import hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
old=(R/'basis-custody.py').read_bytes()
assert len(old)==11188 and hashlib.sha256(old).hexdigest()=='b1c24bc2b1aab746191dbe685f9966c128e6a12ee843287b14db73bc13db91c8'
text=old.decode();edits=[]
def edit(before,after,count=1):
 global text
 assert before!=after and text.count(before)==count,(before,text.count(before),count)
 text=text.replace(before,after)
 edits.append(dict(before=before,after=after,count=count))
edit('every new ordinary public192 result byte','every complete ordinary cumsum224 result byte')
edit('/tmp/HeptaTorch-fma3395-public-protocol192-source-admission-v2','/tmp/HeptaTorch-public-cumsum224-metadata3607-source-H-v1/source-execution')
edit('/tmp/HeptaTorch-fma3395-public-protocol192-native-and-pure-v1','/tmp/HeptaTorch-public-cumsum224-metadata3607-native-H-v1')
edit('/tmp/HeptaTorch-fma3395-public-protocol192-source-v2/repository/tests/training_fma3395_public_protocol192_v1','/tmp/HeptaTorch-public-cumsum224-metadata3607-source-H-v1/repository/tests/public_float_cumsum_v2/native')
edit('cab1b88a6d058718d791e46c4b5ceabfc1f008b3323ffd091eeb5cb3322618f5','ade22732741aec99f7a64f1a82f9b2ed3e1c9b5e6fcbd430bafdd3ebf2b7e756')
edit('0e4a67dba2cbf163ac71139f55416422391246b6e2251418c3321308bfdcd2ad','b1fbc335bc28135e89211bf99328786d4a7cd0129de33cc85c225179f16d0eed')
edit('public192 custody: ','cumsum224 custody: ')
edit('PASS_PUBLIC_PROTOCOL192','PASS_PUBLIC_CUMSUM224',4)
edit("len(native['cases']) == 192","len(native['cases']) == 224")
edit('dict(bytes=12525568, sha256=NATIVE_SHA)','dict(bytes=13139968, sha256=NATIVE_SHA)')
edit('all 192 original frame counts','all 224 original frame counts')
edit('return dict(cases=192,','return dict(cases=224,')
edit('heptatorch.public192.complete-archive','heptatorch.public-cumsum224.complete-archive',2)
before="""    source = json.loads(files['source/source-result/report.json'])
"""
after="""    reference_raw = files['reference/cumsum-report.json']
    need(pin(reference_raw) == dict(bytes=664627, sha256='94ae9c4b69ff3856b15f715d8afcc340c3dfadc92daf248d74ce720357e81f2f'), 'complete unchanged fixed224 reference')
    need(len(json.loads(reference_raw)['rows']) == 224, 'entire original reference population')
    source = json.loads(files['source/source-result/report.json'])
"""
edit(before,after)
before="""    result = semantic(files)
    manifest = dict(schema='heptatorch.public-cumsum224.complete-archive.v1', files=rows,
                    external_historical_reference=dict(
                        reason='Already preserved full original sixteen-member archive; copied reference objects are fixed inputs, not new execution outputs.',
                        package_path='/tmp/HeptaTorch-I64-full35-complete-materialization-v2/materialized/candidate/validation/public-f64-logical192-reference/complete.tar.xz',
                        bytes=2185904, sha256='08d4487ff3e3134a8b02683cc11e91b7729d8fa97fe64ed74fd3e5aa51fbd905'),
                    qualification=result)
"""
after="""    reference_path = Path('/tmp/HeptaTorch-public-float-cumsum224-reference-v1/actual-provenance/cumsum-report.json')
    reference_raw, reference_record = read(reference_path)
    files['reference/cumsum-report.json'] = reference_raw
    rows.append(dict(member='reference/cumsum-report.json', **reference_record))
    result = semantic(files)
    manifest = dict(schema='heptatorch.public-cumsum224.complete-archive.v1', files=rows,
                    external_historical_reference=dict(
                        reason='The unchanged complete fixed224 reference is included byte-for-byte; its original11 and full17467/12567 custody were rechecked by source/native/pure admissions.',
                        package_path=str(reference_path), member='reference/cumsum-report.json',
                        bytes=664627, sha256='94ae9c4b69ff3856b15f715d8afcc340c3dfadc92daf248d74ce720357e81f2f'),
                    qualification=result)
"""
edit(before,after)
restored=text
for row in reversed(edits):
 assert restored.count(row['after'])==row['count'],row['after'][:150]
 restored=restored.replace(row['after'],row['before'])
assert restored.encode()==old
raw=text.encode();compile(raw,str(R/'custody.py'),'exec',dont_inherit=True,optimize=0)
with (R/'custody.py').open('xb') as f:f.write(raw)
proof=dict(schema='heptatorch.public-cumsum224.custody-whole-inverse.v1',status='PASS_COMPLETE_ORIGINAL_CUSTODY_INVERSE',original=dict(bytes=len(old),sha256=hashlib.sha256(old).hexdigest()),successor=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),edits=edits,whole_original_inverse=True,all_original_archive_member_modes_and_stable_reads_unchanged=True,all_original_frame_and_process_checks_unchanged=True,complete_fixed224_included=True,new_Torch=False,new_native=False)
with (R/'whole-inverse.json').open('x') as f:json.dump(proof,f,sort_keys=True,indent=2);f.write('\n')
print(json.dumps({k:v for k,v in proof.items() if k!='edits'},sort_keys=True))
