"""Capture every file of three completed common2662 suites and both complete source libraries."""
import base64,hashlib,io,json,lzma,stat,subprocess,sys,tarfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
OUT=Path('/data/heptatorch-26f138-cat4-logical147-metadata10-complete-physical-v2')
SOURCE='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
IMAGE='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def whole(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary unique original file '+str(p))
 raw=p.read_bytes();z=p.lstat();need(len(raw)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns','st_nlink')),'stable full original file '+str(p))
 return raw,dict(**pin(raw),mode=stat.S_IMODE(a.st_mode))
def save(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 p.chmod(mode)
def terminal(r):
 s=r['status'];need(s['state']=='succeeded' and s['exit_code']==0 and s['output_complete'] and s['output_durable'] and s['terminal_publication_confirmed'] and not s['timed_out'],'actual complete outer success')
 for stream in ('stdout','stderr'):
  off=0
  for item in r.get('chunks',[r.get('streams')]):
   row=item[stream];b=bytes.fromhex(row['bytes_hex']);need(row['offset']==off and row['next_offset']==off+len(b) and b.decode()==row['text'],'every exact original stream byte');off=row['next_offset']
  need(row['eof'] and off==row['size']==s['log_bytes'][stream]['seen']==s['log_bytes'][stream]['stored'] and s['log_synced'][stream] and not s['log_truncated'][stream] and s['log_errors'][stream] is None,'complete original stream and EOF')
 need(s['log_bytes']['stderr']['seen']==0,'original empty stderr')
def main():
 args=json.loads((HERE/'input.json').read_bytes())
 need(set(args['controllers'])=={'cat4','logical147','metadata10'},'all three actual suite authorities')
 for row in args['controllers'].values():terminal(row)
 OUT.mkdir();package=OUT/'package';package.mkdir()
 roots=args['roots'];raw_files={};files={};places={};censuses={}
 for label,entry in roots.items():
  root=Path(entry['path']);local={}
  for p in sorted(root.rglob('*')):
   a=p.lstat()
   if stat.S_ISDIR(a.st_mode):continue
   raw,identity=whole(p);relative=p.relative_to(root).as_posix();name=label+'/'+relative
   local[relative]=identity;files[name]=identity;raw_files[name]=raw;places[name]=p
  need(len(local)==entry['expected_files'],'exact original physical file census '+label);censuses[label]=local
  print(json.dumps(dict(event='COMPLETE_ORIGINAL_TREE_READ',label=label,files=len(local),bytes=sum(x['bytes'] for x in local.values()))),flush=True)
 need(len(files)==3213,'all3213 original physical files including both complete source libraries')
 specs={'cat4':dict(cases=4,frames=4,owners=8,owner_bytes=8038976,pure_files=84,suite_status='PASS_FULL_ORIGINAL_CAT4_AND_COMPLETE_RAW_NUMERICAL_OWNER_READBACK_ON_EXACT2662',pure_status='PASS_COMPLETE_ORIGINAL_CAT4_RAW_NUMERICAL_AND_OWNER_READBACK_ON_EXACT2662'),
  'logical147':dict(cases=147,frames=3141,owners=273,owner_bytes=191882128,pure_files=1026,suite_status='PASS_FULL_ORIGINAL_LOGICAL147_AND_COMPLETE_CAPTURED_RAW_REPLAY_ON_EXACT2662',pure_status='PASS_COMPLETE_LOGICAL147_REFERENCE_RAW_FRAMES_AND_CAPTURED_OWNERS'),
  'metadata10':dict(cases=10,frames=791,owners=176,owner_bytes=170214144,pure_files=266,suite_status='PASS_FULL_ORIGINAL_METADATA10_AND_COMPLETE_RAW_NUMERICAL_OWNER_READBACK_ON_EXACT2662',pure_status='PASS_COMPLETE_ORIGINAL_METADATA10_RAW_NUMERICAL_AND_OWNER_READBACK_ON_EXACT2662')}
 owners={};outcomes={};essential={}
 for name,spec in specs.items():
  suite=json.loads(raw_files[name+'/report.json']);pure=json.loads(raw_files[name+'/pure/report.json']);actual=json.loads(raw_files[name+'/original/report.json'])
  for suffix in ['report.json','pure/report.json','original/report.json']:
   b=raw_files[name+'/'+suffix];j=json.loads(b);essential[name+'/'+suffix]=dict(**pin(b),status=j['status'])
  for j in [suite,pure]:need(j['source_sha256']==SOURCE and j['native_sha256']==IMAGE,'same actual common2662 image')
  need(suite['status']==spec['suite_status'] and pure['status']==spec['pure_status'],'same actual completed finite suite scope')
  counts=suite['original_qualifier_result'];need(counts==pure['original_qualifier_result'] and counts['cases']==spec['cases'] and counts['frames']==spec['frames'],'whole original numerical and pure count join')
  for key,suffix in [('original_report','original/report.json'),('pure_report','pure/report.json')]:
   need({k:suite[key][k] for k in ['bytes','sha256']}==pin(raw_files[name+'/'+suffix]),'complete outer report identity join')
  need(suite['all_inputs_unchanged'] and pure['all_original_files_and_modes_unchanged'] and pure['native_executed'] is False and pure['Torch_executed'] is False,'original pure execution scope and entire input custody')
  group={}
  for filename,packed in raw_files.items():
   if not filename.startswith(name+'/original/') or not filename.endswith('.owner.xz'):continue
   decoder=lzma.LZMADecompressor();raw=decoder.decompress(packed);identity=pin(raw)
   need(decoder.eof and not decoder.unused_data,'every complete Owner XZ CRC and exact EOF')
   if name!='cat4':need(Path(filename).name==identity['sha256']+'.owner.xz','original content-addressed captured Owner')
   group[filename]=identity;owners[filename]=identity
  need(len(group)==spec['owners'] and sum(x['bytes'] for x in group.values())==spec['owner_bytes'],'all original complete Owner logical bytes')
  if name=='logical147':
   need(pure['complete_original_files']==spec['pure_files'] and pure['totals']['owners']==273 and pure['totals']['owner_logical_bytes']==spec['owner_bytes'] and pure['totals']['rollback_pairs']==47 and pure['every_native_frame_has_both_Owner_endpoints'] is False,'entire original Logical147 finite pure scope')
   declared={name+'/original/native/'+row['folder']+'/'+digest+'.owner.xz':identity for row in pure['sessions'] for digest,identity in row['owners'].items()}
   need(declared==group,'all declared original Logical147 complete Owner identities')
  else:
   need(pure['complete_files_read']==spec['pure_files'] and pure['complete_captured_Owner_archives']==spec['owners'] and pure['complete_captured_Owner_logical_bytes']==spec['owner_bytes'],'all original pure physical populations')
   if name=='metadata10':
    declared={name+'/original/'+row['path']:{k:row[k] for k in ['bytes','sha256']} for row in pure['complete_captured_Owner_inventory']}
    need(declared==group and pure['every_frame_Owner_endpoints_captured'] is False and counts['gradient_version_offsets_applied'] is False,'all Metadata10 Owners and original unshifted gradient versions')
   else:need(pure['every_frame_Owner_endpoints_captured'] and counts['original_success_cases']==3 and counts['expanded_capacity_controls']==1 and counts['original_failure_reference_reclassified'] is False,'Cat4 exact three original successes and separate capacity control')
  outcomes[name]=dict(suite_status=suite['status'],pure_status=pure['status'],actual_original_report_status=actual['status'],counts=counts,owner_files=len(group),owner_logical_bytes=spec['owner_bytes'],
   original_scope=pure.get('pure_scope',pure.get('scope')),every_native_frame_has_both_Owner_endpoints=(name=='cat4'),actual_authority=args['controllers'][name]['status'],
   suite_report=pin(raw_files[name+'/report.json']),pure_report=pin(raw_files[name+'/pure/report.json']))
 need(len(owners)==457 and sum(x['bytes'] for x in owners.values())==370135248,'all457 complete captured Owners')
 archive=OUT/'complete.tar.xz'
 with lzma.LZMAFile(archive,'wb',preset=1) as compressed:
  with tarfile.open(fileobj=compressed,mode='w|',format=tarfile.PAX_FORMAT) as tar:
   for name,raw in sorted(raw_files.items()):
    item=tarfile.TarInfo(name);item.size=len(raw);item.mode=files[name]['mode'];item.mtime=0;item.uid=item.gid=0;item.uname=item.gname='';tar.addfile(item,io.BytesIO(raw))
 packed=archive.read_bytes();parts=[]
 for i,off in enumerate(range(0,len(packed),7340032)):
  name='complete.tar.xz.part-%03d.bin'%i;b=packed[off:off+7340032];save(package/name,b);parts.append(dict(name=name,**pin(b)))
 manifest=dict(schema='heptatorch.common2662.complete-cat4-logical147-metadata10-archive.v1',complete_files=len(files),complete_bytes=sum(x['bytes'] for x in files.values()),
  files=files,archive=pin(packed),parts=parts,complete_Owner_archive_files=owners,complete_Owner_logical_bytes=370135248,outcomes=outcomes,
  essential_original_reports=essential,original_roots={k:v['path'] for k,v in roots.items()},complete_original_source_libraries=dict(original_basis=782,logical_library=788),
  external_build_and_private_installations_embedded=False,all_original_terminals_preserved=True,numerical_requalification_claimed=False,full_project_status='HOLD')
 b=enc(manifest);save(package/'manifest.json',b)
 original=(HERE/'original-restore.py.template').read_bytes();template=(HERE/'restore.py.template').read_bytes();inverse=json.loads((HERE/'restore-source-inverse.json').read_bytes())
 need(pin(original)==inverse['original'] and pin(template)==inverse['derived_template'],'whole predecessor and current restore template')
 text=original.decode()
 for e in inverse['edits']:need(text.count(e['before'])==e['count'] and e['after'] not in text,'whole counted restore transition');text=text.replace(e['before'],e['after'])
 need(text.encode()==template,'entire current restore template equality')
 for e in reversed(inverse['edits']):need(text.count(e['after'])==e['count'],'whole reverse restore transition');text=text.replace(e['after'],e['before'])
 need(text.encode()==original,'entire original restore template recovered')
 save(package/'restore.py',template.decode().replace('__MANIFEST_SHA__',pin(b)['sha256']).encode())
 for name in ['produce.py','restore_no_original.py','original-restore.py.template','restore-source-inverse.json','README.md','source-stage.json','controller-source-inverse.json']+sorted(p.name for p in HERE.glob('predecessor-v1-*')):
  save(package/name,(HERE/name).read_bytes())
 save(package/'actual-suite-terminals.json',enc(args['controllers']));save(package/'selection.json',enc(dict(roots=roots,whole_original_censuses=censuses)))
 command=[sys.executable,'-I','-S','-B',str(package/'restore_no_original.py'),'--package',str(package),'--output',str(OUT/'capture-restored')]
 child=subprocess.run(command,capture_output=True,timeout=1800);save(package/'capture-restore.stdout',child.stdout);save(package/'capture-restore.stderr',child.stderr)
 need(child.returncode==0 and not child.stderr,'independent portable whole restore succeeds with no original tree reads')
 proof=json.loads((OUT/'capture-restored/restore-no-original-observed.json').read_bytes())
 need(proof['complete_files']==len(files) and proof['complete_bytes']==manifest['complete_bytes'] and proof['complete_Owner_archives']==457 and proof['complete_Owner_logical_bytes']==370135248 and not proof['original_roots_read_attempts'],'every original byte and457 complete logical Owners restored')
 for label,census in censuses.items():
  root=Path(roots[label]['path']);need(sorted(p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file())==sorted(census),'complete unchanged original input census')
 for name,identity in files.items():need(whole(places[name])==(raw_files[name],identity) and whole(OUT/'capture-restored'/name)==(raw_files[name],identity),'every original and restored byte and mode equal')
 save(package/'capture-restore-observed.json',enc(proof))
 verification=dict(status='PASS_COMPLETE3213_ORIGINAL_FILES_AND457_OWNER_ARCHIVES_CAPTURE_AND_PORTABLE_RESTORE',complete_files=len(files),complete_bytes=manifest['complete_bytes'],complete_Owner_archives=457,complete_Owner_logical_bytes=370135248,
  archive=manifest['archive'],manifest=pin((package/'manifest.json').read_bytes()),restore_argv=command,restore_exit=child.returncode,restore_stdout=pin(child.stdout),restore_stderr=pin(child.stderr),
  every_original_byte_mode_and_census_unchanged=True,original_roots_read_attempts=proof['original_roots_read_attempts'],preserved_actual_outcomes=outcomes,numerical_qualification_executed=False,native_executed=False,Torch_executed=False,full_project_status='HOLD')
 save(package/'capture-verification.json',enc(verification));selection={p.name:whole(p)[1] for p in sorted(package.iterdir())}
 save(OUT/'package-selection.json',enc(dict(files=selection,verification=verification)))
 print(json.dumps(dict(status=verification['status'],files=len(files),bytes=manifest['complete_bytes'],owners=457,owner_bytes=370135248,archive=manifest['archive'],package_files=len(selection),package_selection=pin((OUT/'package-selection.json').read_bytes()))),flush=True)
if __name__=='__main__':main()
