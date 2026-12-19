"""Full source, projector, partition and paired-image admission for public14."""
import ast,hashlib,importlib.util,json,stat
from pathlib import Path
SOURCE=dict(bytes=12264510,sha256='2381859dc80af8a9d55313898d83558af91f07098de2c985c8b8bbc2cf062daf')
NATIVE=dict(bytes=13017088,sha256='acf05423ae007a0985c554ff014aa40c052aabf8e9176ccffb18715601ca765f')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def load(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def inverse(old,new,d):
 assert pin(old)==d['basis'] and pin(new)==d['derived']
 s=old.decode()
 for e in d['edits']:
  assert s.count(e['before'])==1;s=s.replace(e['before'],e['after'],1)
 assert s.encode()==new
 for e in reversed(d['edits']):
  assert s.count(e['after'])==1;s=s.replace(e['after'],e['before'],1)
 assert s.encode()==old
def closed(root,read):
 assert not any(p.is_symlink() for p in root.rglob('*'))
 lock=json.loads(read(root/'source-lock.json'))
 rows=lock['files'];rows=[dict(path=k,**v) for k,v in rows.items()] if isinstance(rows,dict) else rows
 assert {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}=={r['path'] for r in rows}|{'source-lock.json'}
 for r in rows:
  p=root/r['path'];assert stat.S_IMODE(p.stat().st_mode)==0o644;read(p,{k:r[k] for k in ('bytes','sha256')})
 return len(rows)+1
def admit(root,basis_root,basis,read):
 here=Path(__file__).resolve().parent;closed(here,read);assert closed(basis,read)==24
 source_dir=root/'source-checked-v2/source';package=root/'package-v2';assert closed(package,read)==9
 M=load(package/'compose.py','actual_leaf_view_composer');G=load(package/'check_source.py','actual_leaf_view_source_reader')
 inverse(read(package/'basis-compose.py'),read(package/'compose.py'),json.loads(read(package/'composer-inverse.json')))
 parent=read(basis_root/'source3786/aggregate.hepta',M.PARENT);source=read(source_dir/'aggregate.hepta',SOURCE)
 source_proof_raw=read(source_dir/'source-admission.json',dict(bytes=11636,sha256='5bd902782c15b1f936a421bd5a1140b204b2101c76483ff840f3f720e85e688e'))
 source_proof=json.loads(source_proof_raw);B=M.module(package/'checkers/basis-dense-builder.py','actual_leaf_view_complete_builder')
 G.check_candidate(M,B,parent,source,source_proof)
 pair=json.loads(read(root/'build-v1/paired.json'));assert pair['status']=='PASS_COMPLETE_SOURCE_AND_PAIRED_BUILD' and pair['source']==SOURCE and pair['native']==NATIVE
 assert pair['all_products_byte_identical'] and pair['unit_count']==31 and pair['product_count']==len(pair['products'])==66 and pair['all_input_bytes_and_modes_rechecked']
 assert pair['source_admission']==pin(source_proof_raw)
 build_package=root/'native-package-v1';assert {p.name for p in build_package.iterdir()}=={'build.py','basis-build.py','builder-inverse.json','build-inputs-lock.json'}
 for p in build_package.iterdir():assert p.is_file() and not p.is_symlink() and stat.S_IMODE(p.stat().st_mode)==0o644;read(p)
 inverse(read(build_package/'basis-build.py'),read(build_package/'build.py'),json.loads(read(build_package/'builder-inverse.json')))
 lock=json.loads(read(build_package/'build-inputs-lock.json'));assert lock==pair['frozen_build_inputs']
 for name,want in lock['files'].items():
  p=basis_root/name;read(p,{k:want[k] for k in ('bytes','sha256')});assert stat.S_IMODE(p.stat().st_mode)==want['mode']
 product_names={r['path'] for r in pair['products']};assert len(product_names)==66
 for r in pair['products']:
  wanted={k:r[k] for k in ('bytes','sha256')}
  for side in ['native-first','native-second']:read(root/'build-v1'/side/r['path'],wanted)
 projected=read(root/'build-v1/reachable/aggregate.hepta',pair['projected_source'])
 projector=load(basis_root/'restored-base/package/project.py','original_leaf_view_projector')
 project_report=json.loads(read(root/'build-v1/reachable/report.json'))
 assert project_report['source']==SOURCE and project_report['projected']==pin(projected) and project_report['proof']['full_original_inverse']
 assert project_report['proof']['all_named_calls_resolved'] and project_report['proof']['all_reachable_bodies_byte_identical']
 original=B.parse_source(source)['definitions'];current=B.parse_source(projected)['definitions']
 assert all(original[n]==b for n,b in current.items())
 partition=json.loads(read(root/'build-v1/partition/partition.json'));capacity=partition['partition_capacity']
 assert capacity['global_patch_capacity']==32768 and capacity['external_call_sites']==pair['external_call_sites']<=32768
 assert capacity['all_original_unit_limits_preserved'] and capacity['all_complete_function_bodies_unchanged'] and capacity['original_topological_order_unchanged']
 manifest=json.loads(read(root/'build-v1/partition/manifest.json'));assert len(manifest['units'])==31
 phases=json.loads(read(root/'build-v1/phases.json'));assert [p['name'] for p in phases]==['project','partition','native-first','native-second']
 for p in phases:
  assert p['returncode']==0 and p['both_eof'] and 0<=p['seconds']<=1200
  read(root/'build-v1'/(p['name']+'.stdout'),p['stdout']);read(root/'build-v1'/(p['name']+'.stderr'),p['stderr'])
  assert p['stderr']['bytes']==0
 receipts=[]
 for side in ('native-first','native-second'):
  directory=root/'build-v1'/side;receipt=json.loads(read(directory/'build.json'))
  assert receipt['status']=='PASS_NATIVE_BUILD_ONLY' and receipt['link_exit']==0 and receipt['all_inputs_unchanged'] and not receipt['objects_reused']
  assert len(receipt['units'])==31 and len(receipt['processes'])==32
  assert receipt['native_bytes']==NATIVE['bytes'] and receipt['native_sha256']==NATIVE['sha256']
  assert receipt['limits']['image_bytes']==16777216 and receipt['limits']['link_bytes']==33554432 and receipt['limits']['objects']==64 and receipt['limits']['parameters']==16
  for p,want in receipt['inputs'].items():read(Path(p),want)
  for proc in receipt['processes']:
   assert proc['started'] and proc['exit_code']==0 and proc['stdout_EOF'] and proc['stderr_EOF'] and proc['stderr_bytes']==0
   if proc['name']=='link':
    read(directory/'link.request.bin',dict(bytes=proc['input_bytes'],sha256=proc['input_sha256']));read(directory/'heptatorch',dict(bytes=proc['stdout_bytes'],sha256=proc['stdout_sha256']));read(directory/'link.stderr',dict(bytes=0,sha256=proc['stderr_sha256']))
   else:
    read(directory/(proc['name']+'.hepta'),dict(bytes=proc['input_bytes'],sha256=proc['input_sha256']));read(directory/(proc['name']+'.o'),dict(bytes=proc['stdout_bytes'],sha256=proc['stdout_sha256']));read(directory/(proc['name']+'.stderr'),dict(bytes=0,sha256=proc['stderr_sha256']))
  receipts.append(dict(side=side,processes=len(receipt['processes']),units=len(receipt['units'])))
 return dict(status='PASS_WHOLE_LEAF_VIEW_SOURCE_AND_PAIRED_ADMISSION',source=SOURCE,native=NATIVE,source_proof=pin(source_proof_raw),unit_count=31,products=66,receipts=receipts,old_numeric_reference_qualification_inherited=False)
