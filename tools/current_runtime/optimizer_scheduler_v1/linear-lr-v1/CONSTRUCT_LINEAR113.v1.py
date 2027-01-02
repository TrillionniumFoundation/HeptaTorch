#!/usr/bin/env python3
"""Apply scoped HIA LinearLR protocol/arithmetic to the exact compact v6 complete113."""
import argparse,hashlib,json,re,sys,time,traceback,types,zlib
from pathlib import Path
sys.dont_write_bytecode=True
COMMON=Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1/CONSTRUCT_COMPLETE113.v2.py')
COMMON_PIN=(14309,'26b9f4c49f00a62dff4ed5c97720b824877f49d3204ee0713583af73d4499929')
PARENT_PROFILE={'bytes': 43232, 'sha256': '5ab554f5939f7e60f0980d3e409b235dea71781f196fb1e559744a7663fdc2d9'}
PARENT_ENTRY={'bytes': 11421, 'sha256': '284a87647df044b555d3489af0b2fb858af1cafc0549ae5b6ccfb6bb9f40cddb'}
PARENT_RUNTIME={'bytes': 16159752, 'sha256': '6ced6faa98b2aaf71129ecaf67e1fb6a8e19bd25b287506ceb98d1422de4d1a0'}
PATCH_PIN={'bytes': 111382, 'sha256': 'c616067547ad3973a4a8f98627006708d5b907391aed98e1f9e588d3bdd3bc8a'}
RUNTIME='source82/tools/current_runtime/source/runtime.hepta';UP='source82/tools/current_runtime/source/units/';MANIFEST='source82/tools/current_runtime/source/manifest.json'
NAME='current4668-native-linearlr-v1'
CHANGED={'steplr_command_v1'}
ADDED={'linearlr_div64_v1', 'linearlr_closed_factor_v1', 'linearlr_header_valid_v1', 'linearlr_msb_v1', 'linearlr_typed_multiply_v1', 'linearlr_chain_factor_v1', 'linearlr_float_compare_v1', 'linearlr_compare_v1', 'linearlr_sub64_v1', 'linearlr_add64_v1', 'linearlr_integer_ratio_v1', 'linearlr_scaled_delta_v1', 'linearlr_i64_multiply_v1', 'linearlr_previous_product_v1', 'linearlr_command_v1', 'linearlr_values_v1', 'linearlr_value_v1', 'linearlr_state_v1', 'linearlr_scalar_f64_v1', 'linearlr_epoch_previous_f64_v1'}
TOUCHED={'f64_normalization_math_r46_v1.hepta', 'scan3920v1_26.hepta'}
def common():
 raw=COMMON.read_bytes();assert(len(raw),hashlib.sha256(raw).hexdigest())==COMMON_PIN
 m=types.ModuleType('fixed_complete113_helpers');m.__file__=str(COMMON);exec(compile(raw,str(COMMON),'exec'),m.__dict__);return m,raw
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in ('package','entry','patch','output'):ap.add_argument('--'+n,required=True)
 a=ap.parse_args();C,cb=common();C.cap();start,cpu=time.monotonic(),time.process_time();out=Path(a.output).absolute()
 report=dict(schema='heptatorch.linearlr.complete113-source.v1',status='FAIL',native_or_VM_or_Torch_executed=False,whole_Owner_qualification=False,hard_cgroup_qualification=False)
 try:
  parent=Path(a.package).resolve(strict=True);ep=Path(a.entry).resolve(strict=True);pp=Path(a.patch).resolve(strict=True)
  C.need(not out.exists()and parent not in out.parents and out not in parent.parents,'fresh independent complete source output');out.mkdir(parents=True)
  eb=C.safe_read(ep,PARENT_ENTRY);pb=C.safe_read(pp,PATCH_PIN);E=C.module(eb,'exact_d42_entry',ep);C.need(E.EXPECTED_PROFILE==PARENT_PROFILE,'fixed parent profile entry')
  ctx=E.load(parent);old=ctx['data'];B=ctx['builder'];C.same(old['PROFILE.json'],PARENT_PROFILE,'whole parent profile');C.same(old[RUNTIME],PARENT_RUNTIME,'whole parent runtime')
  C.write(out/'PARENT_SOURCE_REPORT.json',C.dump(E.check(ctx)));patch=E.parse(pb)
  C.need({k:patch['parent_runtime'][k]for k in PARENT_RUNTIME}==PARENT_RUNTIME,'patch complete parent identity')
  parsed=B.parse_source(old[RUNTIME]);defs=parsed['definitions'];changed={n:b.encode()for n,b in patch['changed'].items()};added={n:b.encode()for n,b in patch['additions'].items()}
  C.need(len(defs)==4648 and set(changed)==CHANGED and set(added)==ADDED and not(set(added)&set(defs)),'exact one old and twenty new bodies')
  for row in patch['relations']:
   name=row['source'];before=defs[name];after=changed[row['target']];C.need(row['before'].encode()==before and row['after'].encode()==after and len(row['edits'])==1,'whole fixed body relation')
   x,y=row['edits'][0]['before'].encode(),row['edits'][0]['after'].encode();C.need(before.count(x)==after.count(y)==1 and before.replace(x,y)==after and after.replace(y,x)==before,'one exact callee forward/inverse')
  C.need(len(patch['clone_relations'])==3,'three exact original HIA body clones')
  for row in patch['clone_relations']:
   before=defs[row['source']];after=added[row['target']];C.need(before==row['before'].encode() and after==row['after'].encode(),'whole original clone source')
   value=before
   for edit in row['edits']:
    x,y=edit['before'].encode(),edit['after'].encode();C.need(value.count(x)==edit['occurrences']==1,'one clone forward edit');value=value.replace(x,y)
   C.need(value==after,'whole clone forward')
   for edit in reversed(row['edits']):
    x,y=edit['before'].encode(),edit['after'].encode();C.need(value.count(y)==edit['occurrences']==1,'one clone inverse edit');value=value.replace(y,x)
   C.need(value==before,'whole clone inverse')
  runtime=old[RUNTIME]
  for n,b in changed.items():C.need(runtime.count(defs[n])==1,'one whole source body');runtime=runtime.replace(defs[n],b)
  suffix=b''.join(added.values());runtime+=suffix;inverse=runtime[:-len(suffix)]
  for n in reversed(list(changed)):C.need(inverse.count(changed[n])==1,'one reverse source body');inverse=inverse.replace(changed[n],defs[n])
  C.need(inverse==old[RUNTIME],'whole runtime inverse');nr=B.parse_source(runtime);nd=nr['definitions'];C.need(set(nd)==set(defs)|ADDED,'exact full source definition set')
  for n,b in defs.items():C.need(nd[n]==changed.get(n,b),'all old body preservation');C.need(B.signature(B.HEADER.match(b))==B.signature(B.HEADER.match(nd[n])),'all original ABI signatures preserved')
  C.need(nd['rankn_descriptor_valid']==defs['rankn_descriptor_valid'] and nd['publicinspect_lookup_v1']==defs['publicinspect_lookup_v1'],'global descriptor and all public lookup bodies byte-identical')
  for n in ('rankn_adview_common_private_base','scanad3845_view_state','adam_rankn_lowp_plain_v1','adam_rankn_lowp_owner_audit_v1'):C.need(nd[n]==defs[n],'complete shared predicates unchanged')
  manifest=E.parse(old[MANIFEST]);rawunits={r['path'].split('/')[-1]:old[UP+r['path'].split('/')[-1]]for r in manifest['units']};units={n:B.parse_source(b,unit=True)for n,b in rawunits.items()};orders={n:list(p['definitions'])for n,p in units.items()}
  C.need(patch['placements']=={n:'f64_normalization_math_r46_v1.hepta' for n in ADDED},'twenty explicit private arithmetic/protocol helper placements')
  for n,u in patch['placements'].items():orders[u].append(n)
  support={'rng03.hepta','owners.hepta'};exports={u:(units[u]['exports']if u in support else ns)for u,ns in orders.items()};providers={n:u for u,ns in exports.items()for n in ns}
  C.need(len(providers)==sum(map(len,exports.values())),'all exports have one exact provider');bodies=dict(nd)
  for u in support:
   for n in units[u]['exports']:C.need(n not in bodies,'support provider distinct');bodies[n]=units[u]['definitions'][n]
  data=dict(old);data[RUNTIME]=runtime;unitrels=[];census=[]
  for u,p in units.items():
   if u not in TOUCHED:raw=rawunits[u]
   else:
    ns=orders[u];local=set(ns);imports=[n for n in p['imports']if n not in local];required=set().union(*(set(v.decode()for v in B.CALL.findall(bodies[n]))for n in ns))-local
    for n in sorted(required):
     if n not in imports:imports.append(n)
    C.need(all(n in providers and providers[n]!=u for n in imports),'complete unchanged ABI provider binding')
    raw=rawunits[u].split(b'\n',1)[0]+b'\nexports('+','.join(ns).encode()+b')\n'
    for n in imports:raw+=re.sub(rb'entry\([A-Za-z_][A-Za-z_0-9]*\)$',b'external()',bodies[n].split(b'\n',1)[0])+b'\n'
    raw+=b''.join(bodies[n]for n in ns)
   q=B.parse_source(raw,unit=True);C.need(len(q['signatures'])<=256 and q['blocks']<=2560 and q['instructions']<=8192,'all original per-unit caps')
   data[UP+u]=raw;census.append(dict(path=UP+u,content=C.pin(raw),definitions=len(q['definitions']),declarations=len(q['signatures']),blocks=q['blocks'],instructions=q['instructions']))
   if raw!=rawunits[u]:unitrels.append(dict(unit=u,before=rawunits[u].decode(),after=raw.decode(),before_pin=C.pin(rawunits[u]),after_pin=C.pin(raw)))
  C.need({r['unit']for r in unitrels}==TOUCHED,'only two complete source units changed')
  for u in ('scan3920v1_04.hepta','scan3920v1_18.hepta'):C.need(next(r['declarations']for r in census if r['path']==UP+u)==256,'exact original held-release relocation retained')
  manifest['name']=NAME;manifest.pop('expected_native_sha256',None);manifest['runtime']={'path':'runtime.hepta','sha256':C.pin(runtime)['sha256'],**{k:nr[k]for k in ('functions','blocks','instructions')}}
  for row in manifest['units']:row['sha256']=C.pin(data[UP+row['path'].split('/')[-1]])['sha256'];row.pop('expected_object_sha256',None)
  data[MANIFEST]=C.dump(manifest);profile=E.parse(old['PROFILE.json']);prior=profile['source_derivation'];profile['name']=NAME;profile['expected_native_sha256']=None;profile['source_counts']={**{k:nr[k]for k in ('functions','blocks','instructions')},'units_planned':64}
  for n in profile['files']:profile['files'][n]=C.pin(data[n])
  profile['source_derivation']=dict(schema='heptatorch.linearlr.scoped-complete113.v1',parent_profile=PARENT_PROFILE,parent_runtime=PARENT_RUNTIME,parent_entry=PARENT_ENTRY,parent_source_derivation=prior,complete_patch=PATCH_PIN,changed_functions=sorted(CHANGED),new_functions=sorted(ADDED),protocol=patch['protocol'],scope=patch['scope'],all_existing_SGD_Adam_AdamW_RMSprop_Adagrad_math_bodies_preserved=True,all_original_SHARED_predicates_and_Owner_geometry_unchanged=True,old_StepLR_v2_complete_blocks_preserved=True,old_ExponentialLR_native_path_unchanged=True,all14_limits_unchanged=True,native_execution=False,full_SOURCE_admission=False,whole_Owner_qualification=False,numerical_qualified=False)
  data['PROFILE.json']=C.dump(profile);expected=C.pin(data['PROFILE.json']);ne=re.sub(rb'^EXPECTED_PROFILE = .*\n',b'EXPECTED_PROFILE = '+json.dumps(expected,separators=(',',':')).encode()+b'\n',eb,count=1,flags=re.M)
  neutral=lambda b:re.sub(rb'^EXPECTED_PROFILE = .*\n',b'EXPECTED_PROFILE = PIN\n',b,count=1,flags=re.M)
  C.need(neutral(ne)==neutral(eb),'sole exact entry profile edit');package=out/'package'
  for n,b in data.items():C.write(package/n,b)
  C.write(out/'ENTRY.py',ne);NE=C.module(ne,'new_metadata_entry',out/'ENTRY.py');nc=NE.load(package);check=NE.check(nc);E.recheck(ctx);NE.recheck(nc)
  C.need(C.safe_read(pp)==pb and C.safe_read(ep)==eb and COMMON.read_bytes()==cb,'all complete controls unchanged');C.need(profile['original14_limits']==ctx['profile']['original14_limits']==B.LIMITS,'all14 caps exact');C.need(len(data)==len(old)==113,'whole113 population retained')
  changedmembers=sorted(n for n in data if data[n]!=old[n]);C.need(changedmembers==sorted(['PROFILE.json',RUNTIME,MANIFEST,*[UP+u for u in TOUCHED]]),'exact five changed source members')
  proof=dict(schema='heptatorch.linearlr.complete-source-inverses.v1',parent_runtime=PARENT_RUNTIME,runtime=C.pin(runtime),whole_runtime_inverse_equal=True,all4648_old_ABI_signatures_unchanged=True,all4647_other_old_bodies_unchanged=True,body_relations=patch['relations'],clone_relations=patch['clone_relations'],new_bodies=patch['additions'],unit_relations=unitrels,all_other62_units_byte_identical=True,PROFILE_before=old['PROFILE.json'].decode(),PROFILE_after=data['PROFILE.json'].decode(),MANIFEST_before=old[MANIFEST].decode(),MANIFEST_after=data[MANIFEST].decode(),ENTRY_before=eb.decode(),ENTRY_after=ne.decode(),complete64_census=census,all113_before=[dict(path=n,**C.pin(b))for n,b in sorted(old.items())],all113_after=[dict(path=n,**C.pin(b))for n,b in sorted(data.items())],source_check=check,patch=PATCH_PIN,common_helpers=C.pin(cb))
  rawproof=C.dump(proof);packed=zlib.compress(rawproof,6);C.write(out/'COMPLETE_SOURCE_RELATION.json.zlib',packed);C.need(zlib.decompress(packed)==rawproof,'whole proof inverse');C.write(out/'ALL64_CENSUS.json',C.dump(census));C.write(out/'SOURCE_REPORT.json',C.dump(check));C.write(out/'COMPLETE_BODY_RELATIONS.json',C.dump(patch))
  elapsed,used=time.monotonic()-start,time.process_time()-cpu;C.need(elapsed<=90 and used<=60,'original source envelope');report.update(status='PASS_COMPLETE113_LINEARLR_SOURCE_ONLY',runtime=C.pin(runtime),profile=expected,entry=C.pin(ne),functions=nr['functions'],blocks=nr['blocks'],instructions=nr['instructions'],units=64,complete113_files=113,changed_members=changedmembers,changed_functions=sorted(CHANGED),new_functions=sorted(ADDED),all_original14_limits=profile['original14_limits'],whole_inverse_equal=True,relation=dict(encoded=C.pin(packed),decoded=C.pin(rawproof)),actual_CPU_seconds=used,actual_wall_seconds=elapsed,limits=dict(CPU=60,wall=90,AS=2147483648),application_qualification=False)
  C.write(out/'REPORT.json',C.dump(report));print(json.dumps(report,sort_keys=True),flush=True);return 0
 except BaseException as e:
  report.update(error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),actual_CPU_seconds=time.process_time()-cpu,actual_wall_seconds=time.monotonic()-start)
  if out.is_dir()and not(out/'REPORT.json').exists():C.write(out/'REPORT.json',C.dump(report))
  print(json.dumps(report,sort_keys=True),file=sys.stderr,flush=True);return 1
if __name__=='__main__':raise SystemExit(main())
