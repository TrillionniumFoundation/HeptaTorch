#!/usr/bin/env python3
"""Fresh mean-source lineage and canonical inverse; no owner or numerical credit."""
import argparse,hashlib,json,re,runpy,shutil,sys,time,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
UPSTREAM=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-numeric-source33-pair-v1')
MEAN=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-f64-mean-ad-v1')
MIDDLE_ROOT=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-numeric-clone-release-recovery-v1/basis/candidate/tools/current_runtime/source')
NEW='6c5e734a3821ffae4b55b0b5e94e83e355785accb488b55415232ec007ca1ba1'
BASE='36e91ef9c68841ced1b990c5408b280c41ecede770f32f0314c5f42daf7081f5'
MIDDLE='d6669f15cb2d25234434ff8ba48c1bcd2339d5c814adedbf8c528eccaafa2a53'
OLD='0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3'
CANONICAL='aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c'
MANIFEST='2a06a8219a49ebb93b2bb6bf4880e7fcfbd87dabc808d0e8d03f27c6cc6c2a2e'
PROFILE='d75761abd9181d5103feea56ca3da40999b595733ffb78c5fbdc79fe60f898fb'
PAIR='d691c7ac404aab77f9f5711993e5c8b4b298f903c72c02a5097fff1c261a5b98'
BINDER='b20462792246e387d1ba3afa8c8ee85925f201dae6c4aac96c5cd8764a41a115'
BUILDER='7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
OLD_TRANSITION='bea53bfd8001378af7d468973c709e238c6a327199820ca20de15b8df8294c90'
UPSTREAM_COMMIT='8e5451ccd4cc55ebbbaf82a459246662bc780e82'
UPSTREAM_MANIFEST='e7bf5455b1ebb43887f51f4684277c6e76b26900d05ba08de48bafa35a7e62cb'
assert hashlib.sha256((HERE/'admit_current_pair.py').read_bytes()).hexdigest()==BINDER
util=runpy.run_path(str(HERE/'admit_current_pair.py'),run_name='source_lineage_helpers')
sha,enc,need,Inputs,physical=[util[k] for k in ('sha','encoded','need','Inputs','physical')]
def put(path,raw,mode=0o644):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb') as f:f.write(raw)
 path.chmod(mode)
 need(path.read_bytes()==raw,'whole output bytes')
def module(path,raw,name):
 obj=types.ModuleType(name);obj.__file__=str(path)
 exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),obj.__dict__)
 return obj
def one(raw,before,after):
 need(raw.count(before)==1,'one complete body or envelope anchor')
 return raw.replace(before,after,1)
def definitions(raw):
 matches=list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n',raw,re.M|re.S))
 result={m[1].decode():m[0] for m in matches}
 need(len(matches)==len(result) and raw.split(b'\n',1)[0]+b'\n'+b''.join(result.values())==raw,'complete ordered source population')
 return result
RELEASE={
 'typedclone2711_previous_tensor_row_release':('2f67ed2e756be6dcd0e4c8d8a6f870f63ac66d9de2f3b8067093980bb442f558','6cf896a14bb2f4915196c53170890aecabf88a52f14744f7bc448c78afe29a8b'),
 'graph_collect_since':('0ce7ac90003ece9dc86a1c3ac92fa14be860c3760740618281952fa66367acde','93d4f5b333a0407dc2a31a0cfc5aa7b20120864e5b96a67200472e8053eb1db3')}
RESHAPE_GIT={
 ('before','to_command'):'c38b085f36d434ce7ea3c49072fd4def17a3d881',
 ('before','shape_alias'):'5849a99f896b6e68efe3cdcdafa60028442bddb5',
 ('after','to_command'):'9603c76419d28e17bb54deda57cd64e7fc3364fa',
 ('after','shape_alias'):'c4a992598a6e4e0cdfced7e7d127503216706f9e'}
