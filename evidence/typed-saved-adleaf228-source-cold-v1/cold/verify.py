#!/usr/bin/env python3
"""Read every immutable carrier and every original cold archive member."""
import argparse,base64,hashlib,io,json,lzma,pathlib,tarfile
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def need(v,m):
 if not v:raise AssertionError(m)
def main():
 p=argparse.ArgumentParser();p.add_argument('--input',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args()
 x=json.loads((a.input/'index.json').read_text());out=bytearray();receipts=[]
 for r in x['parts']:
  t=(a.input/r['name']).read_bytes();need(pin(t)==r['text'],'complete carrier identity');b=base64.b64decode(t,validate=True);need(pin(b)==r['binary'],'complete decoded part identity');need(len(out)==r['offset'],'contiguous original binary offsets');out.extend(b);receipts.append(dict(name=r['name'],text=pin(t),binary=pin(b)))
 need(pin(out)==x['archive'],'whole original XZ identity')
 d=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=268435456);raw=d.decompress(out,max_length=268435457)
 need(len(raw)<=268435456 and d.eof and not d.unused_data,'bounded complete single XZ stream')
 m=json.loads(x['original_texts']['own-cold-complete-manifest.json']['text']);seen={};total=0
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:') as tf:
  for member in tf:
   n=member.name;q=pathlib.PurePosixPath(n);need(member.isfile() and not q.is_absolute() and '..' not in q.parts and n not in seen and n in m['members'],'exact regular member set')
   body=tf.extractfile(member).read();r=m['members'][n];actual=pin(body);need(actual==dict(bytes=r['bytes'],sha256=r['sha256'],git=r['git_blob_sha1']) and member.mode==r['mode'],'every complete original member bytes and mode');seen[n]=dict(identity=actual,mode=member.mode);total+=len(body)
   if n in x['original_texts']:need(body==x['original_texts'][n]['text'].encode(),'original standalone text equals archive member')
 need(set(seen)==set(m['members']) and len(seen)==m['files']==186 and total==m['bytes']==66016279,'whole census')
 for n,r in x['original_texts'].items():need(pin(r['text'].encode())==r['identity'],'complete original text identity')
 result=dict(schema='saved-adleaf228-cold-transport-readback-v1',status='PASS_READ_ONLY_COMPLETE_ORIGINAL_COLD',archive=pin(out),carriers=receipts,files=len(seen),bytes=total,members=seen,source=x['source'],native_semantics_executed=False,restored_physical_metadata_claimed=False)
 with a.output.open('x')as f:json.dump(result,f,sort_keys=True,indent=2);f.write('\n')
 print(json.dumps(dict(status=result['status'],files=len(seen),bytes=total,output=str(a.output))))
if __name__=='__main__':main()
