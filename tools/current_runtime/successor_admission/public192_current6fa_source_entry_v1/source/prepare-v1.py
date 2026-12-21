#!/usr/bin/env python3
"""Prepare an explicit 6fa source-only public192 subject; never replay a native job."""
import ast,hashlib,json,pathlib,re,stat,sys,types,traceback
OUT=pathlib.Path('/var/tmp/HeptaTorch-public192-current-binding-compat-v1/prepared-v1')
OUT.mkdir(exist_ok=False)
C=OUT/'candidate';C.mkdir()
OLD=pathlib.Path('/var/tmp/HeptaTorch-compatibility776-original35-ng-adapters-v1/ng-source33-candidate-v2/candidate')
N=pathlib.Path('/var/tmp/HeptaTorch-numeric-f64-nested-view-v1')
CUR=N/'candidate-v2';BUILD=N/'cold-candidate-v2-v1/native'
A='tools/current_runtime/successor_admission/'
SOURCE='6faed0e5064b7a96372cc745b0d58bfe45b9413fc06c30be8d1cc1c2552cf4a7'
IMAGE='daf02cadac7fdfc2ccfa8568af2b443a2d67f8d2f40041bab9fb702793b7e4a0'
BEFORE_SOURCE='8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2'
BEFORE_IMAGE='b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057'
records={};edits={};report={'schema':'heptatorch.public192.explicit-current-source-preparation.v1','status':'RUNNING','source33_qualified':False,'original35_qualified':False,'native_executed':False,'compiler_executed':False,'torch_executed':False,'default_promoted':False}
def sha(b):return hashlib.sha256(b).hexdigest()
def physical(p):
 s=p.lstat();return {'device':s.st_dev,'inode':s.st_ino,'mode':s.st_mode,'bytes':s.st_size,'mtime_ns':s.st_mtime_ns,'ctime_ns':s.st_ctime_ns,'links':s.st_nlink}
def need(v,m):
 if not v:raise ValueError(m)
def dump(p,x):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def read(p,pin=None):
 p=pathlib.Path(p).absolute();before=physical(p);need(stat.S_ISREG(before['mode']) and not p.is_symlink() and p.resolve()==p,'regular immutable input '+str(p))
 b=p.read_bytes();need(physical(p)==before,'input changed during read '+str(p));h=sha(b);need(pin is None or h==pin,'whole input identity '+str(p))
 row={'bytes':len(b),'sha256':h,'mode':stat.S_IMODE(before['mode']),'physical':before}
 if str(p) in records:need(records[str(p)]==row,'input changed between reads '+str(p))
 records[str(p)]=row;return b
