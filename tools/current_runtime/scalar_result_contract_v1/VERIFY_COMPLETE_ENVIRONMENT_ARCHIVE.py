#!/usr/bin/env python3
"""Reassemble the exact fixed-version H archive and read every member."""
import base64,hashlib,json,stat,zipfile
from pathlib import Path,PurePosixPath

ROOT=Path('/tmp/scalar-result-fixed-reference-location-v1')
SOURCE_BYTES=2798542
SOURCE_SHA='13916d2e175d23a791a7275f366ceb978d9eb4210b0edd187db5a604d3e46c28'
VERSION='66306:95030676:2798542:1798719318857528794:1798719318857528794'
def need(c,m):
 if not c:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def main():
 pages=[];groups=[]
 for i in range(6):
  p=ROOT/'r46-environment-pages'/('group_%03d.json'%i);raw=p.read_bytes();v=json.loads(raw)
  need(v['source']['sha256']==SOURCE_SHA and v['source']['version']==VERSION and v['source']['size']==SOURCE_BYTES,'complete source identity')
  groups.append({'path':str(p),**pin(raw)})
  for p in v['pages']:
   if 'content' in p:
    need(not p.get('isError',False) and len(p['content'])==1 and p['content'][0]['type']=='text','ordinary tool content');p=json.loads(p['content'][0]['text'])
   pages.append(p)
 need(len(pages)==43,'all43 original pages');data=bytearray()
 for i,p in enumerate(pages):
  need(p['version']==VERSION and p['size']==SOURCE_BYTES and p['offset']==len(data),'continuous fixed physical version')
  b=base64.b64decode(p['data_base64'],validate=True);need(hashlib.sha256(b).hexdigest()==p['chunk_sha256'],'whole page SHA256')
  need(len(b)==min(65536,SOURCE_BYTES-len(data)),'exact remaining page bytes');data.extend(b)
  need(p['next_offset']==len(data) and p['eof']==(len(data)==SOURCE_BYTES),'exact offset and EOF')
 need(pin(data)=={'bytes':SOURCE_BYTES,'sha256':SOURCE_SHA},'whole archive SHA256')
 archive=ROOT/'R46_ENVIRONMENT_COMPLETE.zip';need(not archive.exists(),'fresh archive output');archive.write_bytes(data)
 out=ROOT/'r46-environment-complete';out.mkdir();members=[];total=0
 with zipfile.ZipFile(archive) as z:
  infos=z.infolist();need(len(infos)==13 and len({x.filename for x in infos})==13,'all13 unique archive members')
  for x in infos:
   p=PurePosixPath(x.filename);need(not p.is_absolute() and '..' not in p.parts and str(p)==x.filename and not x.is_dir() and not stat.S_ISLNK(x.external_attr>>16),'ordinary canonical archive member')
   total+=x.file_size;need(total<=17*1024**2,'bounded full decoded archive')
   b=z.read(x);need(len(b)==x.file_size,'full member CRC and length')
   target=out.joinpath(*p.parts);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
   members.append({'path':x.filename,'crc32':'%08x'%x.CRC,'compressed_bytes':x.compress_size,**pin(b),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()})
 need(total==16096523,'whole decoded bytes')
 report={'schema':'heptatorch.scalar-result.complete-environment-archive-readback.v1','status':'PASS_COMPLETE_ORIGINAL_ARCHIVE_REASSEMBLY','source':{'bytes':SOURCE_BYTES,'sha256':SOURCE_SHA,'physical_version':VERSION},'groups':groups,'pages':len(pages),'members':members,'total_decoded_bytes':total,'every_member_CRC_and_SHA256_read':True,'Torch_executed':False,'runtime_qualified':False}
 (ROOT/'R46_ENVIRONMENT_ARCHIVE_READBACK.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
 print(json.dumps({'status':report['status'],'pages':len(pages),'members':len(members),'total_decoded_bytes':total,'archive':pin(data)}))
if __name__=='__main__':main()
