"""Reconstruct both exact original gzip archives from fixed public dependency atoms."""
import argparse,base64,gzip,io,lzma,re,tarfile,zlib
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
SPEC = {'archive': {'bytes': 124822224, 'sha256': '5112d4ad453d28b71a528f2790b6260605f0fe045dd1cd8a2d26ebaf6c6c6fb9'}, 'catalog': {'bytes': 7159074, 'sha256': '0ab3af27389aea707d32abd224ce0054ccf14aaf34720c6f84c20d7d18468323'}, 'local_atoms': 33499, 'local_atom_bytes': 1033754593, 'shared_atoms': 15280, 'shared_atom_bytes': 311574640, 'auxiliary_files': 51, 'parents': [{'name': 'joint', 'namespace': 'abs_softplus_logsigmoid_joint_v1', 'namespace_tree': 'feead35fbd362990a6d4cedbc719b2b27e0a64c6', 'manifest': {'bytes': 73638406, 'sha256': 'ba701ca892dffbff2204e03bc88efcb7ebc2597d907ce86badc917d3f355526e'}, 'schemas': ['heptatorch.abs-softplus-logsigmoid-joint.scientific-base.v1'], 'files': 96765, 'scientific_bytes': 2237663503, 'packet_index': {'bytes': 191169, 'sha256': '51a17a404e6af23153ca124550f6baa2a3cbe20cadad635a9a5ee056e029d63e'}, 'packet_files': 885}, {'name': 'silu376', 'namespace': 'nn_silu_f32_v1', 'namespace_tree': '6fad44bfbf29a3c84f882c11ec075d434250c1cd', 'manifest': {'bytes': 4868735, 'sha256': '0f7dcbfb624ab43e3e20cf95440615315709ee2b5bf98753aaf95dac84ff0f90'}, 'schemas': ['heptatorch.silu-f32.scientific-base.v1', 'heptatorch.silu-f32.scientific-records.v1'], 'files': 6604, 'scientific_bytes': 150304046, 'packet_index': {'bytes': 53267, 'sha256': '2a31cf63de6c2352d10983c7f96312e0eac372371830f89ae0e330e36a078ac4'}, 'packet_files': 246}, {'name': 'hard1008', 'namespace': 'nn_hard_activations1008_f32_v1', 'namespace_tree': '64e823d180d8dd8317a8f9948edc9bfd4ae4b599', 'manifest': {'bytes': 9744251, 'sha256': 'e5b40e2054466f56f00c752343445fde8f0cdee3755c5bfda04f734cb151b6b7'}, 'schemas': ['heptatorch.activation-scientific-manifest.v1'], 'files': 9152, 'scientific_bytes': 219998188, 'packet_index': {'bytes': 56461, 'sha256': '33bf7a17a70b6120f20350ff2d20ab5e504a3c6cd58404308c8254ce4da4ddd5'}, 'packet_files': 262}, {'name': 'mishselu752', 'namespace': 'nn_mish_selu752_f32_v1', 'namespace_tree': '6c1a3de4fee5355cd0b0486d913c278322949457', 'manifest': {'bytes': 6867737, 'sha256': '57da34c7dd7ab76601aec89674b0c33c5de883d7a4568d528b0cb0450401eb97'}, 'schemas': ['heptatorch.activation-scientific-manifest.v1'], 'files': 6876, 'scientific_bytes': 176226252, 'packet_index': {'bytes': 51734, 'sha256': '1e19156162ab549559e628d6f78f163ab7b1210d5a54400c47c08761bb73f955'}, 'packet_files': 240}], 'reader': {'path': '/var/tmp/HeptaTorch-silu-inplace-r37-handoff-v1/verify_saved.py', 'bytes': 18074, 'sha256': 'e00fd028963cffb6cffe121f4b1816f624d1432b7b45bf18357fb28b18eb0202'}, 'config': {'path': '/var/tmp/HeptaTorch-silu-inplace-r37-handoff-v1/config.json', 'bytes': 7438, 'sha256': '6fdc5e92817bdfa410640de404c56b478dd0ebe1d563ebba7fc494c4028b0109'}, 'handoff': {'path': '/var/tmp/HeptaTorch-silu-inplace-r37-handoff-v1/handoff.json', 'bytes': 16827, 'sha256': '0f7c42f07a74d9e6eb2d19ef8c91b6373b6f7d5a31e01077defc0794f2953047'}, 'original_saved_report': {'path': '/var/tmp/HeptaTorch-silu-inplace-r37-saved-verification-v1/report.json', 'bytes': 6484, 'sha256': '31cec81da75d8e8dbeb50f46bf59bb5b5590d53c1e905c1ce60ffe8e8a9d414a'}, 'original_archives': [{'all_original_member_bytes_and_modes_verified': True, 'files': 104212, 'manifest': {'bytes': 79969461, 'sha256': '624c9e00fb6923ac679e55def1a9a55a83a82160538cee9b95c66be48015e31e'}, 'member_order_exact': True, 'name': 'main', 'original_compressed_archive_bytes_equal_reconstructed': True, 'path': '/var/tmp/HeptaTorch-silu-inplace-r37-complete-originals-v1/complete-scientific-originals.tar.gz', 'pin': {'bytes': 442428777, 'sha256': 'b362f34a5ba0e34b38d25871d68a33e2ec46d8bdae6854e8f628b2d9e8de2ce9'}, 'schema': 'heptatorch.silu-inplace.complete-originals-manifest.r37.v1', 'scientific_bytes': 2682354996}, {'all_original_member_bytes_and_modes_verified': True, 'files': 25641, 'manifest': {'bytes': 17049952, 'sha256': '0d82677b4e21d346c39624ff6c7f0c6eb01693c8481bd28dc516dd83751a87a3'}, 'member_order_exact': True, 'name': 'origins', 'original_compressed_archive_bytes_equal_reconstructed': True, 'path': '/var/tmp/HeptaTorch-silu-inplace-r37-origin-capsule-v1/complete-scientific-originals.tar.gz', 'pin': {'bytes': 41253671, 'sha256': 'd8af14159b8f4dfa6855b273db291d268ea35af6e655bf717c79e9b45b329dae'}, 'schema': 'heptatorch.silu-inplace.frozen-origins-manifest.r37.v1', 'scientific_bytes': 400418473}], 'gzip_recipe': {'compresslevel': 1, 'filename': '', 'gid': 0, 'gname': '', 'manifest_mode': 384, 'member_mtime': 0, 'member_order': 'original_manifest_files_then_original_manifest', 'mtime': 0, 'tar_format': 'PAX_FORMAT', 'tar_mode': 'w|', 'uid': 0, 'uname': ''}, 'qualification': {'added_functions': 10, 'changed_old_functions': 10, 'current_functions': 3857, 'current_units': 32, 'grad_mode_cases': 136, 'hard_activations_cases': 1008, 'limits_unchanged': 14, 'mish_selu_cases': 752, 'new_reference_execution_for_regressions': False, 'original_policies_unchanged': True, 'parent_inverse_units': 31, 'prior_joint_native_sessions': 3896, 'prior_silu_native_sessions': 376, 'silu_inplace_cases': 1376, 'total_current_observer_cases': 3272, 'two_cold_compile_link_processes_each': 33, 'two_cold_objects_each': 32, 'unchanged_old_functions': 3837}, 'products': {'build': {'bytes': 51550, 'path': '/var/tmp/HeptaTorch-silu-inplace-f32-v1/native-view-lifetime-v2/cold-v1/native/build.json', 'sha256': 'f85ca845e7022b532451016d78016908a2d286284596162c03d6fa3b306dfecb'}, 'image': {'bytes': 14483456, 'path': '/var/tmp/HeptaTorch-silu-inplace-f32-v1/native-view-lifetime-v2/cold-v1/native/heptatorch', 'sha256': '41a2072179e4a8d1f9f3595bc86c6ff1daac46446a67fa7860e2d29c1f5a5f2a'}, 'manifest': {'bytes': 6874, 'path': '/var/tmp/HeptaTorch-silu-inplace-f32-v1/native-view-lifetime-v2/cold-v1/native/manifest.json', 'sha256': '82974a1683377919670c3d8b6e05560bbdd372cbb62400a77ae479614100a8ca'}, 'runtime': {'bytes': 12565382, 'path': '/var/tmp/HeptaTorch-silu-inplace-f32-v1/native-view-lifetime-v2/cold-v1/native/runtime.hepta', 'sha256': 'ba6a0ab8a5b9e31e4b25da429ebd76479991c8122c4ff99be667f876426bce9e'}}, 'observer_groups': [{'cases': 1376, 'compared_fields': 669654, 'complete_observer_and_frozen_compare_passed': True, 'frames': 166842, 'name': 'silu1376'}, {'cases': 136, 'compared_fields': 11946, 'complete_observer_and_frozen_compare_passed': True, 'frames': 4550, 'name': 'grad136'}, {'cases': 1008, 'compared_fields': 517416, 'complete_observer_and_frozen_compare_passed': True, 'frames': 93808, 'name': 'hard1008'}, {'cases': 752, 'compared_fields': 366352, 'complete_observer_and_frozen_compare_passed': True, 'frames': 70960, 'name': 'mishselu752'}], 'prior_wire_groups': [{'all_request_response_bytes_equal_frozen_originals': True, 'frames': 437388, 'name': 'joint3896', 'sessions': 3896}, {'all_request_response_bytes_equal_frozen_originals': True, 'frames': 35480, 'name': 'silu376', 'sessions': 376}], 'preserved_historical_failed_comparisons': [{'archive': 'main', 'cases': 688, 'failed': 680, 'full_original_report': {'bytes': 20354, 'sha256': 'aa43b11a81ebac41eab5b0609a8b1933bcf4d28c1f69979b6de241956b3c2337'}, 'passed': 8, 'path': 'records/silu_history/baseline-v1/compare-v1/report.json'}, {'archive': 'main', 'cases': 1376, 'failed': 216, 'full_original_report': {'bytes': 8666, 'sha256': 'a545571c0eb454fd887ea9b0c6c6c5f54718a01730c304e84a760218b1ba2fa0'}, 'passed': 1160, 'path': 'records/silu_history/candidate-factories-v2/compare-v1/report.json'}, {'archive': 'main', 'cases': 1376, 'failed': 132, 'full_original_report': {'bytes': 5558, 'sha256': 'e3bb40bf23240258a78d183629556ce592712a534e7dccb898d7914c9dee3f8c'}, 'passed': 1244, 'path': 'records/silu_history/candidate-factories-v3/compare-v1/report.json'}, {'archive': 'main', 'cases': 688, 'failed': 262, 'full_original_report': {'bytes': 8234, 'sha256': '49b6ca90f694a6fd364fc6198236a1ef530d34a3d1adf5616c05055393ee843f'}, 'passed': 426, 'path': 'records/silu_history/candidate-partial-v1/compare-v1/report.json'}, {'archive': 'main', 'cases': 136, 'failed': 16, 'full_original_report': {'bytes': 1288, 'sha256': '043ccd824855086b27eb2f62cdd8af18cabe8c999b1af1b2adf43628ab14c89d'}, 'passed': 120, 'path': 'records/silu_history/nograd-contract136-v1/compare-v1/report.json'}]}
def filepin(p):
 h=hashlib.sha256();n=0
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b);n+=len(b)
 return {'bytes':n,'sha256':h.hexdigest()}
