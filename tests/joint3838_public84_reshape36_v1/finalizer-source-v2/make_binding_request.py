#!/usr/bin/env python3
"""Create the one bounded-stdin H request; never launch it."""
from pathlib import Path
import argparse,base64,hashlib,json,zlib
BUNDLE=dict(bytes=1372790,sha256='be0eee96b8e69b0bfdb5dd6796b6654e31e3e5aa625de80b9bfb29be47bee1db')
GZIP=dict(bytes=342952,sha256='b0d09efa035d00b696bbc17590a58f4e7c90568ba8cddcae47436205eca92853')
BOOTSTRAP="""import base64,hashlib,json,os,sys,zlib
from pathlib import Path
size=int(sys.argv[1]);raw=sys.stdin.buffer.read(size+1);assert len(raw)==size and hashlib.sha256(raw).hexdigest()==sys.argv[2]
v=json.loads(raw);assert set(v)=={'stage_root','stage','bundle_gzip','bundle','arguments'}
root=Path(v['stage_root']);assert root.is_absolute()and'..'not in root.parts
loader=root/'loader';loader.mkdir(parents=True,exist_ok=False)
def put(name,b,want):
 assert len(b)==want['bytes']and hashlib.sha256(b).hexdigest()==want['sha256']
 p=loader/name
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);assert p.read_bytes()==b
 return p
stage=put('stage.py',base64.b64decode(v['stage']['base64'],validate=True),v['stage'])
gz=base64.b64decode(v['bundle_gzip']['base64'],validate=True);put('source-bundle.json.gz',gz,v['bundle_gzip'])
d=zlib.decompressobj(31);body=d.decompress(gz,v['bundle']['bytes']+1);body+=d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail
bundle=put('source-bundle.json',body,v['bundle']);args=v['arguments']
assert all(type(x)is str for x in args)
os.execv(sys.executable,[sys.executable,'-I','-S','-B',str(stage),'--bundle',str(bundle),'--bundle-bytes',str(v['bundle']['bytes']),'--bundle-sha256',v['bundle']['sha256'],*args])
"""
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in('source-bundle','stage-code','admission-package','admission-report','stage-root','output'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--admission-report-bytes',type=int,required=True);p.add_argument('--admission-report-sha256',required=True);a=p.parse_args()
 compressed=a.source_bundle.read_bytes();assert pin(compressed)==GZIP;d=zlib.decompressobj(31);body=d.decompress(compressed,BUNDLE['bytes']+1);body+=d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(body)==BUNDLE
 bundle=json.loads(body);assert len(bundle['files'])==71 and sum(r['bytes']for r in bundle['files'])==1015165
 stage=a.stage_code.read_bytes();compile(stage,str(a.stage_code),'exec');assert a.stage_root.is_absolute()and'..'not in a.stage_root.parts and a.admission_package.is_absolute()and a.admission_report.is_absolute()
 args=['--admission-package',str(a.admission_package),'--admission-report',str(a.admission_report),'--admission-report-bytes',str(a.admission_report_bytes),'--admission-report-sha256',a.admission_report_sha256,'--output',str(a.stage_root/'actual')]
 data=dict(stage_root=str(a.stage_root),stage=dict(**pin(stage),base64=base64.b64encode(stage).decode()),bundle_gzip=dict(**GZIP,base64=base64.b64encode(compressed).decode()),bundle=BUNDLE,arguments=args)
 payload=enc(data);assert len(payload)<=1048576
 request=dict(host='desktop',executable='/usr/bin/python3',args=['-I','-S','-B','-c',BOOTSTRAP,str(len(payload)),pin(payload)['sha256']],cwd='/tmp',timeout_seconds=1200,stdin=payload.decode(),idempotency_key='heptatorch-current3838-consumer-binding-v2-'+pin(payload)['sha256'][:20])
 a.output.mkdir(parents=True,exist_ok=False)
 for name,b in [('request.json',enc(request)),('stdin.json',payload),('bootstrap.py',BOOTSTRAP.encode()),('summary.json',enc(dict(status='PREPARED_NOT_LAUNCHED',source_files=71,stdin=pin(payload),stage=pin(stage),bundle=BUNDLE,gzip=GZIP,request_without_stdin={k:v for k,v in request.items()if k!='stdin'},original84_qualified=False,reshape36_qualified=False)))]:
  q=a.output/name
  with q.open('xb')as f:f.write(b)
  q.chmod(0o644);assert q.read_bytes()==b
 print(json.dumps(dict(status='PREPARED_NOT_LAUNCHED',stdin=pin(payload),source_files=71,request=pin(enc(request))),sort_keys=True))
if __name__=='__main__':main()

