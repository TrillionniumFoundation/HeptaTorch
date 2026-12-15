from pathlib import Path,PurePosixPath
import hashlib,json,tarfile,zipfile,decimal,os
r=Path('/dev/shm/heptatorch_runtime_saved36_reference_49490207168_v1')
p=r/'artifact.zip';out=r/'original-regular';out.mkdir()
raw=p.read_bytes();assert len(raw)==3056862 and hashlib.sha256(raw).hexdigest()=='ca468ad8ddb64b40c9cdb26d0f425a73ce3e8b7e7cf8cab7d83ea66947c0eadb'
class Reader:
 def __init__(self,stream):self.s=stream;self.h=hashlib.sha256();self.n=0
 def read(self,n=-1):
  x=self.s.read(n);self.h.update(x);self.n+=len(x);return x
with zipfile.ZipFile(p)as z:
 assert len(z.infolist())==3 and {i.filename for i in z.infolist()}=={'manifest.json','SHA256SUMS','native-evidence.tar'}
 mr=z.read('manifest.json');m=json.loads(mr);sr=z.read('SHA256SUMS')
 assert sr==(m['archive']['sha256']+'  native-evidence.tar\n'+hashlib.sha256(mr).hexdigest()+'  manifest.json\n').encode()
 (r/'original-manifest.json').write_bytes(mr);(r/'original-SHA256SUMS').write_bytes(sr)
 rows={x['path']:x for x in m['members']};assert len(rows)==len(m['members'])
 names=[];regular={};links={}
 with z.open('native-evidence.tar')as st:
  dr=Reader(st)
  with tarfile.open(fileobj=dr,mode='r|')as tf:
   for member in tf:
    q=PurePosixPath(member.name);assert not q.is_absolute()and '..'not in q.parts and str(q)==member.name
    row=rows[member.name];names.append(member.name)
    assert member.mode==int(row['mode'],8)and member.uid==row['uid']and member.gid==row['gid']
    ns=int(decimal.Decimal(member.pax_headers.get('mtime',str(member.mtime)))*1000000000);assert ns==row['mtime_ns']
    if member.isreg():
     assert row['kind']=='file'and member.size==row['size']
     stream=tf.extractfile(member);h=hashlib.sha256();n=0
     target=out/member.name;target.parent.mkdir(parents=True,exist_ok=True)
     with target.open('xb')as f:
      for chunk in iter(lambda:stream.read(1048576),b''):h.update(chunk);n+=len(chunk);f.write(chunk)
     assert n==member.size and h.hexdigest()==row['sha256']
     regular[member.name]=dict(bytes=n,sha256=h.hexdigest(),path=str(target))
    elif member.isdir():assert row['kind']=='directory'
    elif member.issym():
     assert row['kind']=='symlink'and member.linkname==row['target']and hashlib.sha256(member.linkname.encode()).hexdigest()==row['target_sha256']
     links[member.name]=dict(target=member.linkname,target_sha256=row['target_sha256'],created=False,followed=False)
    elif member.islnk():
     assert row['kind']=='file'and member.linkname==row['hardlink_to']and rows[member.linkname]['sha256']==row['sha256']
     links[member.name]=dict(hardlink_to=member.linkname,created=False,followed=False)
    else:raise AssertionError('special member')
  for _ in iter(lambda:dr.read(1048576),b''):pass
  assert dr.n==m['archive']['size']and dr.h.hexdigest()==m['archive']['sha256']
 assert names==[x['path']for x in m['members']]
result=dict(status='PASS_WHOLE_ORIGINAL_REFERENCE36_COMPACT_TRANSPORT',
 zip_bytes=len(raw),zip_sha256=hashlib.sha256(raw).hexdigest(),tar_bytes=dr.n,tar_sha256=dr.h.hexdigest(),
 members=len(names),regular_files=len(regular),regular_bytes=sum(v['bytes']for v in regular.values()),regular=regular,
 links_only_metadata=links,historical_physical_identity_not_recreated=True,full_installed_bodies_not_in_compact=True)
(r/'transport-result.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items()if k not in ('regular','links_only_metadata')},sort_keys=True))

