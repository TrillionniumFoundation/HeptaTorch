"""Assemble the frozen complete capsule with larger lossless Git transport pieces."""
import base64
import hashlib
import json
import stat
from pathlib import Path

D=Path('/workspace/HeptaTorch-load-state-dict-native-v1')
P=Path('/HeptaTorch-loadstate-publication-v1')
C=P/'capsule-v2'
O=P/'repository-v3/tools/current_runtime/load_state_dict_v1'
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def physical(path):return {key:getattr(path.lstat(),key)for key in FIELDS}
def enc(value):return (json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
def put(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:assert out.write(raw)==len(raw)
    path.chmod(0o644);assert path.read_bytes()==raw

O.mkdir(parents=True,exist_ok=False)
for name in ['verify.py','verify_cold_records.py','README.md']:
    put(O/name,(D/'public-source'/name).read_bytes())
put(O/'PYTORCH_LICENSE',Path('/workspace/HeptaTorch-load-state-dict-audit-v1/upstream/LICENSE').read_bytes())
for name in ['seal_public_cas.py','seal_public_cas_fast.py','seal-v2-derivation.json','roots.json','roots-v2.json','assemble_public.py','assemble_public_v2.py','verify_pre_ascii_index.py']:
    put(O/'publication-source'/name,(D/'public-source'/name).read_bytes())
put(O/'originals.json.gz.b64',base64.b64encode((C/'originals.json.gz').read_bytes())+b'\n')
put(O/'seal-report.json',(C/'seal-report.json').read_bytes())
old=json.loads((C/'archive.json').read_bytes());raw=(C/'complete-originals.tar.xz').read_bytes()
assert pin(raw)==old['archive'];parts=[]
for ordinal,offset in enumerate(range(0,len(raw),135000)):
    binary=raw[offset:offset+135000];text=base64.b64encode(binary)+b'\n';name=f'parts/{ordinal:04d}.b64'
    put(O/name,text)
    parts.append({'path':name,**pin(text),'decoded_bytes':len(binary),'decoded_sha256':pin(binary)['sha256'],
                  'git_oid':hashlib.sha1(b'blob '+str(len(text)).encode()+b'\0'+text).hexdigest(),'mode':'100644'})
for ordinal,row in enumerate(old['parts']):
    source=C/row['path'];before=physical(source);text=source.read_bytes()
    assert pin(text)=={key:row[key]for key in ['bytes','sha256']}
    assert text==base64.b64encode(raw[ordinal*45000:(ordinal+1)*45000])+b'\n'
    assert physical(source)==before
put(O/'publication-source/original-transport-table.json',(C/'archive.json').read_bytes())
new=dict(old);new['parts']=parts
new['index']={'path':'originals.json.gz.b64',**pin((O/'originals.json.gz.b64').read_bytes()),
              'encoding':'base64','decoded':pin((C/'originals.json.gz').read_bytes())}
new['transport_derivation']={'old_table':'publication-source/original-transport-table.json','old_parts':len(old['parts']),
    'new_parts':len(parts),'same_complete_archive_bytes':True,'original_parts_full_byte_and_physical_readback':True,'decoded_chunk_bytes':135000}
put(O/'archive.json',enc(new))
for group in ['before','after','added']:
    for source in (D/'generated-v2'/group).glob('*.hepta'):put(O/'delta'/group/source.name,source.read_bytes())
for kind in ['before','after']:
    for source in (D/'client-v1'/kind).glob('*.py'):put(O/'python-delta'/kind/source.name,source.read_bytes())
for name in ['generate_hia.py','materialize.py']:put(O/'source'/name,(D/'source-v2'/name).read_bytes())
put(O/'source/request.json',(D/'generated-v2/request.json').read_bytes())
for name in ['tensor_state_copy.py','module_load_state_dict.py','incompatible_keys.py','materialize_client.py']:
    put(O/'source'/name,(D/'source'/name).read_bytes())
put(O/'source/python-inverse.json',(D/'client-v1/report.json').read_bytes())
for source in sorted((D/'public-development/seal-control-v2').glob('*')):
    if source.is_file():put(O/'publication-source/seal-control-v2'/source.name,source.read_bytes())
# The earlier assembly compared whole stat_result values, inadvertently counting
# read atime, and stopped. Its completed files are exact subsets of this packet.
# Preserve a complete per-file recovery recipe and the actual failure text.
old_root=P/'repository/tools/current_runtime/load_state_dict_v1';partial=[]
for source in sorted(old_root.rglob('*')):
    if not source.is_file():continue
    rel=source.relative_to(old_root);before=physical(source);data=source.read_bytes()
    if (O/rel).is_file() and data==(O/rel).read_bytes():
        recovery=rel.as_posix();decode=False
    else:
        recovery='publication-source/partial-files/'+rel.as_posix()+'.b64';decode=True
        put(O/recovery,base64.b64encode(data)+b'\n')
    assert physical(source)==before
    partial.append({'source':str(source),'relative_path':rel.as_posix(),**pin(data),
                    'mode':stat.S_IMODE(before['st_mode']),'physical':before,'recovery_file':recovery,'base64_decode':decode})
put(O/'publication-source/assembly-first-atime-failure.json',enc({
    'actual_exit_code':1,'stderr':'Traceback (most recent call last):\n  File "<stdin>", line 19, in <module>\nAssertionError\n',
    'failed_expression':'assert source.stat()==before','corrected_comparison':'fixed seven physical fields, excluding read atime',
    'complete_partial_files':partial,'all_partial_bytes_match_recovery_file':True,
    'native_Torch_compiler_executed':False}))
rows=[]
for path in sorted(O.rglob('*')):
    if path.is_file():
        data=path.read_bytes();rows.append({'path':path.relative_to(O).as_posix(),**pin(data),
            'git_oid':hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest(),'mode':'100644'})
put(O/'files.json',enc({'schema':'heptatorch.loadstate.public-files.v1','files':rows}))
print(json.dumps({'root':str(O),'parts':len(parts),'files':len(rows)+1,
                  'bytes':sum(x['bytes']for x in rows)+(O/'files.json').stat().st_size},sort_keys=True))
