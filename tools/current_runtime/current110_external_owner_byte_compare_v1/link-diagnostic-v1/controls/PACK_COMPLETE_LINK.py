#!/usr/bin/env python3
"""Freeze every actual complete64/link output and its original failed preflight."""
import base64,gzip,hashlib,io,json,os,resource,signal,tarfile,time,zlib
from pathlib import Path
R=Path('/tmp/heptatorch-numeric-external-owner-complete64-link-v2')
C=Path('/tmp/heptatorch-numeric-external-owner-native-inputs-v1')
O=Path('/tmp/heptatorch-numeric-external-owner-complete64-link-capsule-v1')
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));os.nice(19);signal.alarm(90);start=time.monotonic();need(not O.exists(),'new capsule');O.mkdir()
 sources=[('actual/'+p.name,p)for p in sorted(R.iterdir())if p.is_file()]
 for name in ['LINK_SUCCESSOR.py','LINK_SUCCESSOR_V2.py','LINK_ACTUAL_TERMINALS.json','LINK_COMPLETE_CONTROLLER_INVERSE.json','LINK_V1_FAILED_TERMINAL.json','inspect_stack.py','build.py']:
  sources.append(('controls/'+name,C/name))
 sources.append(('failed-v1/REPORT.json',Path('/tmp/heptatorch-numeric-external-owner-complete64-link-v1/REPORT.json')))
 sources.append(('controls/COMPLETE395_SOURCE_BINDINGS.json',Path('/tmp/heptatorch-numeric-external-owner-byte-compare-v1/COMPLETE395_SOURCE_BINDINGS.json')))
 records=[];bodies={}
 for name,p in sources:
  need(p.is_file()and not p.is_symlink(),'ordinary complete input');a=p.stat();b=p.read_bytes();c=p.stat();need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(c.st_dev,c.st_ino,c.st_size,c.st_mtime_ns,c.st_ctime_ns),'stable source')
  member='payloads/'+pin(b)['sha256'];need(member not in bodies or bodies[member]==b,'whole distinct content');bodies[member]=b;records.append(dict(path=name,member=member,**pin(b),git_blob_sha=git(b),observed_version=dict(device=a.st_dev,inode=a.st_ino,size=a.st_size,mtime_ns=a.st_mtime_ns,ctime_ns=a.st_ctime_ns,mode=a.st_mode)))
 manifest=enc(dict(schema='heptatorch.external-owner.complete64-link-capsule-census.v1',files=records,logical_files=len(records),unique_payloads=len(bodies),logical_bytes=sum(r['bytes']for r in records),prior252_source_capsule=dict(bytes=9092805,sha256='fcb9af185fa24fbdaa3159e8fcf443fcbc66bb997b3780fd5f55ca116086a8cf'),original_v1_native_calls=0,v2_linker_calls=1,v2_compiler_calls=0,aggregate_cgroup_qualification=False,runtime_qualified=False))
 (O/'MANIFEST.json').write_bytes(manifest);memory=io.BytesIO()
 with tarfile.open(fileobj=memory,mode='w',format=tarfile.USTAR_FORMAT)as t:
  for n,b in [('MANIFEST.json',manifest)]+sorted(bodies.items()):
   i=tarfile.TarInfo(n);i.size=len(b);i.mtime=0;i.mode=0o600;t.addfile(i,io.BytesIO(b))
 decoded=memory.getvalue();compressed=gzip.compress(decoded,compresslevel=9,mtime=0);(O/'COMPLETE_LINK.tar.gz').write_bytes(compressed)
 d=zlib.decompressobj(31);rb=d.decompress(compressed,len(decoded)+1);need(d.eof and not d.unused_data and not d.unconsumed_tail and rb==decoded,'single complete gzip')
 actual={}
 with tarfile.open(fileobj=io.BytesIO(rb),mode='r:')as t:
  for i in t:
   need(i.isfile()and not i.sparse and i.name not in actual,'ordinary unique member');b=t.extractfile(i).read();need(len(b)==i.size,'whole EOF');actual[i.name]=b
 need(actual.pop('MANIFEST.json')==manifest and actual==bodies,'entire unique body equality')
 for row in records:need(pin(actual[row['member']])=={k:row[k]for k in ('bytes','sha256')}and git(actual[row['member']])==row['git_blob_sha'],'entire logical equality')
 parts=[];(O/'parts').mkdir()
 for i,offset in enumerate(range(0,len(compressed),393216)):
  b=compressed[offset:offset+393216];raw=enc(dict(schema='heptatorch.complete-capsule-part.v1',index=i,offset=offset,raw=pin(b),data_base64=base64.b64encode(b).decode()));name='parts/part-%03d.json'%i;(O/name).write_bytes(raw);parts.append(dict(name=name,**pin(raw),raw=pin(b),offset=offset))
 env=dict(schema='heptatorch.external-owner.complete64-link-capsule-envelope.v1',compressed=pin(compressed),decoded_tar=pin(decoded),complete_manifest=pin(manifest),logical_files=len(records),unique_payloads=len(bodies),parts=parts,all_whole_roundtrip_equal=True);(O/'ENVELOPE.unfrozen.json').write_bytes(enc(env))
 report=dict(schema='heptatorch.external-owner.actual-complete64-link-pack.v1',status='PASS_ALL_ACTUAL_LINK_ARTIFACTS_COMPLETE_ROUNDTRIP',elapsed_seconds=time.monotonic()-start,compressed=pin(compressed),decoded_tar=pin(decoded),manifest=pin(manifest),logical_files=len(records),unique_payloads=len(bodies),logical_bytes=sum(r['bytes']for r in records),parts=len(parts),native_execution_repeated=False)
 (O/'PACK_REPORT.json').write_bytes(enc(report));signal.alarm(0);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
