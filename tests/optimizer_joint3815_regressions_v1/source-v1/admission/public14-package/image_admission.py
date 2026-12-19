"""Full source, projector, partition and paired-image admission for public14."""
import ast,hashlib,importlib.util,json,stat
from pathlib import Path
SOURCE=dict(bytes=12485885,sha256='0a950cd8417319322cf736180b8811cebb04004469d59160d104caf4f34f01e1')
NATIVE=dict(bytes=13225984,sha256='837200aed19f567a2cf0c782589f0e60fca06c13dde6197ea530e25e64123a4f')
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
def admit(root,basis_root,basis,read,parent_input,basis_source):
 here=Path(__file__).resolve().parent;closed(here,read);assert closed(basis,read)==24
 for item in json.loads(read(here/'physical-binding-inverse.json'))['files']:
  inverse(read(here/item['basis']),read(here/item['path']),dict(basis=item['before'],derived=item['after'],edits=item['edits']))
 source_dir=root/'source-v1';package=root/'source-package';assert closed(package,read)==8
 M=load(package/'compose.py','actual_leaf_view_composer')
 inverse(read(package/'basis-compose.py'),read(package/'compose.py'),json.loads(read(package/'composer-inverse.json')))
 parent=read(parent_input,M.PARENT);source=read(source_dir/'aggregate.hepta',SOURCE)
 source_proof_raw=read(source_dir/'source-admission.json',dict(bytes=11817,sha256='11b075194f6e1de2015af357496983f220cd6fb3cc6ee95c5209c024656457fd'))
 source_proof=json.loads(source_proof_raw);B=M.module(package/'checkers/basis-dense-builder.py','actual_leaf_view_complete_builder')
 old=B.parse_source(parent)['definitions'];added,changed,ignored=M.derive(old)
 assert len(old)==3811 and len(B.parse_source(source)['definitions'])==3815
 assert source==parent[:parent.index(b'fn ')]+b''.join(changed.get(n,b) for n,b in old.items())+b''.join(added.values())
 assert source_proof['source']==SOURCE and source_proof['parent']==M.PARENT and source_proof['whole_parent_inverse'] and source_proof['whole_inputs_rechecked'] and source_proof['whole_function_delta_matches_actual3790']
 assert {n:pin(old[n]) for n in changed}==M.DELTA_BEFORE and {n:pin(b) for n,b in dict(changed,**added).items()}==M.DELTA_AFTER
 pair=json.loads(read(root/'build-v1/paired.json'));assert pair['status']=='PASS_COMPLETE_SOURCE_AND_PAIRED_BUILD' and pair['source']==SOURCE and pair['native']==NATIVE
 assert pair['all_products_byte_identical'] and pair['unit_count']==31 and pair['product_count']==len(pair['products'])==66 and pair['all_input_bytes_and_modes_rechecked']
 assert pair['source_admission']==pin(source_proof_raw)
 build_package=root/'native-package';assert {p.name for p in build_package.iterdir()}=={'build.py','basis-build.py','basis-leafview-build.py','basis-prereset-build.py','builder-inverse.json','joint-build-inverse.json','physical-binding-inverse.json','build-inputs-lock.json'}
 for p in build_package.iterdir():assert p.is_file() and not p.is_symlink() and stat.S_IMODE(p.stat().st_mode)==0o644;read(p)
 inverse(read(build_package/'basis-build.py'),read(build_package/'basis-leafview-build.py'),json.loads(read(build_package/'builder-inverse.json')))
 inverse(read(build_package/'basis-leafview-build.py'),read(build_package/'basis-prereset-build.py'),json.loads(read(build_package/'joint-build-inverse.json')))
 inverse(read(build_package/'basis-prereset-build.py'),read(build_package/'build.py'),json.loads(read(build_package/'physical-binding-inverse.json')))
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
 return dict(status='PASS_WHOLE_LEAF_VIEW_SOURCE_AND_PAIRED_ADMISSION',source=SOURCE,native=NATIVE,source_proof=pin(source_proof_raw),unit_count=31,products=66,receipts=receipts,old_numeric_reference_qualification_inherited=False)