def main():
 parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--output',type=Path,required=True)
 parser.add_argument('--other-writes-reserve-bytes',type=int,required=True);a=parser.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,'run -I -S -B')
 need(a.other_writes_reserve_bytes>=0,'explicit nonnegative concurrent writing budget')
 free_start=shutil.disk_usage(HERE).free
 need(free_start>=100000000+26000000+a.other_writes_reserve_bytes,'100 MB minimum reserve plus26 MB lineage outputs and the confirmed concurrent writing budget')
 a.output.mkdir(parents=True,exist_ok=False)
 started=time.monotonic();inputs=Inputs();copies={};published={}
 report=dict(schema='heptatorch.source33.mean-complete-source-lineage.v1',status='RUNNING',source_sha256=NEW,
  source33_qualified=False,owner_domains_qualified=False,original35_qualified=False,numerical_qualification_transferred=False,
  native_executed=False,compiler_executed=False,Torch_executed=False,default_modified=False,full_pytorch_rewrite_complete=False)
 try:
  inputs.bind(Path(__file__).resolve());inputs.bind(HERE/'admit_current_pair.py',BINDER)
  inventory_raw=inputs.bind(UPSTREAM/'archive/originals.json',UPSTREAM_MANIFEST);inventory=json.loads(inventory_raw)
  need(inventory['file_count']==439 and len(inventory['files'])==439,'complete published upstream original inventory')
  index={r['path']:r for r in inventory['files']}
  def bind(path,expected=None):
   path=Path(path);raw=inputs.bind(path,expected)
   if path.is_relative_to(UPSTREAM):
    rel=path.relative_to(UPSTREAM).as_posix();need(rel in index,'upstream input must be fully present in published original archive')
    row=index[rel]
    need(len(raw)==row['bytes'] and sha(raw)==row['sha256'] and physical(path)['mode']==row['mode'],'full published input bytes and mode')
    published[rel]=dict(commit=UPSTREAM_COMMIT,namespace='tools/current_runtime/b8c3_source33_pair_v1',archive_member=rel,
     bytes=len(raw),sha256=sha(raw),mode=row['mode'],current_physical=physical(path))
   return raw
  def take(path,relative,expected=None):
   raw=bind(path,expected);dest=a.output/'inputs'/relative;mode=physical(Path(path))['mode'];put(dest,raw,mode)
   copies[relative]=dict(original_path=str(path),bytes=len(raw),sha256=sha(raw),mode=mode,copy_physical=physical(dest))
   return raw
  pair=json.loads(bind(HERE/'pair-admission/report.json',PAIR));profile_raw=bind(HERE/'pair-admission/actual-profile.json',PROFILE);profile=json.loads(profile_raw)
  need(pair['status']=='PASS_ORIGINAL_STRICT_READER_AND_66_COMPLETE_PRODUCT_PAIRS_ONLY' and pair['source_sha256']==NEW
   and pair['complete_equal_product_pairs']==66,'new physical pair, no predecessor qualification transfer')
  current_root=HERE/'candidate/tools/current_runtime/source';base_root=UPSTREAM/'candidate/tools/current_runtime/source'
  old_root=UPSTREAM/'source-inverse/inputs/old';old_admission=UPSTREAM/'source-inverse/inputs/old-admission'
  current=bind(current_root/'runtime.hepta',NEW);base=bind(base_root/'runtime.hepta',BASE)
  middle=bind(UPSTREAM/'source-inverse/inputs/middle/runtime.hepta',MIDDLE);original=bind(old_root/'runtime.hepta',OLD)
  canonical=bind(UPSTREAM/'source-inverse/inputs/canonical800.hepta',CANONICAL)
  need(tuple(map(len,(current,base,middle,original,canonical)))==(11909085,11903854,11888527,11882484,2664217),'five complete source byte denominators')
  delta_meta=json.loads(take(MEAN/'delta-v4/source-change.json','mean/source-change.json','1eebacd8b2656cee595c70042bc20ea496a0d3dd4d119ea8b699072bd2dfb1ec'))
  take(MEAN/'source/materialize.py','mean/materialize.py','d201ee1735820aecb3f1ed0a3e492a6ae7c7000b4791c9278ec6fd0091fcf547')
  need(delta_meta['basis_source_sha256']==BASE and delta_meta['result_source_sha256']==NEW and delta_meta['added_functions']==0,'exact four-body increment envelope')
  mean=[]
  for row in delta_meta['changes']:
   name=row['function'];bodies=[]
   for phase in ('before','after'):
    entry=row[phase];rel=Path(entry['path']);need(not rel.is_absolute() and '..' not in rel.parts,'contained mean body')
    raw=take(MEAN/'delta-v4'/rel,'mean/'+rel.as_posix(),entry['sha256'])
    need(len(raw)==entry['bytes'] and definitions(b'hia-asm.v1 hepta.hia.program.v8 proof\n'+raw)=={name:raw},'one whole mean body')
    bodies.append(raw)
   mean.append((name,*bodies))
  need([n for n,_,_ in mean]==['reduce','f64ad_backward','f64ad_node_valid','typedclone2711_previous_tensor_row_release'],'exact four-body order')
  inverse=current
  for _,before,after in reversed(mean):inverse=one(inverse,after,before)
  need(inverse==base,'whole 6c5e inverse equals full36e91')
  forward=base
  for _,before,after in mean:forward=one(forward,before,after)
  need(forward==current,'whole36e91 forward equals full6c5e')
  release=[]
  for name,digests in RELEASE.items():
   bodies=[]
   for phase,digest in zip(('before','after'),digests,strict=True):
    raw=bind(UPSTREAM/'source-inverse/inputs/release'/('bodies-'+phase)/(name+'.hepta'),digest)
    need(definitions(b'hia-asm.v1 hepta.hia.program.v8 proof\n'+raw)=={name:raw},'one full lifetime body');bodies.append(raw)
   release.append(tuple(bodies))
  inverse=base
  for before,after in reversed(release):inverse=one(inverse,after,before)
  need(inverse==middle,'whole36e91 inverse equals d666')
  forward=middle
  for before,after in release:forward=one(forward,before,after)
  need(forward==base,'whole d666 forward equals36e91')
  shape={'before':{},'after':{}}
  for (phase,name),oid in RESHAPE_GIT.items():
   raw=bind(UPSTREAM/'source-inverse/inputs/reshape'/('bodies-'+phase)/(name+'.hepta'))
   need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==oid,'full published reshape body');shape[phase][name]=raw
  helper=bind(UPSTREAM/'source-inverse/inputs/reshape/f64reshape_alias_v1.hepta','ce6f9ad49f8d704c537cc8943ff1290908e106991221254fd0d651929595e62d')
  need(middle.endswith(helper) and middle.count(helper)==1,'one complete appended helper')
  inverse=middle[:-len(helper)]
  for name in reversed(tuple(shape['before'])):inverse=one(inverse,shape['after'][name],shape['before'][name])
  need(inverse==original,'whole d666 inverse equals0613')
  forward=original
  for name in shape['before']:forward=one(forward,shape['before'][name],shape['after'][name])
  need(forward+helper==middle,'whole0613 forward equals d666')
  od,md,bd,nd=map(definitions,(original,middle,base,current))
  changed=sorted(n for n in od if od[n]!=nd.get(n));added=sorted(set(nd)-set(od))
  need(tuple(map(len,(od,md,bd,nd)))==(3747,3748,3748,3748)
   and sorted(n for n in bd if bd[n]!=nd[n])==sorted(n for n,_,_ in mean)
   and changed==['f64ad_backward','f64ad_node_valid','graph_collect_since','reduce','shape_alias','to_command','typedclone2711_previous_tensor_row_release']
   and added==['f64reshape_alias_v1'] and list(nd)==list(od)+added,'complete current changed/added function population and order')
  old_manifest=json.loads(bind(old_root/'manifest.json','4883fdc2533aed20be59469e994df3fa772f1aceaab243fa073f5dc2069e71d1'))
  mid_manifest=json.loads(bind(UPSTREAM/'source-inverse/inputs/middle/manifest.json','e63ac98b67b684c4459c64e254f65996a6365eeff3ef0868faa3ad921ed09052'))
  base_manifest=json.loads(bind(base_root/'manifest.json','909931b2fcb111a87ceabab1b7dce4b19f1101d629e1d751e9dc15db5a1bfdc5'))
  new_manifest=json.loads(bind(current_root/'manifest.json',MANIFEST))
  need(len(old_manifest['units'])==len(mid_manifest['units'])==len(base_manifest['units'])==len(new_manifest['units'])==31,'four full ordered31-unit inventories')
  headers={m[1].decode():m.group().split(b' entry(')[0]+b' external()\n' for m in re.finditer(
   rb'^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n',middle,re.M)}
  builder_path=HERE/'candidate/tools/current_runtime/build.py';builder=module(builder_path,bind(builder_path,BUILDER),'unchanged_source_builder')
  parsed_current=builder.parse_source(current)
  units=[];changed_units=[];mean_changed_units=[];added_imports={};base_calls=current_calls=0
  for ou,mu,bu,nu in zip(old_manifest['units'],mid_manifest['units'],base_manifest['units'],new_manifest['units'],strict=True):
   need(ou['name']==mu['name']==bu['name']==nu['name'] and ou['path']==mu['path']==bu['path']==nu['path'],'exact unit location and order')
   rel=Path(ou['path']);need(not rel.is_absolute() and '..' not in rel.parts,'contained unit path')
   old_raw=bind(old_root/rel,ou['sha256'])
   mid_raw=take(MIDDLE_ROOT/rel,'middle-units/'+rel.name,mu['sha256'])
   base_raw=bind(base_root/rel,bu['sha256']);new_raw=bind(current_root/rel,nu['sha256'])
   replayed=old_raw
   for name in shape['before']:
    if shape['before'][name] in replayed:replayed=one(replayed,shape['before'][name],shape['after'][name])
   if shape['before']['shape_alias'] in old_raw:
    export=re.search(rb'^exports\(([^\n]*)\)\n',replayed,re.M);need(export is not None,'reshape export envelope')
    replayed=one(replayed,export.group(),b'exports('+export[1]+b',f64reshape_alias_v1)\n')+helper
   if replayed!=old_raw:
    declared=set(re.findall(rb'^fn ([A-Za-z_][A-Za-z_0-9]*)\(',replayed,re.M))
    called=set(re.findall(rb'\{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}',replayed))
    export=re.search(rb'^exports\([^\n]*\)\n',replayed,re.M)
    imports=b''.join(headers[n.decode()] for n in sorted(called-declared))
    replayed=replayed[:export.end()]+imports+replayed[export.end():]
   need(replayed==mid_raw,'whole original reshape unit replay: '+ou['name'])
   for before,after in release:
    if before in replayed:replayed=one(replayed,before,after)
   need(replayed==base_raw,'whole original lifetime unit replay: '+ou['name'])
   parsed_base=builder.parse_source(base_raw,unit=True)
   base_calls+=sum(name.decode() not in parsed_base['definitions'] for body in parsed_base['definitions'].values() for name in builder.CALL.findall(body))
   for _,before,after in mean:replayed=replayed.replace(before,after)
   calls=set()
   for name in parsed_base['definitions']:
    match=re.search(rb'^fn '+name.encode()+rb'\([^\n]*entry\(',replayed,re.M)
    need(match is not None,'actual local body header')
    end=replayed.index(b'\nend\n',match.start())+5
    calls.update(target.decode() for target in builder.CALL.findall(replayed[match.start():end]))
   missing=sorted(calls-parsed_base['signatures'].keys());new_headers=[]
   if missing:
    for name in missing:
     match=builder.HEADER.match(parsed_current['definitions'][name]);need(match is not None,'exact existing provider signature')
     new_headers.append(re.sub(rb'entry\([A-Za-z_][A-Za-z_0-9]*\)\n$',b'external()\n',match[0]))
    first=next(builder.HEADER.finditer(replayed)).start()
    replayed=replayed[:first]+b''.join(new_headers)+replayed[first:]
    added_imports[ou['name']]=missing
   need(replayed==new_raw,'whole four-body mean unit replay: '+ou['name'])
   undo=new_raw
   for header in new_headers:
    need(undo.count(header)==1,'one newly declared mean signature');undo=undo.replace(header,b'',1)
   for _,before,after in reversed(mean):undo=undo.replace(after,before)
   need(undo==base_raw,'whole mean unit inverse includes exact added imports: '+ou['name'])
   parsed_new=builder.parse_source(new_raw,unit=True)
   current_calls+=sum(name.decode() not in parsed_new['definitions'] for body in parsed_new['definitions'].values() for name in builder.CALL.findall(body))
   if old_raw!=new_raw:changed_units.append(ou['name'])
   if base_raw!=new_raw:mean_changed_units.append(ou['name'])
   units.append(dict(name=ou['name'],old_sha256=sha(old_raw),middle_sha256=sha(mid_raw),base_sha256=sha(base_raw),current_sha256=sha(new_raw),
    whole_all_three_forward_stages_exact=True,whole_mean_unit_inverse_exact=True,new_external_signature_names=missing))
  need(changed_units==['scan3920v1_03','scan3920v1_04','scan3920v1_18','scan3920v1_19','scan3920v1_26','scan3920v1_27'],'exact six units changed from0613')
  need(mean_changed_units==['scan3920v1_03','scan3920v1_04','scan3920v1_18','scan3920v1_19']
   and base_calls==32440 and current_calls==32452 and current_calls<=32768,'four mean units and exact bounded external-call census')
  old_transition=bind(old_admission/'transition.py',OLD_TRANSITION)
  old_contract=bind(old_admission/'source-transition.json','ff03ac3bac79aeaba5a0dccb42adea7ae37632c50cacfde7d5c1dbab4fc2841a')
  old_delta=bind(old_admission/'delta.hepta','c5a49de3278a291193d76c4d87d86a0c5010852ac3272ef2da4b0226aaa2fc56')
  old_module=module(old_admission/'transition.py',old_transition,'original0613_to800')
  restored,old_proof=old_module.restore(original,canonical,old_delta,json.loads(old_contract))
  need(restored==canonical and old_proof['whole_source_inverse_exact'] and old_proof['whole_round_trip_exact'],'fresh complete original0613 canonical round trip')
  snapshot=json.loads(bind(HERE/'reference/successor-inputs-after.json','69051a7c9d92c776a215baeddd30780d7d53d37dac6f7af66c5f24b972621605'))
  need(snapshot['files_count']==57 and len(snapshot['files'])==57 and snapshot['matched_before'] is True,'retained original57 input closure')
  recovery=[];extra=[]
  original_tools=MIDDLE_ROOT.parents[4]/'native-second-v1/toolchain'
  need(str(original_tools)=='/workspace/scratch/d5c0a953b5f8/HeptaTorch-numeric-clone-release-recovery-v1/native-second-v1/toolchain','exact original frozen tool location')
  for spelling,row in snapshot['files'].items():
   path=Path(spelling);raw=bind(path,row['sha256']);s=path.lstat()
   observed=[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
   need(len(raw)==row['bytes'] and physical(path)['mode']==row['mode'] and observed==row['physical'],'all original57 identities still exact after the new cold pair')
   if path==MEAN/'candidate-v4/tools/current_runtime/source/manifest.json':
    saved=HERE/'reference/previous-manifest.json'
   elif path.is_relative_to(MEAN/'candidate-v4'):
    saved=HERE/'candidate'/path.relative_to(MEAN/'candidate-v4')
   elif path.is_relative_to(original_tools):
    need(path.name in ('stack-module-compiler','stack-linker-session'),'only two original native tools')
    saved=HERE/'toolchain'/path.name
   elif path.is_relative_to(MEAN/'delta-v4'):
    saved=a.output/'inputs/mean'/path.relative_to(MEAN/'delta-v4')
   elif path==MEAN/'source/materialize.py':
    saved=a.output/'inputs/mean/materialize.py'
   else:
    need(path.is_relative_to(MEAN),'all extra frozen inputs are within the exact mean source root')
    rel=path.relative_to(MEAN).as_posix()
    need(rel.startswith('frozen/bindings/') or rel in ('source/generate.py','source/freeze_successor_inputs.py','tests/run_mean.py','tests/frozen-matrix.json'),'explicit frozen57 extra input population')
    take(path,'frozen57/'+rel,row['sha256']);saved=a.output/'inputs/frozen57'/rel;extra.append(rel)
   need(bind(saved,row['sha256'])==raw and physical(saved)['mode']==row['mode'],'every original57 input has a complete same-byte and same-mode recoverable local member')
   recovery.append(dict(original_path=spelling,bytes=len(raw),sha256=sha(raw),mode=row['mode'],original_physical=row['physical'],
    recovery_member=saved.relative_to(HERE).as_posix(),recovery_physical=physical(saved),whole_bytes_equal=True))
  need(len(recovery)==57 and len(extra)==10 and sum(p.startswith('frozen/bindings/') for p in extra)==6
   and sorted(p for p in extra if not p.startswith('frozen/bindings/'))==['source/freeze_successor_inputs.py','source/generate.py','tests/frozen-matrix.json','tests/run_mean.py'],'exact ten additionally preserved original57 input files')
  frozen_closure=dict(schema='heptatorch.source33.original57-complete-recovery.v1',status='PASS_ALL57_FULL_BYTES_AND_MODES_HAVE_COMPLETE_LOCAL_RECOVERY_MEMBERS',
   files=57,extra_copied_files=extra,all_original_identities_unchanged=True,rows=recovery,
   source33_qualified=False,original35_qualified=False,native_executed=False)
  put(a.output/'frozen57-recovery.json',enc(frozen_closure))
  inputs.recheck()
  increment=dict(schema='heptatorch.source33.mean-source-increment-inverse.v1',
   status='PASS_COMPLETE6C5E_36E91_D666_0613_CANONICAL800_INVERSES_ONLY',source_sha256=NEW,base_source_sha256=BASE,
   middle_source_sha256=MIDDLE,previous_source_sha256=OLD,canonical_source_sha256=CANONICAL,
   functions=3748,previous_functions=3747,canonical_functions=800,changed_from36e91=[n for n,_,_ in mean],
   changed_from0613=changed,added_from0613=added,changed_units_from0613=changed_units,mean_changed_units=mean_changed_units,
   units=units,all_four_whole_mean_body_inverses_exact=True,all_whole_increment_forward_and_inverse_bytes_equal=True,
   all31_whole_unit_forward_bytes_equal=True,all31_whole_mean_unit_inverses_equal=True,
   base_external_calls=base_calls,current_external_calls=current_calls,external_call_limit=32768,added_imports=added_imports,
   original_canonical_round_trip=old_proof,whole_source_inverse_verified=True,all_inputs_unchanged=True,
   source33_qualified=False,owner_domains_qualified=False,numerical_qualification_transferred=False,native_executed=False)
  increment_raw=enc(increment);put(a.output/'increment-inverse.json',increment_raw)
  edits=[(("CURRENT_SOURCE = '"+OLD+"'").encode(),("CURRENT_SOURCE = '"+NEW+"'").encode()),
   (b'CURRENT_BYTES = 11882484',b'CURRENT_BYTES = 11909085')]
  transition=old_transition
  for before,after in edits:transition=one(transition,before,after)
  reverse=transition
  for before,after in reversed(edits):reverse=one(reverse,after,before)
  need(reverse==old_transition,'full original transition inverse; only two source-envelope literals')
  new_profile=dict(profile,complete_new_source_inverse_still_required=False,actual_complete_source_inverse_sha256=sha(increment_raw))
  reverse_profile=dict(new_profile);del reverse_profile['actual_complete_source_inverse_sha256'];reverse_profile['complete_new_source_inverse_still_required']=True
  need(enc(reverse_profile)==profile_raw,'complete source-only profile inverse to the actual new pair profile')
  component_raw=bind(HERE/'source-check/build.json');component=json.loads(component_raw)
  need(component['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN' and component['source_sha256']==NEW
   and component['manifest_sha256']==MANIFEST and component['functions']==3748 and component['units_planned']==31,'actual current source-check component')
  component=dict(component,whole_source_inverse_verified=True,source_increment_report_sha256=sha(increment_raw))
  new_module=module(a.output/'transition.py',transition,'current6c5e_to800')
  contract,delta,inverse=new_module.create(canonical,current,new_profile,component)
  restored,check=new_module.restore(current,canonical,delta,contract)
  need(restored==canonical and check==inverse and inverse['whole_round_trip_exact'],'fresh complete current canonical round trip')
  put(a.output/'transition.py',transition);put(a.output/'actual-profile.json',enc(new_profile))
  put(a.output/'source-transition.json',enc(contract));put(a.output/'delta.hepta',delta);put(a.output/'canonical800-inverse.json',enc(inverse))
  put(a.output/'transition-derivation.json',enc(dict(before_sha256=OLD_TRANSITION,after_sha256=sha(transition),
   replacements=[dict(before=x.decode(),after=y.decode(),count=1) for x,y in edits],
   whole_file_inverse_exact=True,original_create_and_restore_bodies_unchanged=True)))
  put(a.output/'upstream-originals.json',inventory_raw)
  dependency=dict(schema='heptatorch.source33.complete-published-source-inputs.v1',status='FULL_INPUT_BYTES_BOUND_TO_COMPLETE_PUBLISHED_ARCHIVE',
   commit=UPSTREAM_COMMIT,namespace='tools/current_runtime/b8c3_source33_pair_v1',original_manifest_sha256=UPSTREAM_MANIFEST,
   complete_originals_in_upstream_archive=439,upstream_materialized_inputs_preserved=True,
   copied_current_inputs=copies,published_inputs=[published[k] for k in sorted(published)],
   neither_old_native_nor_owner_qualification_transferred=True)
  put(a.output/'source-input-dependencies.json',enc(dependency))
  unresolved=dict(schema='heptatorch.source33.current-prerequisite-boundary.v1',
   status='HOLD_ORIGINAL_SOURCE33_NOT_EXECUTED_AND_OWNER_DOMAINS_NOT_ADMITTED',source_sha256=NEW,
   native_sha256=profile['native_sha256'],actual_pair_report_sha256=PAIR,actual_source_only_profile_sha256=sha(enc(new_profile)),
   fresh_complete_source_inverse=True,original33_gate_execution_performed=False,original206_observers_executed=False,
   owner_domains_qualified=False,source33_qualified=False,original35_qualified=False,full_pytorch_rewrite_complete=False,
   required_next=['New actual source33 preparation bound to this physical pair and full current-source inverse',
    'Complete original observer bytes and current command/owner/provenance/Half prerequisites',
    'Actual original33 predicate execution; historical 0613 28PASS/5FAIL is not a current-source result'],
   local_build_or_lineage_success_does_not_override_any_original_predicate=True)
  put(a.output/'source33-prerequisites.json',enc(unresolved))
  inputs.recheck()
  for rel,row in copies.items():
   p=a.output/'inputs'/rel;need(physical(p)==row['copy_physical'] and sha(p.read_bytes())==row['sha256'],'complete copied input remains exact')
  output_bytes=sum(p.stat().st_size for p in a.output.rglob('*') if p.is_file())
  need(output_bytes<=26000000,'full source proof stays within the measured26 MB writing budget')
  free=shutil.disk_usage(HERE).free;need(free>=100000000,'at least100 MB remains after full source proof')
  report.update(status='PASS_WHOLE_CURRENT_SOURCE_TO_CANONICAL800_ONLY',functions=3748,units=31,canonical_functions=800,
   changed_canonical_functions=len(inverse['changed_functions']),added_canonical_functions=len(inverse['added_functions']),
   unchanged_canonical_functions=inverse['unchanged_functions'],increment_inverse_sha256=sha(increment_raw),
   actual_profile_sha256=sha(enc(new_profile)),transition_implementation_sha256=sha(transition),source_transition_sha256=sha(enc(contract)),
   delta_sha256=sha(delta),canonical_inverse_sha256=sha(enc(inverse)),source_component_original_sha256=sha(component_raw),
   source_component_derived_for_transition_only=True,old_pair_profile_sha256=PROFILE,actual_pair_report_sha256=PAIR,
   fresh_four_body_inverse_executed=True,fresh_all31_whole_unit_lineage_executed=True,fresh_five_source_chain_executed=True,
   original_frozen57_rechecked_after_new_colds=True,complete_local_recovery_for_all57_inputs=True,
   frozen57_recovery_sha256=sha(enc(frozen_closure)),
   new_physical_source_inverse_executed=True,all_inputs_unchanged=True,inputs=inputs.records,copied_inputs=copies,
   published_input_dependency_sha256=sha(enc(dependency)),published_input_count=len(published),
   retained_original33_boundary_sha256=sha(enc(unresolved)),free_before=free_start,free_after=free,
   confirmed_other_writes_reserve_bytes=a.other_writes_reserve_bytes,source_proof_output_bytes_before_report=output_bytes,maximum_source_proof_output_budget=26000000,elapsed_seconds=time.monotonic()-started)
  put(a.output/'report.json',enc(report))
  print(json.dumps({k:report[k] for k in ('status','source_sha256','functions','units','canonical_functions','changed_canonical_functions',
   'added_canonical_functions','unchanged_canonical_functions','actual_profile_sha256','free_after','elapsed_seconds')},sort_keys=True))
  return 0
 except BaseException:
  report.update(status='FAIL_CURRENT_COMPLETE_SOURCE_LINEAGE',error=traceback.format_exc(),inputs=inputs.records,
   copied_inputs=copies,published_inputs=published,elapsed_seconds=time.monotonic()-started)
  put(a.output/'report.json',enc(report));print(report['error'],file=sys.stderr);return 1
if __name__=='__main__':raise SystemExit(main())
