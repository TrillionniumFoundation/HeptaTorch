#!/usr/bin/env python3
"""Read the completed diagnostic archive without running its contents."""
import argparse,hashlib,json,lzma,stat,tarfile,time
from pathlib import Path
ARCHIVE=(25695276,'129e10c52092fbc4974712d44670c93bb3ca08e5859d4e514691c08f30320e54')
MANIFEST=(306049,'5d2ed82ad4986faf27751444eedfb09b5f999ae8f84779024b065d5e6c5ba980')
def digest(p):
 n=0;h=hashlib.sha256()
 with p.open('rb') as f:
  while True:
   x=f.read(1048576)
   if not x:break
   n+=len(x);h.update(x)
 return n,h.hexdigest()
def main():
 a=argparse.ArgumentParser();a.add_argument('--archive',type=Path,required=True);a.add_argument('--manifest',type=Path,required=True);a.add_argument('--output',type=Path,required=True);a=a.parse_args()
 started=time.monotonic()
 assert digest(a.archive)==ARCHIVE and digest(a.manifest)==MANIFEST
 m=json.loads(a.manifest.read_bytes());rows=m['files'];wanted={r['path']:r for r in rows}
 assert len(wanted)==len(rows)==670 and sum(x['bytes']for x in rows)==623942426
 assert m['counts']=={'files':670,'bytes':623942426,'steps':288,'frames':27779,'whole_Owner':59414}
 got=[];total=0
 with lzma.open(a.archive,'rb')as f:
  with tarfile.open(fileobj=f,mode='r|')as t:
   for member in t:
    assert member.name in wanted and member.name not in got and member.isfile()
    assert not member.name.startswith('/') and all(x not in ('','..','.')for x in member.name.split('/'))
    r=wanted[member.name];assert (member.size,member.mode)==(r['bytes'],r['mode'])
    assert r['nlink']==1 and member.uid==member.gid==0
    assert member.pax_headers['hepta.mtime_ns']==str(r['mtime_ns']) and member.pax_headers['hepta.ctime_ns']==str(r['ctime_ns'])
    stream=t.extractfile(member);h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(member.size).encode()+b'\0');n=0
    while True:
     b=stream.read(1048576)
     if not b:break
     h.update(b);g.update(b);n+=len(b)
    assert (n,h.hexdigest(),g.hexdigest())==(r['bytes'],r['sha256'],r['git_blob_sha1'])
    got.append(member.name);total+=n
 assert got==[r['path']for r in rows] and total==623942426
 assert digest(a.archive)==ARCHIVE and digest(a.manifest)==MANIFEST
 report={'schema':'heptatorch.public-state-migration.full-archive-readback.v3','status':'PASS_COMPLETE_ARCHIVED_BYTES','files':len(got),'bytes':total,'archive':{'bytes':ARCHIVE[0],'sha256':ARCHIVE[1]},'manifest':{'bytes':MANIFEST[0],'sha256':MANIFEST[1]},'complete_member_set_and_mode':True,'exact_original_ns_retained_in_manifest':True,'extracted_inode_identity_claimed':False,'contents_executed':False,'elapsed_seconds':time.monotonic()-started}
 raw=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode()
 with a.output.open('xb')as f:f.write(raw)
 print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
