#!/usr/bin/env python3
"""Restore exact recorded diagnostic build bytes without starting a native process."""
import argparse,base64,hashlib,json,resource,struct,zlib
from pathlib import Path,PurePosixPath
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--bundle',type=Path,required=True);a.add_argument('--output',type=Path,required=True);q=a.parse_args()
 resource.setrlimit(resource.RLIMIT_AS,(512<<20,512<<20));need(not q.output.exists(),'fresh restored output')
 original=(q.bundle/'MANIFEST.json').read_bytes();m=json.loads(original)
 need(m['schema']=='heptatorch.owner-journal.word-copy.complete-build-custody.v1'and 1<=len(m['parts'])<=32 and m['container']['bytes']<=64<<20 and m['packed']['bytes']<=16<<20,'bounded complete manifest')
 chunks=[];offset=0
 for i,row in enumerate(m['parts']):
  need(row['name']=='PART%03d.json'%i,'exact ordered part name');r=(q.bundle/row['name']).read_bytes()
  need(pin(r)=={k:row[k]for k in('bytes','sha256')}and git(r)==row['git_blob_sha1'],'whole Git-bound part');e=json.loads(r);b=base64.b64decode(e['data_base64'],validate=True)
  need(e['index']==i and e['offset']==offset and pin(b)==row['decoded']and pin(b)=={k:e[k]for k in('bytes','sha256')}and len(b)<=524288,'decoded part identity');chunks.append(b);offset+=len(b)
 packed=b''.join(chunks);need(pin(packed)==m['packed'],'entire compressed payload')
 d=zlib.decompressobj();body=d.decompress(packed,m['container']['bytes']+1)
 need(len(body)==m['container']['bytes']and not d.unconsumed_tail and not d.unused_data and d.eof and d.flush()==b'' and pin(body)==m['container'],'single bounded zlib and exact EOF')
 need(body[:8]==b'HTBULK01','container signature');count=struct.unpack_from('<Q',body,8)[0];need(count==m['unique_count']and count<=16,'all unique records')
 at=16;objects={};previous=''
 for i in range(count):
  need(at+40<=len(body),'full record header');size=struct.unpack_from('<Q',body,at)[0];sha=body[at+8:at+40].hex();at+=40
  need(sha>previous and size<=len(body)-at,'ordered complete record');data=body[at:at+size];at+=size;need(pin(data)=={'bytes':size,'sha256':sha},'entire content');objects[sha]=data;previous=sha
 need(at==len(body),'complete container EOF');names=set();used=set();total=0
 for row in m['members']:
  name=row['name'];path=PurePosixPath(name);need(not path.is_absolute()and str(path)==name and '..'not in path.parts and name not in names,'safe unique original name')
  names.add(name);data=objects[row['sha256']];used.add(row['sha256']);need(pin(data)=={k:row[k]for k in('bytes','sha256')}and git(data)==row['git_blob_sha1'],'every complete original member');total+=len(data)
 need(len(names)==m['members_count']and total==m['member_bytes']and used==set(objects),'full original population and aliases')
 q.output.mkdir()
 for row in m['members']:
  p=q.output/row['name'];p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb')as f:f.write(objects[row['sha256']])
  need(pin(p.read_bytes())=={k:row[k]for k in('bytes','sha256')},'complete restored readback')
 (q.output/'native-build/heptatorch').chmod(0o500)
 report={'schema':'heptatorch.owner-journal.word-copy.original-build-restoration.v1','status':'PASS_ALL_ORIGINAL_BYTES_RESTORED','manifest':pin(original),'members':len(names),'member_bytes':total,'unique':count,'parts':len(chunks),'container':pin(body),'packed':pin(packed),'new_native_execution':False}
 with(q.output/'RESTORATION_REPORT.json').open('xb')as f:f.write(enc(report))
 print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
