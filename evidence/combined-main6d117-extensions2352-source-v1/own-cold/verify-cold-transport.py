#!/usr/bin/env python3
"""Read only complete2352 original cold transport; never compile or execute ELF."""
import argparse,base64,hashlib,io,json,stat,tarfile
from pathlib import Path
PINS={
 'index':(14252,'0c1c08eb8da9a839677a68ebc0fd072bd5902999cc21fb27437ee9e1b46d9e6a'),
 'manifest':(98684,'b6d6c5c6518eacb97b9a2e92e037ace611adb6c4778a9e9238d0d4c5434b16c9'),
 'sdk':(60755,'8e936d42f977373d328bfd69155d69c4ab2981916710f94cc840b9da42e7e95b'),
}
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
  git=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def signature(s):
 return (s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
def read(path):
 st=path.lstat();assert stat.S_ISREG(st.st_mode) and st.st_nlink==1
 raw=path.read_bytes();assert len(raw)==st.st_size and signature(path.lstat())==signature(st)
 return raw
def exact(path,key):
 raw=read(path);assert (len(raw),hashlib.sha256(raw).hexdigest())==PINS[key]
 return json.loads(raw)
def quote(value):
 return json.dumps(value,ensure_ascii=False,separators=(',',':'))
def main():
 p=argparse.ArgumentParser()
 p.add_argument('--transport',type=Path,required=True)
 p.add_argument('--manifest',type=Path,required=True)
 p.add_argument('--sdk-carrier',type=Path,required=True)
 p.add_argument('--output',type=Path,required=True)
 a=p.parse_args()
 assert not a.output.exists()
 index=exact(a.transport/'index.json','index')
 manifest=exact(a.manifest,'manifest')
 sdk=exact(a.sdk_carrier,'sdk')
 assert len(index['parts'])==20 and len(sdk['entries'])==20
 texts={};decoded=[];offset=0
 for part in index['parts']:
  name=part['name'];assert Path(name).name==name and name not in texts
  raw=read(a.transport/name);got=pin(raw)
  assert all(got[k]==part['text'][k]for k in ('bytes','sha256','git'))
  text=raw.decode('ascii');binary=base64.b64decode(text,validate=True)
  assert pin(binary)==part['raw'] and part['offset']==offset
  texts[name]=text;decoded.append(binary);offset+=len(binary)
 archive=b''.join(decoded)
 assert all(pin(archive)[k]==index['archive'][k]for k in ('bytes','sha256','git'))
 assert len(archive)==5870928 and pin(archive)['sha256']=='42b63da2f65ae3adce0ce8239ed691ce5fc6e94140ffe5b39e94111844b31f5f'
 expected=manifest['members'];seen=[];total=0
 with tarfile.open(fileobj=io.BytesIO(archive),mode='r:xz')as tf:
  for m in tf:
   assert m.isreg() and m.name in expected and m.name not in seen
   row=expected[m.name];raw=tf.extractfile(m).read();got=pin(raw)
   assert got['bytes']==m.size==row['bytes'] and m.mode==row['mode']
   assert got['sha256']==row['sha256'] and got['git']==row['git_blob_sha1']
   seen.append(m.name);total+=len(raw)
 assert seen==sorted(expected) and len(seen)==222 and total==97189533
 sdk_seen=[];sdk_bytes=0
 for e in sdk['entries']:
  name=e['part'];assert name in texts and name not in sdk_seen
  body=texts[name];template=e['original_json_template']
  for r in e['replacements']:
   bp=pin(body.encode('ascii'))
   assert all(bp[k]==r['body'][k]for k in ('bytes','sha256','git'))
   assert template.count(r['literal'])==r['occurrences']
   if r['codec']=='json-string':replacement=quote(body)
   elif r['codec']=='json-string-of-json-string-plus-LF':replacement=quote(quote(body)+'\n')
   else:raise AssertionError('unknown complete SDK codec')
   template=template.replace(r['literal'],replacement)
  raw=template.encode()
  assert {k:pin(raw)[k]for k in ('bytes','sha256')}==e['complete_original_canonical_sdk']
  original=json.loads(raw)
  assert original['create_request']['content']==body==original['fetch_result']['structuredContent']['content']
  assert original['read']['original_result']['output']==quote(body)+'\n'
  assert original['create_result']['structuredContent']['sha']==pin(body.encode())['git']
  assert original['fetch_request']['blob_sha']==pin(body.encode())['git']
  sdk_seen.append(name);sdk_bytes+=len(raw)
 assert sorted(sdk_seen)==sorted(texts)
 result=dict(schema='heptatorch.combined2352.original-cold-full-transport-readback.v1',
  status='PASS_READ_ONLY_COMPLETE_ORIGINAL_BYTES',archive=pin(archive),parts=len(texts),
  original_members=len(seen),original_regular_bytes=total,
  complete_original_sdk_entries=len(sdk_seen),complete_original_sdk_canonical_bytes=sdk_bytes,
  full_original_members_and_modes_verified=True,all_actual_git_parts_bound=True,
  no_original_physical_metadata_reassigned_to_restored_files=True,
  compiler_executed=False,product_executed=False,torch_executed=False,
  numerical_qualification=False)
 raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
 a.output.parent.resolve(strict=True)
 with a.output.open('xb')as f:f.write(raw)
 assert read(a.output)==raw
 print(raw.decode(),end='')
if __name__=='__main__':main()
