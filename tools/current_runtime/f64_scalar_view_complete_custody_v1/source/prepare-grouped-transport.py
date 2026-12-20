"""Prepare bounded Git text groups from immutable complete CAS transport parts."""
import base64,hashlib,json,os,stat,sys
from pathlib import Path
ROOT=Path('/var/tmp/HeptaTorch-compatibility-cas-git-transport-v1')
def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(x):return(json.dumps(x,indent=2,sort_keys=True)+'\n').encode()
def pin(p):
 s=p.stat();assert stat.S_ISREG(s.st_mode)and not p.is_symlink()
 b=p.read_bytes();t=p.stat();fields=lambda z:[z.st_dev,z.st_ino,z.st_mode,z.st_nlink,z.st_size,z.st_mtime_ns,z.st_ctime_ns]
 assert fields(s)==fields(t)
 return dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(s.st_mode),physical=fields(s)),b
def main():
 specs=[
 ('scalar',Path('/var/tmp/HeptaTorch-compatibility-scalar-reduction-view-ad-v1/archive-successor-v4-cas-v1'),'90b9450aa19554e5ff9df5aa68387fc928664a76aa71c9d543eba7d13a317095'),
 ('retained',Path('/var/tmp/HeptaTorch-retained-gradient-layout-compat-v1/archive-cas-v1'),'3234584927ab44874aee5cc9943fa5e28472da722fe364b0ebae78e61b9ff1c8')]
 summaries=[]
 for role,source,digest in specs:
  out=ROOT/role;out.mkdir()
  ap,archive=pin(source/'complete-originals.cas.tar.xz');assert ap['sha256']==digest
  mp,mraw=pin(source/'transport/manifest.json');manifest=json.loads(mraw)
  ip,iraw=pin(source/'complete-originals-index.json');assert manifest['archive']==ap and manifest['index']==ip
  rp,rraw=pin(source/'report.json');report=json.loads(rraw);assert report['archive']==ap and report['index']==ip
  rows=[];shards=[];originals={};reconstructed=hashlib.sha256();decoded_bytes=0
  for begin in range(0,len(manifest['parts']),8):
   selected=manifest['parts'][begin:begin+8];chunks=[];parts=[]
   for r in selected:
    p=source/'transport'/r['path'];actual,b=pin(p);assert actual['bytes']==r['bytes']and actual['sha256']==r['sha256']
    assert b.endswith(b'\n');plain=base64.b64decode(b[:-1],validate=True);assert base64.b64encode(plain)+b'\n'==b
    assert len(plain)==r['decoded_bytes']and sha(plain)==r['decoded_sha256']
    reconstructed.update(plain);decoded_bytes+=len(plain);chunks.append(b)
    parts.append(dict(path=str(p),bytes=len(b),sha256=sha(b),version=':'.join(str(actual['physical'][i])for i in [0,1,4,5,6]),decoded_bytes=len(plain),decoded_sha256=sha(plain)))
    originals[str(p)]=actual
   body=b''.join(chunks);number=len(rows);rows.append(dict(path='payload/group-%04d.b64lines'%number,index=number,bytes=len(body),sha256=sha(body),git_blob=hashlib.sha1(('blob '+str(len(body))+'\0').encode()+body).hexdigest(),mode='100644',parts=parts))
  assert reconstructed.hexdigest()==digest and decoded_bytes==ap['bytes']
  for begin in range(0,len(rows),16):
   name='groups-%03d.json'%len(shards);data=encoded(rows[begin:begin+16]);assert len(data)<=65536
   (out/name).write_bytes(data);shards.append(dict(path=name,bytes=len(data),sha256=sha(data),groups=len(rows[begin:begin+16])))
  for name,actual in originals.items():assert pin(Path(name))[0]==actual
  assert pin(source/'complete-originals.cas.tar.xz')[0]==ap and pin(source/'complete-originals-index.json')[0]==ip
  master=dict(schema='heptatorch.complete-cas.group-transport.v1',role=role,archive=ap,index=ip,original_transport_manifest=mp,sealer_report=report,groups=len(rows),parts=len(manifest['parts']),shards=shards,all_source_inputs_physically_unchanged=True)
  data=encoded(master);(out/'manifest.json').write_bytes(data)
  summaries.append(dict(role=role,root=str(out),groups=len(rows),parts=len(manifest['parts']),manifest_bytes=len(data),manifest_sha256=sha(data)))
 (ROOT/'report.json').write_bytes(encoded(dict(status='PASS_ALL_CAS_TEXT_GROUPS',items=summaries)))
 print(json.dumps(summaries,sort_keys=True))
if __name__=='__main__':main()
