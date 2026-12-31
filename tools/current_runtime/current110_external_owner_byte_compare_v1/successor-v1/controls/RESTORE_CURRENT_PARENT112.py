#!/usr/bin/env python3
"""Restore the fixed existing parent112 exactly; no native execution."""
import base64,hashlib,io,json,os,resource,runpy,signal,tarfile,time,zipfile,zlib
from pathlib import Path
R=Path(__file__).resolve().parent
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def stable(p):
 a=p.stat();b=p.read_bytes();c=p.stat();need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(c.st_dev,c.st_ino,c.st_size,c.st_mtime_ns,c.st_ctime_ns),'stable full input');return b
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));os.nice(19);signal.alarm(90);start=time.monotonic()
 raw=stable(R/'inputs/EXPECTED_PARENT112.json');need(pin(raw)==dict(bytes=32557,sha256='e0ffdafbda5da3dd804b043bad5b7f97bb0f2618f37939d6619ec4f0f90e7747'),'fixed whole current112 inventory');expected=json.loads(raw)
 capsule=R/'source-capsule';e=json.loads(stable(capsule/'ENVELOPE.json'));parts=[];offset=0;transport=[]
 for i,row in enumerate(e['parts']):
  p=capsule/row['name'];b=stable(p)
  # apply_patch records a terminal newline; accept only the exact frozen body after one extra newline.
  if pin(b)!={k:row[k]for k in ('bytes','sha256')}:
   need(b.endswith(b'\n')and pin(b[:-1])=={k:row[k]for k in ('bytes','sha256')},'exact frozen transport');b=b[:-1];p.write_bytes(b)
  need(pin(b)=={k:row[k]for k in ('bytes','sha256')}and git(b)==row['git_blob_sha'],'whole transport identity');q=json.loads(b);v=base64.b64decode(q['data_base64'],validate=True)
  need(base64.b64encode(v).decode()==q['data_base64']and q['index']==i and q['offset']==offset and pin(v)==q['raw'],'complete ordered part');parts.append(v);offset+=len(v);transport.append(dict(name=row['name'],**pin(b),git_blob_sha=git(b)))
 compressed=b''.join(parts);need(pin(compressed)==e['compressed'],'whole original gzip');d=zlib.decompressobj(31);decoded=d.decompress(compressed,e['decoded_tar']['bytes']+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(decoded)==e['decoded_tar'],'single exact gzip CRC and EOF')
 payloads={}
 with tarfile.open(fileobj=io.BytesIO(decoded),mode='r:')as tar:
  for item in tar:
   need(item.isfile()and not item.sparse and item.name not in payloads,'unique ordinary tar member');b=tar.extractfile(item).read();need(len(b)==item.size,'complete member');payloads[item.name]=b
 mraw=payloads.pop('MANIFEST.json');need(pin(mraw)==e['complete_manifest'],'whole embedded manifest');m=json.loads(mraw)
 need(len(m['files'])==112 and len(payloads)==102 and set(payloads)=={x['member']for x in m['files']},'entire original population')
 target='source82/tools/current_runtime/source/units/f32_f64_fill_joint_partition_r40_v1_extra_1.hepta';target_body=None
 for row in m['files']:
  b=payloads[row['member']];need(pin(b)=={k:row[k]for k in ('bytes','sha256')}and git(b)==row['git_blob_sha'],'whole source capsule member')
  if row['logical']=='package/'+target:target_body=b
 need(target_body is not None and pin(target_body)==dict(bytes=580631,sha256='92599d1c475ea495cae8cbccde608cb72fb304ab6f9ffec9713281a82b48c63f'),'whole missing current f32')
 tp=R/'inputs/missing'/target;tp.parent.mkdir(parents=True,exist_ok=True);tp.write_bytes(target_body)
 zp=Path('/tmp/heptatorch-numeric-bulk53010261956-local-v2/actual/complete.zip');zh=hashlib.sha256()
 with zp.open('rb')as f:
  while True:
   chunk=f.read(1<<20)
   if not chunk:break
   zh.update(chunk)
 need(zp.stat().st_size==291718593 and zh.hexdigest()=='0ef327f7b8981f8e1d54287bb62648120e0cd5dd15048cdefd00ce1097273794','whole original ZIP')
 out=R/'parent112-package';need(not out.exists(),'fresh exact parent directory');out.mkdir();written=[];origins={}
 with zipfile.ZipFile(zp)as z:
  for row in expected['files']:
   rel=row['path'];need(not Path(rel).is_absolute()and '..'not in Path(rel).parts,'relative file')
   p=R/'inputs/missing'/rel
   if rel=='source82/tools/current_runtime/source/runtime.hepta':
    b=stable(R/'RECONSTRUCTED_CURRENT_RUNTIME.hepta');origin='complete frozen whole-function derivation'
   elif p.is_file():b=stable(p);origin='frozen current source or exact capsule'
   else:b=z.read('restored/'+rel);origin='original ZIP/restored/'+rel
   need(pin(b)=={k:row[k]for k in ('bytes','sha256')}and git(b)==row['git_blob_sha'],'complete current parent '+rel)
   dest=out/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b);need(stable(dest)==b,'whole parent readback');written.append(dict(path=rel,**pin(b),git_blob_sha=git(b),origin=origin));origins[origin]=origins.get(origin,0)+1
 profile=json.loads(stable(out/'PROFILE.json'));need(len(profile['files'])==110 and len(written)==112,'all parent files')
 for rel,want in profile['files'].items():need(pin(stable(out/rel))==want,'whole profile110 '+rel)
 M=runpy.run_path(str(out/profile['builder']['path']),run_name='_fixed_original_builder');need(M['LIMITS']==profile['original14_limits'],'all original14 limits')
 mf=out/profile['source_manifest'];manifest=json.loads(stable(mf));_,_,summary=M['check_sources'](manifest,mf.parent,M['read_file'])
 need({k:summary[k]for k in ('functions','blocks','instructions','units_planned')}==profile['source_counts'],'original source counts')
 report=dict(schema='heptatorch.external-owner.exact-current-parent112-restoration.v1',status='PASS_EXACT_ALL112_AND_ORIGINAL_SOURCE_CHECKER',elapsed_seconds=time.monotonic()-start,files=written,source_summary=summary,original14_limits=M['LIMITS'],source_capsule_compressed=e['compressed'],source_capsule_decoded=e['decoded_tar'],source_capsule_all112_members_checked=True,transport=transport,original_zip=dict(bytes=zp.stat().st_size,sha256=zh.hexdigest()),native_executed=False,qualification_transferred=False,aggregate_cgroup_executed=False,parent_profile=pin(stable(out/'PROFILE.json')))
 (R/'PARENT112_RESTORATION_REPORT.json').write_bytes(enc(report));signal.alarm(0);print(json.dumps({k:v for k,v in report.items()if k not in ('files','source_summary','transport')},sort_keys=True))
if __name__=='__main__':main()
