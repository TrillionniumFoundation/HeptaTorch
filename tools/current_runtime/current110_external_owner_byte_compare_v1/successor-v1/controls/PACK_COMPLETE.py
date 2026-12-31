#!/usr/bin/env python3
"""Losslessly freeze both complete112 sources and the actual unit27 diagnostic."""
import base64,gzip,hashlib,io,json,os,resource,signal,tarfile,time,zlib
from pathlib import Path
R=Path('/tmp/heptatorch-numeric-external-owner-complete-package-v1')
N=Path('/tmp/heptatorch-numeric-external-owner-native-diagnostic-v1')
C=Path('/tmp/heptatorch-numeric-external-owner-native-inputs-v1')
O=Path('/tmp/heptatorch-numeric-external-owner-successor-capsule-v1')
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));os.nice(19);signal.alarm(90);start=time.monotonic();need(not O.exists(),'fresh capsule');O.mkdir()
 sources=[]
 for prefix,root in [('parent112',R/'parent112-package'),('successor112',R/'successor-v1/package'),('native-unit27',N)]:
  for p in sorted(root.rglob('*')):
   if p.is_file():sources.append((prefix+'/'+p.relative_to(root).as_posix(),p))
 for name in ['RESTORE_CURRENT_PARENT112.py','PREPARE_SUCCESSOR112.py','PARENT112_RESTORATION_REPORT.json','PARENT_RUNTIME_RECONSTRUCTION_REPORT.json','successor-v1/REPORT.json','successor-v1/COMPLETE_INVERSE.json','successor-v1/EXPECTED_SUCCESSOR112.json','inputs/EXPECTED_PARENT112.json','inputs/SCALAR_DELTA.json','inputs/FINAL_COMPACT_RELATION.json']:
  sources.append(('controls/source/'+name,R/name))
 for name in ['COMPILE_UNIT27.py','CONTROLLER_DERIVATION.json','ACTUAL_TERMINALS.json','inspect_stack.py','build.py','INPUTS.json']:
  sources.append(('controls/native/'+name,C/name))
 records=[];bodies={}
 for logical,p in sources:
  need(p.is_file()and not p.is_symlink(),'ordinary actual source');a=p.stat();b=p.read_bytes();c=p.stat();need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(c.st_dev,c.st_ino,c.st_size,c.st_mtime_ns,c.st_ctime_ns),'stable source')
  identity=pin(b);member='payloads/'+identity['sha256'];need(member not in bodies or bodies[member]==b,'no differing hash bodies');bodies[member]=b
  records.append(dict(path=logical,member=member,**identity,git_blob_sha=git(b),observed_version=dict(device=a.st_dev,inode=a.st_ino,size=a.st_size,mtime_ns=a.st_mtime_ns,ctime_ns=a.st_ctime_ns,mode=a.st_mode),recorded_version_will_not_be_assigned_on_restore=True))
 need(len([r for r in records if r['path'].startswith('parent112/')])==112 and len([r for r in records if r['path'].startswith('successor112/')])==112,'both complete112 source packages')
 manifest=enc(dict(schema='heptatorch.external-owner.complete-successor-capsule-census.v1',files=records,logical_files=len(records),unique_payloads=len(bodies),logical_bytes=sum(r['bytes']for r in records),native_execution_count_in_captured_diagnostic=1,aggregate_cgroup_qualification=False,full64_or_runtime_qualification=False))
 (O/'MANIFEST.json').write_bytes(manifest);memory=io.BytesIO()
 with tarfile.open(fileobj=memory,mode='w',format=tarfile.USTAR_FORMAT)as archive:
  for name,b in [('MANIFEST.json',manifest)]+sorted(bodies.items()):
   item=tarfile.TarInfo(name);item.size=len(b);item.mtime=0;item.mode=0o600;archive.addfile(item,io.BytesIO(b))
 decoded=memory.getvalue();compressed=gzip.compress(decoded,compresslevel=9,mtime=0);(O/'COMPLETE_SOURCE_NATIVE.tar.gz').write_bytes(compressed)
 d=zlib.decompressobj(31);rb=d.decompress(compressed,len(decoded)+1);need(d.eof and not d.unused_data and not d.unconsumed_tail and rb==decoded,'exact single gzip')
 actual={}
 with tarfile.open(fileobj=io.BytesIO(rb),mode='r:')as archive:
  for item in archive:
   need(item.isfile()and not item.sparse and item.name not in actual,'ordinary unique member');b=archive.extractfile(item).read();need(len(b)==item.size,'full member EOF');actual[item.name]=b
 need(actual.pop('MANIFEST.json')==manifest and actual==bodies,'whole unique-body equality')
 for row in records:
  b=actual[row['member']];need(pin(b)=={k:row[k]for k in ('bytes','sha256')}and git(b)==row['git_blob_sha'],'all logical exact bytes')
 parts=[];(O/'parts').mkdir()
 for i,offset in enumerate(range(0,len(compressed),393216)):
  b=compressed[offset:offset+393216];part=enc(dict(schema='heptatorch.complete-capsule-part.v1',index=i,offset=offset,raw=pin(b),data_base64=base64.b64encode(b).decode()));name='parts/part-%03d.json'%i;(O/name).write_bytes(part);parts.append(dict(name=name,**pin(part),raw=pin(b),offset=offset))
 envelope=dict(schema='heptatorch.external-owner.complete-source-native-capsule.v1',compressed=pin(compressed),decoded_tar=pin(decoded),complete_manifest=pin(manifest),logical_files=len(records),unique_payloads=len(bodies),parts=parts,all_logical_whole_roundtrip_equal=True)
 (O/'ENVELOPE.unfrozen.json').write_bytes(enc(envelope));report=dict(schema='heptatorch.external-owner.actual-source-native-capsule-pack.v1',status='PASS_COMPLETE_WHOLE_SOURCE_AND_NATIVE_ROUNDTRIP',elapsed_seconds=time.monotonic()-start,compressed=pin(compressed),decoded_tar=pin(decoded),manifest=pin(manifest),logical_files=len(records),unique_payloads=len(bodies),logical_bytes=sum(r['bytes']for r in records),parts=len(parts),native_executed=False,aggregate_qualification_inferred=False)
 (O/'PACK_REPORT.json').write_bytes(enc(report));signal.alarm(0);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
