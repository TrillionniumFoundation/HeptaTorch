"""Restore and check the exact unlaunched desktop480 request and five actual reports."""
from pathlib import Path,PurePosixPath
import argparse,base64,gzip,hashlib,io,json,tarfile,zlib
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def recover(out):
 index=json.loads((HERE/'archive-index.json').read_bytes());pieces=[];at=0
 for row in index['parts']:
  p=PurePosixPath(row['path']);assert not p.is_absolute() and '..'not in p.parts
  b=(HERE/p).read_bytes();assert pin(b)==row['encoded'];raw=base64.b64decode(b.strip(),validate=True);assert pin(raw)==row['decoded'] and row['offset']==at;at+=len(raw);pieces.append(raw)
 compressed=b''.join(pieces);assert pin(compressed)==index['gzip']
 z=zlib.decompressobj(31);raw=z.decompress(compressed)+z.flush();assert z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==index['tar']
 files={}
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as tf:
  members=tf.getmembers();assert [x.name for x in members]==[r['path']for r in index['records']]
  for m,r in zip(members,index['records']):
   p=PurePosixPath(m.name);assert m.isfile() and m.mode==420 and not p.is_absolute() and '..'not in p.parts
   b=tf.extractfile(m).read();assert pin(b)=={k:r[k]for k in('bytes','sha256')};files[m.name]=b
 old=files['original-request.json'];new=files['request/request.json'];proof=json.loads(files['request/request-inverse.json'])
 assert pin(old)==proof['basis'] and pin(new)==proof['derived'] and len(proof['edits'])==3
 current=old.decode()
 for e in proof['edits']:assert current.count(e['before'])==1;current=current.replace(e['before'],e['after'],1)
 assert current.encode()==new
 for e in reversed(proof['edits']):assert current.count(e['after'])==1;current=current.replace(e['after'],e['before'],1)
 assert current.encode()==old
 request=json.loads(new);assert request['host']=='desktop' and request['timeout_seconds']==1200 and request['executable']=='/usr/bin/python3' and request['cwd']=='/tmp'
 assert request['stdin'].encode()==files['request/stdin.json'] and request['args'][4].encode()==files['request/loader.py']
 assert len(json.loads(request['stdin'])['files'])==40
 assert not out.exists();out.mkdir(parents=True)
 for n,b in files.items():
  p=out/n;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb')as f:f.write(b)
  p.chmod(0o644);assert p.read_bytes()==b
 report=dict(status='PASS_COMPLETE_EXACT_REQUEST_ARCHIVE',records=len(files),gzip=index['gzip'],tar=index['tar'],whole_request_inverse_edits=3,source_files=40,full_physical_admission_pending=True,native_executed=False,reference_reexecuted=False)
 (out/'recovery.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
 return report
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(json.dumps(recover(a.output),sort_keys=True))
