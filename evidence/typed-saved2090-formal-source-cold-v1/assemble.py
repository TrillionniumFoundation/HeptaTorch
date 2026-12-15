#!/usr/bin/env python3
"""Assemble exact saved SOURCE bytes; no cold, native or artifact download."""
import argparse,base64,hashlib,json,zlib
from pathlib import Path
PARTS=[{"bytes":2000000,"sha256":"d75972c78ee81822005d5e2ffa78099542c1514ea108c7e9c2b7801daa62cf39","git_blob_sha1":"b3acf17b43a4a9ba1dfb2069f0f560d1742baca5"},{"bytes":2000000,"sha256":"f17dd764a9ad1decdd17980130a90abd55365f01d027217e0e3ff68fe49bac0b","git_blob_sha1":"b234157ed217f6fa23eb3c6a8170446186d984af"},{"bytes":1899224,"sha256":"0d9378e6c813befa788807dba96f1241c7e6320def471a15829b02dad5c072d5","git_blob_sha1":"0217de009c474da0930ea99e910a13152ead3799"}]
CARRIER={'bytes':5899224,'sha256':'424dd37958de38805358e7d6255b42944ccac51080245f71680a070d2cde102f','git_blob_sha1':'e2996f50b48f96acd444ed2b4ccb59f11b6912ae'}
COMPRESSED={'bytes':4424418,'sha256':'b3ad70b887e182092d6219b020bfbc196b2ef179857c29c95c3dfc8f6f330964','git_blob_sha1':'c0442a3af61007e1e8320a829057136449b70a5a'}
RAW={'bytes':25325242,'sha256':'25b1771f05d256523b824ff8a95e33b74593449ead3abd0f31275fcaccd81fb0','git_blob_sha1':'6f1b54323300f49dc224505eebd6028a573b3731'}
def pin(b):
 return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha1':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--part',type=Path,action='append',required=True)
 p.add_argument('--output',type=Path,required=True)
 a=p.parse_args()
 assert __debug__ and len(a.part)==3
 chunks=[]
 for path,expected in zip(a.part,PARTS):
  b=path.read_bytes();assert pin(b)==expected;chunks.append(b)
 carrier=b''.join(chunks);assert pin(carrier)==CARRIER
 compressed=base64.b64decode(carrier,validate=True);assert pin(compressed)==COMPRESSED
 d=zlib.decompressobj()
 raw=d.decompress(compressed,RAW['bytes']+1)
 assert len(raw)==RAW['bytes'] and d.eof and not d.unconsumed_tail and not d.unused_data
 assert not d.flush() and pin(raw)==RAW
 c=json.loads(raw)
 assert c['schema']=='heptatorch.saved2090.complete-static-and-original-source.v1'
 assert len(c['complete_objects'])==84 and len(c['original_SOURCE_files'])==48
 for key,text in c['complete_objects'].items():assert pin(text.encode())['git_blob_sha1']==key
 assert not a.output.exists() and not a.output.is_symlink()
 a.output.mkdir()
 with (a.output/'complete-capsule.json').open('xb') as f:f.write(raw)
 assert (a.output/'complete-capsule.json').read_bytes()==raw
 result={'status':'PASS_COMPLETE_LOSSLESS_ASSEMBLY_ONLY','raw':RAW,'objects':84,'original_SOURCE_files':48,
 'restored_original_inode_claimed':False,'compiler_executed':False,'native_executed':False}
 with (a.output/'assembly-result.json').open('x') as f:json.dump(result,f,sort_keys=True,indent=2);f.write('\n')
 print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
