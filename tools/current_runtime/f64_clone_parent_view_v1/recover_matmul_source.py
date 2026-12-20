"""Recover published M source bytes through complete E-stage archive and exact delta."""
from pathlib import Path
import hashlib,json,os,tarfile,ast
W=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-root-recovery-v1')
E=W/'f64-matmul-view-ad-v1'
O=Path('/run/heptatorch-root-source-recovery2-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:f.write(b)
    assert p.read_bytes()==b
def enc(d):return(json.dumps(d,indent=2,sort_keys=True)+'\n').encode()
def main():
    O.mkdir(exist_ok=False)
    arc=E/'source-archive-v1/complete-originals.tar.gz';ib=(E/'source-archive-v1/index.json').read_bytes()
    idx=json.loads(ib);raw=arc.read_bytes()
    assert pin(raw)==idx['archive']==dict(bytes=6378611,sha256='0aec0948018ff7146934a0effecb52277325a569c5107a6887b6b0b87829a975')
    expected={r['path']:r for r in idx['members']};seen=set()
    with tarfile.open(arc,'r:gz')as tar:
        for m in tar:
            assert m.isfile()and m.name in expected and m.name not in seen
            b=tar.extractfile(m).read();r=expected[m.name]
            assert pin(b)=={k:r[k]for k in('bytes','sha256')}and m.mode==r['mode']
            rel=Path(m.name);assert not rel.is_absolute()and '..'not in rel.parts
            target=O/'E-first'/rel;save(target,b);target.chmod(m.mode);seen.add(m.name)
    assert seen==set(expected)and len(seen)==54
    prior=O/'E-first/artifact-0';source=(prior/'runtime.hepta').read_bytes()
    full=(prior/'full-aggregate.hepta').read_bytes();old_source=source;old_full=full;rows=[]
    v1=json.loads((E/'delta-v1/source-change.json').read_bytes())
    v2=json.loads((E/'delta-v2/source-change.json').read_bytes())
    assert {r['function']for r in v1['edits']}=={r['function']for r in v2['edits']}
    a={r['function']:r for r in v1['edits']};b={r['function']:r for r in v2['edits']}
    for name in a:
        before=(E/'delta-v1'/a[name]['replacement_file']).read_bytes()
        after=(E/'delta-v2'/b[name]['replacement_file']).read_bytes()
        assert pin(before)==a[name]['replacement']and pin(after)==b[name]['replacement']
        assert source.count(before)==full.count(before)==1
        if before==after:continue
        source=source.replace(before,after,1);full=full.replace(before,after,1)
        old_file='inverses/'+name+'.old.hepta';new_file='inverses/'+name+'.new.hepta'
        save(O/'delta-to-M'/old_file,before);save(O/'delta-to-M'/new_file,after)
        rows.append(dict(function=name,original_file=old_file,replacement_file=new_file,original=pin(before),replacement=pin(after)))
    assert pin(source)==dict(bytes=11857640,sha256='717caa8457086f975c93eea2e76f7d6fd9c3adc47f0faab13320e4f79c44759b')
    assert pin(full)==dict(bytes=12998619,sha256='c0d503bee37beeaaf9db1256f003e257e63a66367b26863f2f94a57475deab52')
    save(O/'delta-to-M/source-change.json',enc(dict(schema='heptatorch.published-matmul-source-byte-recovery.v1',previous=pin(old_source),edits=rows,new_functions=[])))
    original=(E/'prepare.py').read_bytes();updated=original
    edits=[
        ('926250861e2ee4ec96d0abd0ec469e83229fd713c7d088dd06599d9ce015f4b8',pin(old_source)['sha256']),
        ('d1caba58814172741d56c96c827c67a840384fe3e3ce3e68a91db5b553c0f55e',pin(old_full)['sha256'])]
    for old,new in edits:
        assert updated.count(old.encode())==1;updated=updated.replace(old.encode(),new.encode(),1)
    inverse=updated
    for old,new in reversed(edits):
        assert inverse.count(new.encode())==1;inverse=inverse.replace(new.encode(),old.encode(),1)
    assert inverse==original;ast.parse(updated)
    save(O/'prepare-M-from-first.py',updated)
    result=dict(status='PASS_RESTORED_E_ARCHIVE_AND_EXACT_PUBLISHED_M_SOURCE',
                original_archive=pin(raw),original_members=54,source=pin(source),full_source=pin(full),
                recovered_from=pin(old_source),changed_functions=[r['function']for r in rows],
                preparation_derivation=dict(before=pin(original),after=pin(updated),replacements=edits,whole_inverse_exact=True),
                native_executed=False,physical_qualification_transferred=False)
    save(O/'recovery-report.json',enc(result));save(W/'f64-clone-parent-view-v1/source-recovery2.json',enc(result))
    print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()

