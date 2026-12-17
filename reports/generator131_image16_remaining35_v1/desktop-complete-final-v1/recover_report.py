"""Reassemble the exact complete original35 final report from immutable H chunks."""
import gzip,hashlib,json,os
from pathlib import Path
ROOT=Path('/dev/shm/heptatorch-generator35-report-recovery-c10d-v3')
def pin(p):
    h=hashlib.sha256();n=0
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b);n+=len(b)
    return {'bytes':n,'sha256':h.hexdigest()}
gz=ROOT/'original35-complete-final-report.json.gz'
with gz.open('xb') as out:
    total=0
    for p in sorted((ROOT/'chunks').glob('*.bin')):
        assert int(p.stem)==total
        b=p.read_bytes();out.write(b);total+=len(b)
    out.flush();os.fsync(out.fileno())
assert pin(gz)=={'bytes':2298613,'sha256':'ef3876b6c7e8285c241594fc9272bd74fc3967e0f96c403ffe026802c63f259e'}
raw=ROOT/'original35-complete-final-report.json'
with gzip.open(gz,'rb') as src,raw.open('xb') as dst:
    for b in iter(lambda:src.read(1<<20),b''):dst.write(b)
    dst.flush();os.fsync(dst.fileno())
assert pin(raw)=={'bytes':31289919,'sha256':'021f2cfa9807a70f30ef66ec32dc3ea350afce80a99569a05f16ceb81c8f103c'}
def unique_pairs(pairs):
    out={}
    for k,v in pairs:
        assert k not in out
        out[k]=v
    return out
def no_constant(value):raise ValueError(value)
with raw.open() as f:r=json.load(f,object_pairs_hook=unique_pairs,parse_constant=no_constant)
assert r['status']=='PASS_ALL_ORIGINAL35_AND_BOTH_COMPLETE_PURE_READERS'
assert type(r['cases']) is int and r['cases']==35 and type(r['frames']) is int and r['frames']==4012
assert r['error'] is None and r['all_inputs_unchanged'] is True
assert r['native_executed'] is True and r['Torch_executed'] is True
assert r['complete_private_before_after_equal'] is True
assert r['full_original131_qualified'] is False and r['full_pytorch_rewrite_complete'] is False
assert r['complete_cold_build_qualified'] is False and r['historical_qualification_transferred'] is False
assert set(r['groups'])=={'oracle24','native11'}
assert sum(g['cases'] for g in r['groups'].values())==35
assert sum(g['frames'] for g in r['groups'].values())==4012
assert all(type(g['cases']) is int and type(g['frames']) is int and
           type(g['complete_Owner_endpoints']) is int and g['complete_Owner_endpoints']==2*g['frames']
           for g in r['groups'].values())
assert r['groups']['oracle24']['cases']==24 and r['groups']['native11']['cases']==11
assert len(r['processes'])==4
for p in r['processes']:
    assert type(p['exit_code']) is int and p['exit_code']==0 and p['started'] is True
    assert p['stdout_EOF'] is True and p['stderr_EOF'] is True and p['stderr_bytes']==0
    assert p['forced_cleanup'] is False and p['cleanup_errors']==[]
    assert p['running_descendants_after_cleanup']==[]
pe=r['private_environment']
assert pe['complete_private_files']==17467 and pe['complete_official_members']==12567
assert pe['old_qualification_transferred'] is False
wanted={
'oracle24':{'worker':{'bytes':44408737,'sha256':'e63536f929074d6c802f199a4130d86c40df90d2cd9a6f71b84791d6ac32dd79'},
            'pure':{'bytes':15290337,'sha256':'ae423474a442fdf7ac891e012dd2ffc9aa7bc303f31d2555864478d0b1d1f577'}},
'native11':{'worker':{'bytes':35585768,'sha256':'486fd814ba2236160d9e949a1cb8528998c2789c7aa8910d8a247cdc0b6fb6e8'},
            'pure':{'bytes':11502175,'sha256':'2669b1f5bcb6207f9cb22cba720110c34d42c3ddd9f24d94dba97e6c8cc130ce'}}}
for g,kinds in wanted.items():
    for k,p in kinds.items():assert r['groups'][g][k]==p
result={'schema':'heptatorch.generator35.complete-final-report-recovery.v1',
 'status':'PASS_COMPLETE_FINAL_REPORT_GZIP_CRC_EOF_SHA_AND_FULL_JSON',
 'compressed':pin(gz),'original':pin(raw),'complete_json_fields':sorted(r),
 'cases':r['cases'],'frames':r['frames'],'complete_Owner_endpoints':r['complete_Owner_endpoints'],
 'groups':r['groups'],'private_environment':pe,'new_link_binding_fields':sorted(r['new_link_binding']),
 'processes':r['processes'],'physical_inputs_in_report':len(r['inputs']),
 'full_raw_originals_zip_is_still_on_desktop':True,'native_or_Torch_restarted':False,
 'full_original131_qualified':False,'full_pytorch_rewrite_complete':False}
(ROOT/'readback.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ('status','compressed','original','cases','frames','complete_Owner_endpoints','groups','physical_inputs_in_report','new_link_binding_fields')},sort_keys=True))

