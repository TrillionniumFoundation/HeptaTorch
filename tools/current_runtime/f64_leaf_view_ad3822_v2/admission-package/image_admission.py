"""Full source, projector, partition and paired-image admission for public14."""
import ast,hashlib,importlib.util,json,stat
from pathlib import Path
SOURCE=dict(bytes=12496776,sha256='8299b017cee0cb67efb698e876da99ef4e6e5a12b27e20f73186f188dee9944a')
NATIVE=dict(bytes=13234176,sha256='de2443f987bbcd2db644d194ba63c85611e548833246c952b1bf0a74973c4d4e')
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
def admit(root,basis_root,basis,read,parent_input,basis_source,baseline_root,baseline_admission,ancestor_input):
 here=Path(__file__).resolve().parent;closed(here,read);assert closed(basis,read)==24
 inverse(read(here/'basis-image_admission.py'),read(here/'basis-ad3821-image_admission.py'),json.loads(read(here/'admission-inverse.json')))
 inverse(read(here/'basis-ad3821-image_admission.py'),read(here/'image_admission.py'),json.loads(read(here/'audit-admission-inverse.json')))
 source_dir=root/'source-v1';package=root/'source-package';assert closed(package,read)==12
 M=load(package/'compose.py','actual_leaf_view_AD_composer');M.closed()
 L=load(baseline_root/'source-package/compose.py','actual_parent3815_composer')
 original_admission=load(baseline_admission/'image_admission.py','complete_original3815_image_admission')
 parent_admitted=original_admission.admit(baseline_root,basis_root,basis,read,ancestor_input,basis_source)
 graft_lock=json.loads(read(package/'graft-lock.json'))
 parent=read(parent_input,graft_lock['parent']);source=read(source_dir/'aggregate.hepta',SOURCE)
 source_proof_raw=read(source_dir/'source-admission.json',dict(bytes=83478,sha256='c60815c182936c0d524f0a38d6c9b1449c2c589689edc39c36fa3d572e2dc486'))
 source_proof=json.loads(source_proof_raw)
 derived,old,current=M.derive(parent,read(package/'kernels.hepta'),graft_lock)
 B=L.module(baseline_root/'source-package/checkers/basis-dense-builder.py','actual_leaf_view_complete_builder')
 assert derived==source and B.parse_source(source)['definitions']==current
 assert len(old)==3815 and len(current)==3822 and source_proof['functions']==3822 and source_proof['unchanged_parent_functions']==3810 and source_proof['whole_previous_candidate_inverse']==dict(bytes=12491391,sha256='c3a05a98bfefb19d1eeafef1dfe202192d089e0175de8de3c6ef005b5f0163bf')
 assert source_proof['status']=='PASS_COMPLETE_SOURCE_AND_GENUINE_LEAF_VIEW_AD_DOMAIN' and source_proof['source']==SOURCE and source_proof['parent']==graft_lock['parent']
 assert source_proof['whole_parent_inverse'] and source_proof['whole_inputs_rechecked'] and source_proof['complete_call_DAG'] and source_proof['highest_ssa_slot']==1504
 assert source_proof['complete_original_image_admission']==parent_admitted
 assert len(source_proof['negative_controls'])==8 and all(c['rejected'] for c in source_proof['negative_controls'])
 for p,want in source_proof['inputs'].items():
  read(Path(p),{k:want[k] for k in ('bytes','sha256')});assert stat.S_IMODE(Path(p).stat().st_mode)==want['mode']
 pair=json.loads(read(root/'build-v1/paired.json'));assert pair['status']=='PASS_COMPLETE_SOURCE_AND_PAIRED_BUILD' and pair['source']==SOURCE and pair['native']==NATIVE
 assert pair['all_products_byte_identical'] and pair['unit_count']==31 and pair['product_count']==len(pair['products'])==66 and pair['all_input_bytes_and_modes_rechecked']
 assert pair['source_admission']==pin(source_proof_raw)
 build_package=root/'native-package';assert {p.name for p in build_package.iterdir()}=={'build.py','basis-build.py','basis-leafview-build.py','basis-prereset-build.py','builder-inverse.json','joint-build-inverse.json','physical-binding-inverse.json','build-inputs-lock.json','basis-joint3815-build.py','leafview-ad-build-inverse.json','basis-ad3821-build.py','audit-build-inverse.json'}
 for p in build_package.iterdir():assert p.is_file() and not p.is_symlink() and stat.S_IMODE(p.stat().st_mode)==0o644;read(p)
 inverse(read(build_package/'basis-build.py'),read(build_package/'basis-leafview-build.py'),json.loads(read(build_package/'builder-inverse.json')))
 inverse(read(build_package/'basis-leafview-build.py'),read(build_package/'basis-prereset-build.py'),json.loads(read(build_package/'joint-build-inverse.json')))
 inverse(read(build_package/'basis-prereset-build.py'),read(build_package/'basis-joint3815-build.py'),json.loads(read(build_package/'physical-binding-inverse.json')))
 d=json.loads(read(build_package/'leafview-ad-build-inverse.json'));inverse(read(build_package/'basis-joint3815-build.py'),read(build_package/'basis-ad3821-build.py'),dict(basis=d['before'],derived=d['after'],edits=d['edits']))
 d=json.loads(read(build_package/'audit-build-inverse.json'));inverse(read(build_package/'basis-ad3821-build.py'),read(build_package/'build.py'),dict(basis=d['before'],derived=d['after'],edits=d['edits']))
 lock=json.loads(read(build_package/'build-inputs-lock.json'));assert lock==pair['frozen_build_inputs']
 for name,want in lock['files'].items():
  assert name=='source3786/aggregate.hepta' or (name.startswith('restored-base/') and '..' not in Path(name).parts)
  p=basis_source if name=='source3786/aggregate.hepta' else basis_root/name[len('restored-base/'):];read(p,{k:want[k] for k in ('bytes','sha256')});assert stat.S_IMODE(p.stat().st_mode)==want['mode']
 product_names={r['path'] for r in pair['products']};assert len(product_names)==66
 for r in pair['products']:
  wanted={k:r[k] for k in ('bytes','sha256')}
  for side in ['native-first','native-second']:read(root/'build-v1'/side/r['path'],wanted)
 projected=read(root/'build-v1/reachable/aggregate.hepta',pair['projected_source'])
 projector=load(basis_root/'package/project.py','original_leaf_view_projector')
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
 return dict(status='PASS_WHOLE_F64_LEAF_VIEW_AD_SOURCE_AND_PAIRED_ADMISSION',parent_admission=parent_admitted,source=SOURCE,native=NATIVE,source_proof=pin(source_proof_raw),unit_count=31,products=66,receipts=receipts,old_numeric_reference_qualification_inherited=False)