def write(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 p.chmod(mode);need(p.read_bytes()==b,'new copy full readback')
def replace_file(relative,replacements):
 p=C/relative;before=p.read_bytes();after=before
 for old,new in replacements:
  need(after.count(old.encode())==1,'one complete old source span '+relative+' '+old[:100]);after=after.replace(old.encode(),new.encode(),1)
 inverse=after
 for old,new in reversed(replacements):
  need(inverse.count(new.encode())==1,'one complete new source span '+relative);inverse=inverse.replace(new.encode(),old.encode(),1)
 need(inverse==before,'whole source inverse '+relative);ast.parse(after) if p.suffix=='.py' else None
 q=OUT/'whole-file-inverses'/relative;write(q.with_suffix(q.suffix+'.before'),before);write(q.with_suffix(q.suffix+'.after'),after)
 p.write_bytes(after)
 edits[relative]={'original_sha256':sha(before),'derived_sha256':sha(after),'before_bytes':len(before),'after_bytes':len(after),'whole_file_inverse_exact':True,'replacements':[{'before':o,'after':n,'count':1} for o,n in replacements]}
 return before,after
def bodies(raw):
 matches=list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n',raw,re.M|re.S));need(matches,'nonempty source')
 header=raw[:matches[0].start()];rows={m[1].decode():m[0] for m in matches}
 need(len(rows)==len(matches) and header+b''.join(rows.values())==raw,'whole source envelope')
 return header,rows
def no_exec(event,args):
 if event in ('subprocess.Popen','os.system','os.exec','os.posix_spawn') or event.startswith('os.spawn'):raise RuntimeError('source-only preparation blocks child execution')
sys.addaudithook(no_exec)
try:
 cfg=json.loads(read(OLD/(A+'run-config.json')))
 inv=json.loads(read(OLD/(A+'original-inputs.json')))
 deriv=json.loads(read(OLD/(A+'derivations.json')))
 mat=json.loads(read(CUR/'source-materialization.json','c52fea64a01df5ddafb614b32407460ecbbc92fc2f77f2bc42b6b2d70c88ec49'))
 built=json.loads(read(BUILD/'build.json','c06d91402a474e1f6602616c67585c4396c87110a427141d877dd0c532afcf72'))
 need(built['source_sha256']==SOURCE and built['native_sha256']==IMAGE and built['functions']==3758 and built['units_planned']==31,'actual current build identity')
 read(BUILD/'heptatorch',IMAGE)
 relatives=set(cfg['helper_inputs'])|set(inv['original_files'])|set(cfg['additional_original_inputs'])
 relatives.update(A+n for n in ('runtime.py','original-inputs.json','derivations.json','source-transition.json','delta.hepta','transition.py','actual-profile.json','preflight_original.py'))
 relatives.update(('tests/current_runtime_public_f64_logical192.py','tests/numeric_predicates/run.py','tests/protocol.py','tests/owner_client.py','tools/current_runtime/qualification.py','tools/current_runtime/build.py','tools/stack_budget/inspect_stack.py'))
 for name in ('cases.py','common.py','native.py','qualify.py','reference.py','run.py','derive736.py','run736.py','qualify736.py'):relatives.add('tests/public_f64_logical/'+name)
 # Current source/build helpers use their actual current bytes; all other copied helpers retain their whole original byte identity.
 for relative in sorted(relatives):
  if relative.startswith('tools/current_runtime/source/'):continue
  src=CUR/relative if relative in ('tools/current_runtime/build.py','tools/stack_budget/inspect_stack.py') else OLD/relative
  b=read(src);write(C/relative,b,stat.S_IMODE(src.stat().st_mode))
 current_manifest_raw=read(CUR/'tools/current_runtime/source/manifest.json',built['manifest_sha256']);manifest=json.loads(current_manifest_raw)
 current_source=read(CUR/'tools/current_runtime/source/runtime.hepta',SOURCE)
 source_members=['manifest.json','runtime.hepta']+[u['path'] for u in manifest['units']]
 for relative in source_members:
  src=CUR/'tools/current_runtime/source'/relative;write(C/'tools/current_runtime/source'/relative,read(src),stat.S_IMODE(src.stat().st_mode))
 # Independently execute only the original complete source parser with its unchanged 14 limits.
 bp=C/'tools/current_runtime/build.py';bb=read(bp,'7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46')
 builder=types.ModuleType('public192_current_whole_source_builder');builder.__file__=str(bp);exec(compile(bb,str(bp),'exec'),builder.__dict__)
 checked,units,summary=builder.check_sources(manifest,C/'tools/current_runtime/source',read)
 need(checked==current_source and summary==mat['summary'] and summary['functions']==3758,'complete current source parser output')
 need(built['limits']==mat['limits']==builder.LIMITS and len(builder.LIMITS)==14,'all original fourteen limits')
 # Recompute the exact three-function/one-helper inverse against the real frozen a4 source.
 candidates=[path for path,row in mat['inputs'].items() if pathlib.Path(path).name=='runtime.hepta' and row['sha256']==mat['basis_source_sha256']]
 need(len(candidates)==1,'one actual parent runtime input');basis=read(pathlib.Path(candidates[0]),mat['basis_source_sha256'])
 header,new=bodies(current_source);oldheader,old=bodies(basis)
 changed=mat['changed_functions'];added=mat['added_functions'];need(len(changed)==3 and len(added)==1,'exact frozen 3+1 source delta')
 before={n:read(CUR/'delta/before'/(n+'.hepta')) for n in changed};after={n:read(CUR/'delta/after'/(n+'.hepta')) for n in changed};addition={n:read(CUR/'delta/added'/(n+'.hepta')) for n in added}
 need(set(new)==set(old)|set(added) and not set(added)&set(old),'whole function population')
 for n in old:need(old[n]==before[n] and new[n]==after[n] if n in before else old[n]==new[n],'whole parent body '+n)
 need(all(new[n]==addition[n] for n in added),'whole added body')
 restored=oldheader+b''.join(before[n] if n in before else new[n] for n in old)
 rebuilt=header+b''.join(after[n] if n in after else addition[n] if n in addition else old[n] for n in new)
 need(restored==basis and rebuilt==current_source,'complete new/parent source forward and inverse')
 component={'status':'SOURCE_CHECKED_NATIVE_NOT_RUN','source_sha256':SOURCE,'functions':3758,'whole_source_inverse_verified':True,'basis_source_sha256':sha(basis),'actual_complete_source_parser_summary':summary,'limits':builder.LIMITS,'native_executed':False}
 dump(OUT/'component-source-proof.json',component)
 # Preserve the genuine one-cold build metadata. No expected hash is invented and no second cold build is claimed.
 object_pins={u['name']:u['object_sha256'] for u in built['units']}
 profile={'schema':'heptatorch.public192.current-single-cold-source-only-profile.v1','source_sha256':SOURCE,'native_sha256':IMAGE,'functions':3758,'units':31,'build_directory':str(BUILD),'build_sha256':sha(read(BUILD/'build.json')),'manifest_sha256':sha(current_manifest_raw),'source_manifest':str(CUR/'tools/current_runtime/source/manifest.json'),'object_order':[u['name'] for u in built['units']],'object_sha256':object_pins,'derived_qualification_sha256':sha(read(C/'tools/current_runtime/qualification.py')),'historical_native_PASS_transferred':False,'numerical_qualification_granted':False,'second_cold_claimed':False,'strict_original_build_reader_qualified':False,'source33_qualified':False,'original35_qualified':False,'default_promoted':False}
 missing_objects=[u['name'] for u in manifest['units'] if u.get('expected_object_sha256')!=object_pins[u['name']]]
 strict_gap={'manifest_expected_native_missing':'expected_native_sha256' not in manifest,'missing_or_mismatched_expected_objects':missing_objects,'actual_image_sha256':IMAGE,'actual_genuine_build_sha256':profile['build_sha256'],'manifest_not_rewritten':True,'build_json_not_rewritten':True,'strict_reader_not_relaxed':True,'strict_reader_not_executed':True}
 need(strict_gap['manifest_expected_native_missing'] and missing_objects==['scan3920v1_03','scan3920v1_16','scan3920v1_27'],'observed original strict-reader gap')
 dump(OUT/'strict-build-reader-gap.json',strict_gap)
 # Preserve the entire original transition implementation except the exact admitted current header identity.
 tr=C/(A+'transition.py');tbefore=tr.read_text()
 matches=list(re.finditer(r"^CURRENT_SOURCE = .+$",tbefore,re.M));need(len(matches)==1,'one prior whole source pin')
 n1=matches[0].group();n2="CURRENT_SOURCE = "+repr(SOURCE)
 matches2=list(re.finditer(r"^CURRENT_BYTES = .+$",tbefore,re.M));need(len(matches2)==1,'one prior whole byte count')
 replace_file(A+'transition.py',[(n1,n2),(matches2[0].group(),'CURRENT_BYTES = '+str(len(current_source)))])
 module=types.ModuleType('public192_current_canonical_inverse');module.__file__=str(tr);exec(compile(tr.read_bytes(),str(tr),'exec'),module.__dict__)
 canonical=read(pathlib.Path(cfg['original_repository'])/'tools/current_runtime/source/runtime.hepta',inv['canonical_source_sha256'])
 contract,delta,proof=module.create(canonical,current_source,profile,component)
 for relative,value in ((A+'source-transition.json',contract),(A+'actual-profile.json',profile)):
  p=C/relative;prior=p.read_bytes();(OUT/'previous-binding').mkdir(exist_ok=True);write(OUT/'previous-binding'/pathlib.Path(relative).name,prior);p.write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')
 p=C/(A+'delta.hepta');write(OUT/'previous-binding/delta.hepta',p.read_bytes());p.write_bytes(delta)
 dump(OUT/'canonical800-whole-inverse.json',proof)
 # Only identity/function count pins and the dependent author pin change in the two actual wrappers.
 rel='tests/public_f64_logical/derive736.py';old_author,new_author=replace_file(rel,[(BEFORE_SOURCE,SOURCE),(BEFORE_IMAGE,IMAGE)])
 relrun='tests/public_f64_logical/run736.py'
 replace_file(relrun,[(BEFORE_SOURCE,SOURCE),(BEFORE_IMAGE,IMAGE),("built['functions'] == len(bodies) == 3632","built['functions'] == len(bodies) == 3758"),(sha(old_author),sha(new_author))])
 for relative in ('tests/public_f64_logical/derive736.py','tests/public_f64_logical/run736.py'):
  row=deriv['files'][relative];change=edits[relative];need(row['derived_sha256']==change['original_sha256'],'prior full wrapper identity')
  row['stages'].append(dict(change,kind='explicit-current6fa-identity-only-source-binding'))
  row['derived_sha256']=change['derived_sha256']
 p=C/(A+'derivations.json');write(OUT/'previous-binding/derivations.json',p.read_bytes());p.write_text(json.dumps(deriv,indent=2,sort_keys=True)+'\n')
 # Consume the same already-reviewed context-manager fix, leaving all other 33-runner bytes unchanged.
 fixed=pathlib.Path('/var/tmp/HeptaTorch-source33-public192-context-compat-v1/source/after.py')
 raw=read(fixed,'ae86d59839b3b55ba84ef24c2095c742fe36bb663ba1ff14556efb564f6e8b72')
 p=C/(A+'preflight_original.py');write(OUT/'previous-binding/preflight_original.py',p.read_bytes());p.write_bytes(raw)
 # A new explicitly declared input set, never the missing historical NG build under a new name.
 components={}
 for spelling,row in built['inputs'].items():components[spelling]=sha(read(pathlib.Path(spelling),row['sha256']))
 for spelling,row in mat['inputs'].items():components[spelling]=sha(read(pathlib.Path(spelling),row['sha256']))
 for p in sorted(BUILD.rglob('*')):
  if p.is_file():components[str(p)]=sha(read(p))
 for p in sorted((CUR/'delta').rglob('*')):
  if p.is_file():components[str(p)]=sha(read(p))
 components[str(CUR/'source-materialization.json')]=sha(read(CUR/'source-materialization.json'))
 config=dict(cfg)
 config.update(actual_profile_sha256=sha((C/(A+'actual-profile.json')).read_bytes()),source_transition_sha256=sha((C/(A+'source-transition.json')).read_bytes()),delta_sha256=sha(delta),transition_implementation_sha256=sha(tr.read_bytes()),derivations_sha256=sha((C/(A+'derivations.json')).read_bytes()),derived_qualification_sha256=profile['derived_qualification_sha256'])
 config['helper_inputs']={r:sha((C/r).read_bytes()) for r in cfg['helper_inputs']}
 config['component_admission_inputs']=components
 config['explicit_new_subject']={'source_sha256':SOURCE,'native_sha256':IMAGE,'single_actual_cold_build':profile['build_sha256'],'old_component_inventory_count':len(cfg['component_admission_inputs']),'new_component_inventory_count':len(components),'old_qualification_transferred':False,'scope':'source-only public192 reader entry; original numeric/native acceptance remains unexecuted','strict_original_build_reader_gap':strict_gap}
 dump(C/(A+'run-config.json'),config)
 dump(OUT/'whole-file-inverses.json',edits)
 report.update(status='PASS_EXPLICIT_CURRENT_SOURCE_PREPARATION_ONLY',candidate=str(C),copied_prior_relative_inputs=len(relatives),new_components=len(components),summary=summary,complete_parent_source_inverse=True,canonical800_whole_inverse=proof,strict_original_build_reader_gap=strict_gap,context_fix_sha256=sha(raw),original_full33_runner_other_assertions_unchanged=True,original192_assertions_unchanged=True)
except BaseException:
 report.update(status='FAIL_PREPARATION',traceback=traceback.format_exc());raise
finally:
 changes=[]
 for spelling,row in records.items():
  p=pathlib.Path(spelling)
  if not p.exists() or physical(p)!=row['physical'] or sha(p.read_bytes())!=row['sha256']:changes.append(spelling)
 # New staged candidate files intentionally edited during preparation are separate outputs, not immutable external inputs.
 external_changes=[p for p in changes if not pathlib.Path(p).is_relative_to(C)]
 report['external_input_changes']=external_changes;report['new_candidate_changed_during_preparation']=sorted(set(changes)-set(external_changes))
 dump(OUT/'input-physical-ledger.json',records);dump(OUT/'report.json',report)
 need(not external_changes,'external producer inputs changed')
print(json.dumps({k:report[k] for k in ('status','candidate','copied_prior_relative_inputs','new_components','complete_parent_source_inverse','external_input_changes','strict_original_build_reader_gap')},sort_keys=True))
