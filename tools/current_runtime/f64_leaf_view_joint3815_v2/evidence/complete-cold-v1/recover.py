#!/usr/bin/env python3
"""Restore every fresh3815 source/toolchain/object/image and verify complete receipts."""
from pathlib import Path,PurePosixPath
import argparse,hashlib,importlib.util,io,json,lzma,tarfile
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def load(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 ix=json.loads((a.directory/'index.json').read_bytes());px=json.loads((a.directory/'parts-index.json').read_bytes());packed=bytearray()
 for row in px['parts']:
  q=PurePosixPath(row['path']);assert not q.is_absolute()and '..'not in q.parts;b=(a.directory/row['path']).read_bytes();assert pin(b)=={k:row[k]for k in('bytes','sha256')};packed.extend(b)
 assert pin(packed)==ix['xz']==px['archive']
 z=lzma.LZMADecompressor();raw=z.decompress(packed);assert z.eof and not z.unused_data and pin(raw)==ix['tar']
 F=a.output/'files';F.mkdir()
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as t:
  ms=t.getmembers();ns=[m.name for m in ms];assert len(ns)==len(set(ns))==ix['members']
  manifest=json.loads(t.extractfile('archive-manifest.json').read());rows={r['path']:r for r in manifest['files']};assert len(rows)==ix['files']and set(ns)==set(rows)|{'archive-manifest.json'}
  for m in ms:
   q=PurePosixPath(m.name);assert m.isfile()and not q.is_absolute()and '..'not in q.parts and str(q)==m.name
   b=t.extractfile(m).read()
   if m.name in rows:assert pin(b)=={k:rows[m.name][k]for k in('bytes','sha256')}and m.mode==rows[m.name]['mode']
   p=F/m.name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);p.chmod(m.mode)
 original_paths={}
 for r in rows.values():
  p=F/r['path']
  if r['original']in original_paths:assert p.read_bytes()==original_paths[r['original']].read_bytes()
  original_paths[r['original']]=p
 M=load(F/'source-package/compose.py','restore3815_composer');B=M.module(F/'source-package/checkers/basis-dense-builder.py','restore3815_parser')
 parent=(F/'fixed-parent3811/aggregate.hepta').read_bytes();source=(F/'source-v1/aggregate.hepta').read_bytes();proof=json.loads((F/'source-v1/source-admission.json').read_bytes())
 old=B.parse_source(parent)['definitions'];new=B.parse_source(source)['definitions'];added,changed,_=M.derive(old)
 assert len(old)==3811 and len(new)==3815 and len(added)==4 and len(changed)==3
 assert source==parent[:parent.index(b'fn ')]+b''.join(changed.get(n,b)for n,b in old.items())+b''.join(added.values())
 assert all(old[n]==new[n]for n in old if n not in changed)and proof['whole_parent_inverse']and proof['whole_inputs_rechecked']
 assert pin(source)==proof['source']==ix['source']and pin(parent)==proof['parent']==M.PARENT
 A=load(F/'public14-package/image_admission.py','restore3815_inverse')
 for folder in ('source-package','public14-package'):
  lock=json.loads((F/folder/'source-lock.json').read_bytes());rs=lock['files'];rs=[dict(path=k,**v)for k,v in rs.items()]if isinstance(rs,dict)else rs
  assert {p.relative_to(F/folder).as_posix()for p in(F/folder).rglob('*')if p.is_file()}=={r['path']for r in rs}|{'source-lock.json'}
  for r in rs:assert pin((F/folder/r['path']).read_bytes())=={k:r[k]for k in('bytes','sha256') }and (F/folder/r['path']).stat().st_mode&511==420
 A.inverse((F/'source-package/basis-compose.py').read_bytes(),(F/'source-package/compose.py').read_bytes(),json.loads((F/'source-package/composer-inverse.json').read_bytes()))
 N=F/'native-package'
 for oldname,newname,doc in [('basis-build.py','basis-leafview-build.py','builder-inverse.json'),('basis-leafview-build.py','basis-prereset-build.py','joint-build-inverse.json'),('basis-prereset-build.py','build.py','physical-binding-inverse.json')]:
  A.inverse((N/oldname).read_bytes(),(N/newname).read_bytes(),json.loads((N/doc).read_bytes()))
 P=json.loads((F/'build-v1/paired.json').read_bytes());assert P['source']==ix['source']and P['native']==ix['native']and P['all_products_byte_identical']and P['unit_count']==31 and len(P['products'])==66 and P['external_call_sites']<=32768
 for r in P['products']:
  x=F/'build-v1/native-first'/r['path'];y=F/'build-v1/native-second'/r['path'];assert x.read_bytes()==y.read_bytes()and pin(x.read_bytes())=={k:r[k]for k in('bytes','sha256')}and x.stat().st_mode&511==y.stat().st_mode&511
 processes=0;input_rows=0
 for side in ('native-first','native-second'):
  D=F/'build-v1'/side;r=json.loads((D/'build.json').read_bytes());assert r['status']=='PASS_NATIVE_BUILD_ONLY'and r['link_exit']==0 and r['all_inputs_unchanged']and not r['objects_reused']and len(r['units'])==31 and len(r['processes'])==32
  assert r['limits']['image_bytes']==16777216 and r['limits']['link_bytes']==33554432 and r['limits']['parameters']==16 and r['limits']['objects']==64
  for oldpath,want in r['inputs'].items():
   assert oldpath in original_paths,oldpath
   assert pin(original_paths[oldpath].read_bytes())==want;input_rows+=1
  for proc in r['processes']:
   assert proc['started']and proc['exit_code']==0 and proc['stdout_EOF']and proc['stderr_EOF']and proc['stderr_bytes']==0
   a1,b1,c1=('link.request.bin','heptatorch','link.stderr')if proc['name']=='link'else tuple(proc['name']+s for s in('.hepta','.o','.stderr'))
   assert pin((D/a1).read_bytes())==dict(bytes=proc['input_bytes'],sha256=proc['input_sha256'])
   assert pin((D/b1).read_bytes())==dict(bytes=proc['stdout_bytes'],sha256=proc['stdout_sha256'])
   assert pin((D/c1).read_bytes())==dict(bytes=0,sha256=proc['stderr_sha256']);processes+=1
 phases=json.loads((F/'build-v1/phases.json').read_bytes());assert [x['name']for x in phases]==['project','partition','native-first','native-second']
 for x in phases:
  assert x['returncode']==0 and x['both_eof']and 0<=x['seconds']<=1200
  for suffix in ('stdout','stderr'):assert pin((F/'build-v1'/(x['name']+'.'+suffix)).read_bytes())==x[suffix]
 lock=json.loads((N/'build-inputs-lock.json').read_bytes());assert lock==P['frozen_build_inputs']
 for name,want in lock['files'].items():
  p=F/'fixed-original3786/aggregate.hepta'if name=='source3786/aggregate.hepta'else F/'fixed-base'/name[len('restored-base/'):]
  assert pin(p.read_bytes())=={k:want[k]for k in('bytes','sha256')}and p.stat().st_mode&511==want['mode']
 report=dict(status='PASS_INDEPENDENT_COMPLETE3815_COLD_ARCHIVE',xz=ix['xz'],tar=ix['tar'],members=len(ms),files=len(rows),source=pin(source),native=P['native'],whole_parent_inverse=True,unchanged_parent_functions=3808,paired_units=31,paired_products=66,compiler_linker_processes=processes,actual_input_rows_verified=input_rows,external_call_sites=P['external_call_sites'],all_products_byte_and_mode_equal=True,compiler_executed=False,native_executed=False,Torch_executed=False,original_owner_tables_qualified=False,original35_qualified=False)
 (a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