def audit(event,args):
 if event in('subprocess.Popen','os.system','os.fork','os.forkpty','pty.spawn','socket.__new__','ctypes.dlopen')or event.startswith(('os.exec','os.posix_spawn')):raise AssertionError('archive restoration forbids '+event)
 if event=='import'and args and str(args[0]).split('.')[0]=='torch':raise AssertionError('archive restoration forbids Torch')
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--packet',required=True,type=Path);ap.add_argument('--parents-root',required=True,type=Path);ap.add_argument('--output',required=True,type=Path);a=ap.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 packet=a.packet.resolve(strict=True);parents=a.parents_root.resolve(strict=True);out=a.output.absolute();assert not out.is_relative_to(packet)and not out.is_relative_to(parents)
 out.mkdir(parents=True,exist_ok=False);started=time.monotonic();sys.addaudithook(audit)
 own=inspect_packet(packet);assert own['schema']=='heptatorch.silu-inplace1512.public-inputs.v1'
 traw,tph=read(packet/'transport.json');tr=json.loads(traw);assert tr['schema']=='heptatorch.silu-inplace1512.exact-gzip-transport.v1'
 for key in('archive','catalog','local_atoms','local_atom_bytes','shared_atoms','shared_atom_bytes','auxiliary_files'):assert tr[key]==SPEC[key]
 parent_atoms={};observed={};parent_reports=[]
 def watched(p,w=None):
  raw,ph=read(p,w);row={'path':str(p),**pin(raw),'physical':ph}
  if str(p)in observed:assert observed[str(p)]==row
  observed[str(p)]=row;return raw
 for p in SPEC['parents']:
  root=parents/p['name'];raw=watched(root/'manifest.json',p['manifest']);m=json.loads(raw)
  assert m['schema']in p['schemas']and len(m['files'])==p['files']and sum(r['bytes']for r in m['files'])==p['scientific_bytes']
  rr=json.loads(watched(root/'report.json'));assert rr['manifest']==p['manifest']
  if p['name']=='joint':
   assert rr['status']=='PASS_SELF_CONTAINED_COMPLETE_SCIENTIFIC_RESTORE'and rr['files']==96765 and rr['bytes']==2237663503 and rr['all_file_bytes_and_modes_verified']and rr['all_current_nine_physical_fields_unchanged']
  elif p['name']=='silu376':
   assert rr['status']=='PASS_COMPLETE_6604_SCIENTIFIC_FILES_AND_10_AUXILIARIES'and rr['files']==6604 and rr['bytes']==150304046 and rr['all_file_bytes_and_modes_verified']and rr['all_current_nine_physical_fields_unchanged']
  else:
   assert rr['status']=='PASS_COMPLETE_ORIGINAL_ACTIVATION_FILES_AND_INVENTORY_INVERSE'and rr['scope']==p['name']and rr['files']==p['files']and rr['scientific_bytes']==p['scientific_bytes']and rr['all_bytes_and_modes_verified']and rr['all_current_nine_physical_fields_unchanged']and rr['complete_original_inventory_inverse']
  for row in m['files']:
   sha=row['sha256'];assert re.fullmatch('[0-9a-f]{64}',sha)and type(row['bytes'])is int and row['bytes']>=0
   if sha in parent_atoms:assert parent_atoms[sha]['bytes']==row['bytes'];continue
   parent_atoms[sha]={'bytes':row['bytes'],'sha256':sha,'origin':p['name'],'path':str(root/'atoms'/sha)}
  parent_reports.append({'name':p['name'],'manifest':p['manifest'],'namespace_tree':p['namespace_tree'],'full_original_parent_restore_verified':True})
 packed=out/'scientific-atoms.tar.xz';parts=set();h=hashlib.sha256();total=0
 with packed.open('xb')as f:
  for row in tr['parts']:
   rel=safe(row['path']);assert rel not in parts;parts.add(rel);raw=watched(packet/rel,row);assert raw.endswith(b'\n')and b'\n'not in raw[:-1]
   b=base64.b64decode(raw[:-1],validate=True);assert pin(b)=={'bytes':row['decoded_bytes'],'sha256':row['decoded_sha256']}
   assert f.write(b)==len(b);h.update(b);total+=len(b)
  f.flush();os.fsync(f.fileno())
 assert {'bytes':total,'sha256':h.hexdigest()}==SPEC['archive']
 decoder=lzma.LZMADecompressor();expanded=0;maximum=SPEC['catalog']['bytes']+SPEC['local_atom_bytes']+2048*(SPEC['local_atoms']+1)+1048576
 with packed.open('rb')as f:
  while b:=f.read(65536):
   assert not decoder.eof;expanded+=len(decoder.decompress(b,max_length=1048576))
   while not decoder.needs_input and not decoder.eof:expanded+=len(decoder.decompress(b'',max_length=1048576))
   assert not decoder.unused_data and expanded<=maximum
 assert decoder.eof and not decoder.unused_data
 atoms=out/'atoms';atoms.mkdir();members=set();catalog=None;specs={}
 with tarfile.open(packed,'r:xz')as tf:
  for member in tf:
   name=safe(member.name);assert member.isfile()and member.mode==0o600 and name not in members;members.add(name);raw=tf.extractfile(member).read();assert len(raw)==member.size
   if name=='catalog.json':
    assert len(members)==1 and pin(raw)==SPEC['catalog'];save(out/name,raw);catalog=json.loads(raw)
    assert catalog['schema']=='heptatorch.silu-inplace1512.complete-gzip-shared-atoms.v1'
    assert catalog['original_reader_unchanged']==SPEC['reader']and catalog['config_unchanged']==SPEC['config']
    assert catalog['original_compressed_archives_recoverable']and catalog['historical_physical_identity_preserved_only_as_data']and catalog['source_paths_not_repopulated']
    assert catalog['new_native_Torch_compiler_execution']is False and catalog['private_operator_SDK_included']is False and catalog['all17_full_contract_gates_remain_open']and catalog['default_promoted']is False and catalog['full_PyTorch_rewrite_complete']is False
    assert catalog['parents']==[{k:p[k]for k in('name','namespace','namespace_tree','manifest','files','scientific_bytes')}for p in SPEC['parents']]
    assert catalog['archives']==SPEC['original_archives']and catalog['gzip_recipe']==SPEC['gzip_recipe']
    for row in catalog['atoms']:
     sha=row['sha256'];assert re.fullmatch('[0-9a-f]{64}',sha)and sha not in specs and type(row['bytes'])is int and row['bytes']>=0
     if row['origin']=='this_packet':assert sha not in parent_atoms
     else:
      parent=parent_atoms[sha];assert row['origin']==parent['origin']and row['bytes']==parent['bytes']
     specs[sha]=row
    local=[r for r in specs.values()if r['origin']=='this_packet'];shared=[r for r in specs.values()if r['origin']!='this_packet']
    assert len(local)==SPEC['local_atoms']and len(shared)==SPEC['shared_atoms']and sum(r['bytes']for r in local)==SPEC['local_atom_bytes']and sum(r['bytes']for r in shared)==SPEC['shared_atom_bytes']
    assert len(catalog['auxiliary'])==SPEC['auxiliary_files']and len({safe(r['path'])for r in catalog['auxiliary']})==SPEC['auxiliary_files']
   else:
    assert catalog is not None and name.startswith('atoms/')and re.fullmatch('[0-9a-f]{64}',name[6:])
    row=specs[name[6:]];assert row['origin']=='this_packet'and pin(raw)=={k:row[k]for k in('bytes','sha256')};save(atoms/name[6:],raw)
 assert catalog is not None and members=={'catalog.json'}|{'atoms/'+r['sha256']for r in local}
 atom_seen={};needed={}
 def atom(row):
  sha=row['sha256'];spec=specs[sha];assert spec['bytes']==row['bytes']
  path=atoms/sha if spec['origin']=='this_packet'else Path(parent_atoms[sha]['path'])
  raw=watched(path,row);atom_seen[sha]=True
  if sha in needed:assert needed[sha]==row['bytes']
  needed[sha]=row['bytes'];return raw
 archives=[];archive_outputs=[];new_files=[]
 for arc in catalog['archives']:
  raw=atom(arc['manifest']);manifest=json.loads(raw);assert manifest['schema']==arc['schema']and manifest['historical_physical_identity_preserved_as_data_only']and manifest['source_paths_not_repopulated']
  rows=manifest['files'];assert len(rows)==arc['files']and sum(r['bytes']for r in rows)==arc['scientific_bytes']
  by={'records/'+safe(r['path']):r for r in rows};assert len(by)==len(rows)
  for row in rows:
   assert Path(row['source']).is_absolute()and type(row['mode'])is int and 0<=row['mode']<=0o777 and set(row['physical'])==set(FIELDS)and all(type(v)is str for v in row['physical'].values())
   assert stat.S_IMODE(int(row['physical']['st_mode']))==row['mode']and int(row['physical']['st_size'])==row['bytes']
  save(out/'manifests'/(arc['name']+'.json'),raw);archive=out/'reconstructed'/(arc['name']+'.tar.gz');archive.parent.mkdir(exist_ok=True)
  with archive.open('xb')as f:
   with gzip.GzipFile(filename='',mode='wb',compresslevel=1,fileobj=f,mtime=0)as gz:
    with tarfile.open(fileobj=gz,mode='w|',format=tarfile.PAX_FORMAT)as tf:
     for row in rows:
      b=atom(row);ti=tarfile.TarInfo('records/'+row['path']);ti.size=len(b);ti.mode=row['mode'];ti.uid=ti.gid=0;ti.mtime=0;tf.addfile(ti,io.BytesIO(b))
     ti=tarfile.TarInfo('manifest.json');ti.size=len(raw);ti.mode=0o600;ti.uid=ti.gid=0;ti.mtime=0;tf.addfile(ti,io.BytesIO(raw))
   f.flush();os.fsync(f.fileno())
  archive.chmod(0o600);assert filepin(archive)==arc['pin'];before=physical(archive);seen=set();order=[]
  with tarfile.open(archive,'r|gz')as tf:
   for member in tf:
    name=safe(member.name);assert member.isfile()and name not in seen and member.uid==member.gid==0 and member.mtime==0 and member.uname==member.gname==''
    b=tf.extractfile(member).read();assert len(b)==member.size;seen.add(name);order.append(name)
    if name=='manifest.json':assert b==raw and member.mode==0o600
    else:row=by[name];assert member.mode==row['mode']and b==atom(row)
  assert order==list(by)+['manifest.json']and physical(archive)==before and filepin(archive)==arc['pin']
  archive_outputs.append({'path':str(archive),**arc['pin'],'physical':before})
  archives.append({'name':arc['name'],'archive':arc['pin'],'manifest':arc['manifest'],'files':arc['files'],'members':len(seen),'scientific_bytes':arc['scientific_bytes'],'all_member_bytes_modes_order_verified':True,'whole_compressed_original_bytes_reconstructed':True})
  print(json.dumps({'phase':'exact-original-gzip-restored',**archives[-1]},sort_keys=True),flush=True)
 for row in catalog['auxiliary']:
  raw=atom(row);p=out/'auxiliary'/safe(row['path']);save(p,raw);p.chmod(row['mode']);again,ph=read(p,row);assert again==raw and stat.S_IMODE(int(ph['st_mode']))==row['mode']
  new_files.append({'path':str(p),**pin(raw),'physical':ph})
 assert set(atom_seen)==set(specs)and needed=={sha:r['bytes']for sha,r in specs.items()}
 for row in observed.values():assert read(Path(row['path']),row)[1]==row['physical']
 for row in new_files:assert read(Path(row['path']),row)[1]==row['physical']
 for row in archive_outputs:assert physical(Path(row['path']))==row['physical']and filepin(Path(row['path']))=={k:row[k]for k in('bytes','sha256')}
 assert read(packet/'transport.json')==(traw,tph);recheck_packet(packet,own)
 identities=save(out/'current-observations.json',{'inputs_and_used_atoms':list(observed.values()),'auxiliary':new_files,'exact_archives':archive_outputs,'historical_identities_are_not_copy_identities':True})
 report={'status':'PASS_BOTH_EXACT_ORIGINAL_GZIP_ARCHIVES_ALL_129853_FILES_AND_ALL_AUXILIARIES','files':sum(r['files']for r in archives),'scientific_bytes':sum(r['scientific_bytes']for r in archives),'archives':archives,'auxiliary_files':len(new_files),'local_atoms':len(local),'shared_atoms':len(shared),'catalog':SPEC['catalog'],'archive':SPEC['archive'],'full_parent_restore_reports':parent_reports,'all_checked_input_atom_auxiliary_archive_bytes_nine_fields_unchanged':True,'verified_current_observation_scope':['packet_and_parent_inputs_and_used_atoms', 'restored_auxiliaries', 'reconstructed_original_archives'],'current_observations':identities,'original_reader_unchanged':SPEC['reader'],'config_unchanged':SPEC['config'],'zlib_runtime':zlib.ZLIB_RUNTIME_VERSION,'new_native_Torch_compiler_execution':False,'all17_full_contract_gates_remain_open':True,'full_PyTorch_rewrite_complete':False,'seconds':time.monotonic()-started}
 save(out/'report.json',report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()
