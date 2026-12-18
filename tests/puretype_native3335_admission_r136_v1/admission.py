#!/usr/bin/env python3
"""Read-only admission of the exact3324 cold pair with whole source inverse and all product bytes."""
import hashlib,importlib.util,json,re,stat
from pathlib import Path
SOURCE=dict(bytes=10890086,sha256='bc040a9fe493c4e3ac94d959a82414c1f0df10f0efb9df39954e16465eae7548')
NATIVE=dict(bytes=12312576,sha256='d28d7c4608dd4bb3f14f668f87d9ce720fd7b81202517818c4bf80ebf8e899aa')
PAIR=dict(bytes=87896,sha256='b11ce9659ee1ae370150ae4c4512890085c7c5e26ebe3acd42abaeec497b759a')
# Both whole build-report pins are read from the SHA-bound complete PAIR below.
LOCK=dict(bytes=5819,sha256='fd5573ad38ecd7f858d8f986a3f78b6ca267aa640905830cffe0431818749a9f')
BUILDER=dict(bytes=6401,sha256='470fe31163eb26abe52727d887cd3210e8efbaa39f037aac352215d8e4c487da')
SUPERVISOR=dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
REPO=Path('/data/heptatorch-root-scalartype-reply3324-r131-v1')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,'ordinary whole input '+str(p));b=p.read_bytes();z=p.lstat()
 need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable complete input '+str(p));return b
def admit(paired):
 paired=Path(paired);ledger={}
 def bind(p,w=None):
  p=Path(p);b=read(p);v=pin(b)
  if w is not None:need(v=={k:w[k] for k in ('bytes','sha256')},'entire expected input '+str(p))
  if str(p) in ledger:need(v==ledger[str(p)],'same bound input unchanged')
  ledger[str(p)]=v;return b
 bind(Path(__file__).resolve())
 p=json.loads(bind(paired/'report.json',PAIR))
 BUILDS={label:p['builds'][label]['build'] for label in ('native-first','native-second')}
 need(p['schema']=='heptatorch.scalartype-reply3324.paired-cold.r131.v1' and p['status']=='PASS_COMPLETE_PAIRED_COLD_BUILD_ONLY' and p['functions']==3324 and p['source']==SOURCE and p['native']==NATIVE and p['complete_products_identical'] is True and p['all_inputs_unchanged'] is True and p['actual_native_application_executed'] is False and p['numerical_qualification_transferred'] is False and p['error'] is None,'exact new3324 cold pair')
 need(paired.resolve()==REPO,'exact3324 capture root')
 bind(paired/'controller.py',BUILDER)
 lock=json.loads(bind(paired/'inputs.json',LOCK));need(len(lock)==29,'complete29 actual producer builder parent toolchain inputs')
 need(sum(w==SUPERVISOR for w in lock.values())==1,'one whole original supervisor in exact input map')
 for name,w in lock.items():
  rel=Path(name);need(rel.is_absolute() and '..' not in rel.parts,'explicit complete bound source input');bind(rel,w)
 bind(paired/'request.json')
 bind(paired/'composed/aggregate.hepta',SOURCE)
 a=json.loads(bind(paired/'composed/report.json',p['source_admission']))
 PARENT=dict(bytes=10883846,sha256='8b484a36d4e21f2b016b910b26282ae1dad67efea415106ccdf354f78de5c73c')
 OWNERS=dict(bytes=20509,sha256='7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806')
 ORIGINAL_OWNERS=dict(bytes=19708,sha256='eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e')
 need(a['schema']=='heptatorch.scalartype-owner-reply3324.source.r131.v1' and a['status']=='PASS_COMPLETE_SOURCE_ONLY' and a['source']==SOURCE and a['functions']==3324 and a['parent']==PARENT and a['whole_parent_inverse'] is True,'whole complete3324 source gate')
 index=json.loads(bind(paired/'source/source-index.json',a['source_index']))
 need(index==a['source_inputs'] and len(index['files'])==16 and {x.name for x in (paired/'source').iterdir()}==set(index['files'])|{'source-index.json'},'whole seventeen-file producer source census')
 for name,w in index['files'].items():
  rel=Path(name);need(not rel.is_absolute() and '..' not in rel.parts,'contained source package input');bind(paired/'source'/rel,w)
 need(a['changed']==[] and a['added']==['scalartypereply3323_valid_size'] and a['all_original3323_function_bodies_unchanged'] is True and a['all3324_function_SSA_checked'] is True and a['complete_call_arities_and_DAG_checked'] is True,'one read-only helper appended and every previous body unchanged')
 request=json.loads(bind(paired/'request.json'));parent=bind(request['parent'],PARENT);current=bind(paired/'composed/aggregate.hepta',SOURCE)
 def functions(raw):
  found=list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n',raw,re.M));out={m[1].decode():m[0] for m in found};need(len(out)==len(found),'unique complete function names');return out
 before=functions(parent);after=functions(current);kernel=bind(paired/'source/kernels.hepta')
 need(len(before)==3323 and len(after)==3324 and set(after)==set(before)|set(a['added']) and all(after[n]==body for n,body in before.items()) and current==parent+kernel and kernel==after[a['added'][0]],'entire ordered3323 parent and all function bytes recovered')
 original=bind(paired/'source/owners-original.hepta',ORIGINAL_OWNERS);owners=bind(paired/'source/owners.hepta',OWNERS)
 need(a['owners_original']==ORIGINAL_OWNERS and a['owners']==OWNERS and p['owners']==OWNERS and a['owners_changed_functions']==['step_impl'] and a['owners_whole_inverse'] is True and a['owner_exports_and_old_imports_unchanged'] is True and a['new_error_branch_drops_trial_and_returns_original'] is True and a['original_refusal_retry_failed_commit_semantic_blocks_preserved'] is True,'declared narrow new Owner branch and unchanged previous branches')
 def inverse(original,derived,proof):
  need(pin(original)==proof['original'] and pin(derived)==proof['generated'] and proof['whole_original_inverse'] is True,'complete exact source derivation identities')
  rev=derived
  for e in reversed(proof['edits']):
   at=e['offset'];old=e['before'].encode();new=e['after'].encode();need(rev[at:at+len(new)]==new,'whole source exact inverse offset')
   rev=rev[:at]+old+rev[at+len(new):]
  need(rev==original,'every full original source byte recovered')
 op=json.loads(bind(paired/'source/owners-inverse.json'));inverse(original,owners,op)
 need(len(op['edits'])==2 and op['changed_functions']==['step_impl'] and op['new_external_function']=='scalartypereply3323_valid_size' and op['failed_retry_commit_semantic_blocks_unchanged'] is True and op['new_error_branch_drops_trial_and_retains_original'] is True,'only extra import and exact ordinary error branch derivation')
 builder_module=paired/'source/original-build_portable.py';sp=importlib.util.spec_from_file_location('admit3324_original_builder',builder_module);G=importlib.util.module_from_spec(sp);sp.loader.exec_module(G)
 old_owner=G.parse_source(original,unit=True);new_owner=G.parse_source(owners,unit=True)
 need(len(old_owner['definitions'])==10 and set(old_owner['definitions'])==set(new_owner['definitions']) and old_owner['exports']==new_owner['exports'] and [n for n in old_owner['definitions'] if old_owner['definitions'][n]!=new_owner['definitions'][n]]==['step_impl'],'entire ten-function Owner inventory and old exports')
 need(set(new_owner['imports'])==set(old_owner['imports'])|set(a['added']) and all(new_owner['imports'][n]==v for n,v in old_owner['imports'].items()),'all original Owner imports unchanged')
 step=new_owner['definitions']['step_impl']
 need(b'block scalar_error_rollback(roriginal:buffer,rtrial:buffer,rreturned:u32,rrw:mutbuf)\n  _ = owner.drop(rtrial)\n  ret(roriginal,rreturned)\n' in step,'actual branch drops only trial and returns original mapping')
 for marker in (b'block refusal(',b'block failed(',b'block commit(',b'block semantic_commit('):
  need(marker in old_owner['definitions']['step_impl'] and marker in step,'original transaction blocks retained')
 todo=['scalartypereply3323_valid_size'];found=set()
 while todo:
  name=todo.pop()
  if name in found:continue
  need(name in after,'complete read-only diagnostic helper closure');found.add(name);body=after[name]
  need(not any(token in body for token in (b'buffer.store(',b'buffer.fill',b'buffer.copy',b'buffer.try_new(',b'buffer.new(',b'owner.',b'borrow.',b'loan.')),'no state or ownership write in helper closure')
  todo.extend(x.decode() for x in re.findall(rb'"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"',body))
 need({name:pin(after[name]) for name in sorted(found)}==a['helper_read_only_complete_closure'],'all and only complete helper closure')
 # Independent unchanged type semantics are bound back to the prior complete source, not the failed native result.
 type_root=Path('/data/heptatorch-root-scalartype3308-r130-v2')
 type_raw=bind(type_root/'composed/aggregate.hepta',dict(bytes=10834921,sha256='3f252d5aa12663bce8b3bdb633729c503a80365473fb117cda432ecba1eb7022'));type_functions=functions(type_raw)
 type_gate=json.loads(bind(type_root/'composed/report.json',dict(bytes=5649,sha256='6fe8ddb7d964e2df44a56c75a0b1587500f2dabfb3b8570723dd9374ce3ddfef')))
 need(type_gate['functions']==3308 and len(type_gate['added'])==14 and all(after[n]==type_functions[n] for n in type_gate['added']) and after['command']==type_functions['command'],'all previous type bodies and dispatcher byte-identical')
 for root,want in type_gate['pure_semantic_closures'].items():
  pending=[root];closure=set()
  while pending:
   n=pending.pop()
   if n in closure:continue
   need(n.startswith('scalartype3294_') and n in after,'complete pure type call closure');closure.add(n);body=after[n]
   need(b'mutbuf' not in body and b'readbuf' not in body and not re.search(rb'\b(?:buffer\.|owner\.|syscall|memory\.)',body),'pure type semantics retain no state or host access')
   pending.extend(x.decode() for x in re.findall(rb'"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"',body))
  need({n:pin(after[n]) for n in sorted(closure)}==want,'every original pure semantic body preserved')
 contracts=json.loads(bind(type_root/'source/original-dispatch.json',type_gate['inputs']['original-dispatch.json']))
 for name,body in contracts.items():
  if name!='command':need(after[name]==body.encode(),'entire original17 entry/family contracts')
 oldkernel=bind(type_root/'source/kernels.hepta',type_gate['inputs']['kernels.hepta']);old_op=b'int.shr(choice12,shift)';new_op=b'int.shr.checked(choice12,shift)'
 need(oldkernel.count(new_op)==1 and not oldkernel.count(old_op) and pin(oldkernel.replace(new_op,old_op,1))==dict(bytes=19184,sha256='3629b1cd73aa8f6b91c2f7f050ee3b9126bc79b9f8179489b66e19d06298562a'),'whole original failed-kernel one-operation inverse retained')
 need(type_gate['valid_native_enum_domain']==[0,47] and type_gate['opcodes']==dict(can_cast=61100,promote_types=61101) and type_gate['semantic_errors']==dict(float8=259,index_a=261,index_b=262,invalid_enum=263,quantized=258,unsigned=260,unsupported=257),'identical declared type protocol')
 deps=json.loads(bind(paired/'source/builder-dependencies.json'));proofs=json.loads(bind(paired/'source/builder-inverses.json'))
 need(len(deps)==8 and deps==a['original_builder']==request['builder_pins'] and len(proofs)==3 and proofs==a['builder_derivations'],'complete original eight-input builder and three literal derivations')
 derived=a['derived_builder'];need(len(derived)==8 and p['derived_builder']==derived,'entire exact derived builder')
 dlock=json.loads(bind(paired/'derived-inputs.json',dict(bytes=1909,sha256='98775e4ccbb4ead75017350602cff0d30dbf49341388b06f878c2f5140eb57e9')))
 need(dlock=={str(paired/'composed/builder'/rel):w for rel,w in derived.items()},'all and only derived-input lock entries')
 replacements={'tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta':owners}
 for proof in proofs:
  orig=bind(paired/'source'/proof['original_name'],proof['original']);new=bind(paired/'source'/proof['derived_name'],proof['generated']);inverse(orig,new,proof)
  need(len(proof['edits'])==1 and bind(Path(request['builder'])/proof['path'])==orig,'exact entire original builder and one dependency identity change')
  replacements[proof['path']]=new
 need(len(replacements)==4,'only owner and three dependency identities changed')
 for rel,want in deps.items():
  orig=bind(Path(request['builder'])/rel,want);new=bind(paired/'composed/builder'/rel,derived[rel])
  need(new==replacements.get(rel,orig),'every original builder byte retained except declared source inverses')
 need({x.relative_to(paired/'composed/builder').as_posix() for x in (paired/'composed/builder').rglob('*') if x.is_file()}==set(derived),'exact full new builder census')
 need(a['original_compiler_linker_stack_limits_and_process_checks_preserved'] is True and a['original_source_inputs_unchanged'] is True,'unchanged strict original toolchain and process gates')
 part=json.loads(bind(paired/'partition/partition.json'));need(part['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN' and part['source_sha256']==SOURCE['sha256'] and part['functions']==3324 and part['units_planned']==63,'exact complete63 partition')
 bind(paired/'partition/manifest.json')
 builds=[]
 for label in ('native-first','native-second'):
  root=paired/label;record=p['builds'][label];b=json.loads(bind(root/'build.json',BUILDS[label]))
  need(record['build']==BUILDS[label] and record['native']==NATIVE and record['units']==63 and len(record['products'])==196,'exact whole product record')
  need(b['status']=='PASS_NATIVE_BUILD_ONLY' and b['functions']==3324 and b['source_sha256']==SOURCE['sha256'] and b['native_sha256']==NATIVE['sha256'] and b['native_bytes']==NATIVE['bytes'] and b['units_planned']==len(b['units'])==63 and len(b['processes'])==64 and b['objects_reused']==0 and b['all_inputs_unchanged'] is True and b['link_exit']==0,'complete actual63-unit cold build')
  need(b['limits']['image_bytes']==16777216 and b['linker_image16_derivation']['complete_original_source_inverse'] is True,'whole original linker limit and inverse')
  need(b['linker_image16_derivation']['original_sha256']=='1ddca6a1447ac514babbc6c5e0b990db27ea10d246cbdd4a7df1a1d229c5e30e' and b['units'][-1]['name']=='owners' and b['units'][-1]['source_sha256']==OWNERS['sha256'],'exact new support profile actually compiled')
  bind(root/'owners.hepta',OWNERS)
  need(b['compiler_sha256']=='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f' and b['linker_sha256']=='63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68','same exact native toolchain')
  need(all(x['compiler_exit']==0 and x['compiler_stderr_bytes']==0 for x in b['units']),'all63 complete successful compile units')
  for r in b['processes']:
   need(r['started'] is True and r['exit_code']==0 and r['stdout_EOF'] is True and r['stderr_EOF'] is True and r['stderr_bytes']==0,'all64 actual successful compiler/linker receipts')
  actual={}
  for f in sorted(root.rglob('*')):
   need(not f.is_symlink(),'no indirect cold products')
   if f.is_file() and f.name!='build.json':actual[f.relative_to(root).as_posix()]=dict(**pin(bind(f)),mode=stat.S_IMODE(f.lstat().st_mode))
  need(actual==record['products'],'all and only196 complete cold products and modes')
  for name,w in b['inputs'].items():bind(name,w)
  bind(root/'runtime.hepta',SOURCE);bind(root/'heptatorch',NATIVE)
  builds.append(dict(path=str(root),report=BUILDS[label],artifacts=actual))
 need(builds[0]['artifacts']==builds[1]['artifacts'],'all196 products and modes identical')
 need([x['phase'] for x in p['processes']]==['compose','partition','native-first','native-second'],'all four original cold stages')
 for row in p['processes']:
  r=row['terminal'];base=paired/'processes'/row['phase'];intent=json.loads(bind(base/'request.json'))
  need(json.loads(bind(base/'runner.json'))==r==json.loads(bind(base/'terminal.json')) and intent['argv']==r['argv'] and intent['timeout_seconds']==r['timeout_seconds'],'exact original cold stage intents and receipts')
  need(r['started'] is True and r['pid']>0 and r['exit_code']==0 and r['stdout_EOF'] is True and r['stderr_EOF'] is True and not any(r.get(k) for k in ('timed_out','error','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'complete actual cold stage termination')
  for channel in ('stdout','stderr'):bind(base/('runner.'+channel),dict(bytes=r[channel+'_bytes'],sha256=r[channel+'_sha256']))
 for name,w in ledger.items():need(pin(read(name))==w,'all complete bound inputs unchanged')
 comparison=dict(status='PASS_TWO_ACTUAL_COLD_BUILDS_ALL196_PRODUCTS_IDENTICAL',source=SOURCE,native=NATIVE,units=63,products=196,builds=builds)
 return dict(report=PAIR,source=SOURCE,native=NATIVE,products_per_build=196,units_per_build=63,inputs=ledger,comparison=comparison,cold_builds_repeated=False)


# The complete original3324 admission above is preserved and executed before the joined image.
_joint3335_original_admit = admit
def _joint3335_load(path, name):
 sp=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(sp)
 sp.loader.exec_module(module);return module
def admit(paired):
 import ast
 profile_path=Path(__file__).resolve().parent/'joint3335-profile.json'
 profile_raw=read(profile_path)
 need(pin(profile_raw)==dict(bytes=8421,sha256='57e51f2e0c7630ccbb6d97324059298f9a48e6db5fcbd6483b1a447bd7b18a73'),'exact whole independent3335 profile')
 P=json.loads(profile_raw);root=Path(paired)
 need(root.resolve()==Path(P['root']),'exact new joined3335 cold root')
 prior=_joint3335_original_admit(REPO)
 need(prior['source']==SOURCE and prior['native']==NATIVE and prior['units_per_build']==63
      and prior['products_per_build']==196 and prior['cold_builds_repeated'] is False,'entire original3324 contract executed')
 ledger=dict(prior['inputs'])
 def bind(path,want=None):
  path=Path(path);raw=read(path);actual=pin(raw)
  if want is not None:need(actual=={k:want[k] for k in ('bytes','sha256')},'entire joined input '+str(path))
  if str(path) in ledger:need(ledger[str(path)]==actual,'unchanged repeated joined input')
  ledger[str(path)]=actual;return raw
 def data(path,want=None):return json.loads(bind(path,want))
 bind(profile_path);bind(Path(__file__).resolve())
 pair=data(root/'report.json',P['pair']);gate=data(root/'composed/report.json',P['source_gate'])
 need(pair['schema']=='heptatorch.joint3335.paired-cold.r136.v1' and pair['status']=='PASS_COMPLETE_PAIRED_COLD_BUILD_ONLY'
      and pair['source']==P['source'] and pair['native']==P['native'] and pair['functions']==3335
      and pair['complete_products_identical'] is True and pair['all_inputs_unchanged'] is True
      and pair['error'] is None and pair['actual_native_application_executed'] is False
      and pair['numerical_qualification_transferred'] is False,'complete exact joined source and cold pair')
 bind(root/'controller.py',P['controller'])
 request=data(root/'request.json');lock=data(root/'inputs.json',P['inputs'])
 expected={str(root/'source'/name):want for name,want in P['package'].items()}
 expected.update({str(Path(P['builder'])/name):want for name,want in P['builder_pins'].items()})
 expected.update({str(REPO/'composed/aggregate.hepta'):SOURCE,P['supervisor']:SUPERVISOR,
                  P['compiler']:P['tool_pins']['compiler'],P['linker']:P['tool_pins']['linker']})
 need(lock==expected and len(lock)==22,'all22 original joined producer/builder/tool inputs')
 need(request['parent']==str(REPO/'composed/aggregate.hepta') and request['builder']==P['builder']
      and request['builder_pins']==P['builder_pins'] and request['root']==P['root']
      and request['compiler']==P['compiler'] and request['linker']==P['linker']
      and request['tool_pins']==P['tool_pins'] and request['supervisor']==P['supervisor'],'actual complete joined producer request')
 for name,want in lock.items():bind(name,want)
 index=data(root/'source/source-index.json',P['source_index'])
 need(set(index['files'])|{'source-index.json'}==set(P['package'])
      and {p.name for p in (root/'source').iterdir()}==set(P['package'])
      and index==gate['source_inputs'],'all ten whole joined source package inputs')
 for name,want in index['files'].items():need(want==P['package'][name],'exact complete source index cell')
 composer=bind(root/'source/compose.py');proof=data(root/'source/compose-inverse.json')
 need(pin(composer)==proof['derived'] and proof['complete_original_inverse'] is True,'whole joined composer derivation')
 rev=composer
 for edit in reversed(proof['edits']):
  at=edit['offset'];before=edit['before'].encode();after=edit['after'].encode()
  need(rev[at:at+len(after)]==after,'exact composer full-source inverse offset')
  rev=rev[:at]+before+rev[at+len(after):]
 need(pin(rev)==proof['original'] and hashlib.sha1(b'blob '+str(len(rev)).encode()+b'\0'+rev).hexdigest()==proof['original_git_blob'],'whole previous composer recovered')
 S=_joint3335_load(root/'source/basis-source-checker.py','joint3335_original_ssa')
 C=_joint3335_load(root/'source/basis-call-checker.py','joint3335_original_calls')
 parent=bind(REPO/'composed/aggregate.hepta',SOURCE);current=S.functions(parent)
 need(len(current)==3324,'complete previous3324 function population')
 helper=current['scalartypereply3323_valid_size'];need(pin(helper)==P['helper'] and parent.endswith(helper),'unchanged entire diagnostic helper')
 common=parent[:-len(helper)];need(pin(common)==P['common'] and common+helper==parent,'entire common3323 recovered')
 original=S.functions(common);need(len(original)==3323,'whole common function census')
 delta_raw=bind(root/'source/component-delta.hepta');delta=S.functions(delta_raw)
 need(b''.join(delta.values())==delta_raw,'all delta bytes are complete functions')
 inv=data(root/'source/component-inverse.json');component_gate=data(root/'source/component-admission.json')
 need(inv['parent']==inv['restored_parent']==P['common'] and inv['source']==P['component']
      and inv['complete_parent_inverse'] is True and component_gate['parent']==P['common']
      and component_gate['source']==P['component'] and component_gate['functions']==3334
      and component_gate['status']=='PASS_COMPLETE_SOURCE_INVERSE'
      and component_gate['whole_delta']==pin(delta_raw)
      and component_gate['whole_parent_inverse']==pin(bind(root/'source/component-inverse.json')),'exact complete independent3334 source identities')
 need(inv['append_order']==P['added']==component_gate['added'] and len(set(P['added']))==11
      and set(inv['replacements'])==set(P['changed'])==set(component_gate['changed'])
      and set(delta)==set(P['added'])|set(P['changed']) and not set(P['added'])&set(current),'exact four changes and eleven additions')
 need(component_gate['original_public_suffix_allocator_and_admission_unchanged'] is True
      and component_gate['private_allocator_checks_complete_unbound_gradients'] is True
      and component_gate['Saved_and_Owner_primitives_unchanged'] is True,'independent private allocator scope retained')
 component=common
 for name in sorted(P['changed']):
  row=inv['replacements'][name];before=row['original'].encode();after=row['replacement'].encode()
  need(original[name]==current[name]==before and delta[name]==after
       and pin(before)==row['original_identity'] and pin(after)==row['replacement_identity']
       and common[row['original_offset']:row['original_offset']+len(before)]==before,'entire old and new component bodies')
  need(component.count(before)==1,'one exact current replacement')
  proposed=component.replace(before,after,1)
  need(proposed.count(after)==1 and proposed.replace(after,before,1)==component,'every whole body inverse')
  component=proposed
 suffix=b''.join(delta[name] for name in P['added'])
 need(pin(suffix)==inv['appended'],'entire ordered appended component')
 component+=suffix
 need(pin(component)==P['component'] and bind(root/'composed/component3334.hepta',P['component'])==component,'all independent3334 bytes reproduced')
 restored=component[:-len(suffix)]
 for name in reversed(sorted(P['changed'])):
  row=inv['replacements'][name];before=row['original'].encode();after=row['replacement'].encode()
  need(restored.count(after)==1,'entire inverse body unique');restored=restored.replace(after,before,1)
 need(restored==common and restored+helper==parent,'both entire parent source inverses')
 source=bind(root/'composed/aggregate.hepta',P['source'])
 need(source==component+helper,'entire final3335 composition byte match')
 joined=S.functions(source)
 need(len(joined)==3335 and set(joined)==set(current)|set(P['added'])
      and all(joined[name]==body for name,body in current.items() if name not in P['changed']),
      'all3320 unrelated functions, all type semantics and full entry contracts unchanged')
 for name,want in P['protected_function_pins'].items():
  need(pin(joined[name])==want and joined[name]==current[name],'every protected whole function')
 need(component_gate['protected_function_pins']==gate['protected_function_pins']==P['protected_function_pins'],'complete protected-function census')
 for name,body in joined.items():S.check_function(name,body)
 externals=C.check_calls({n:b.decode() for n,b in current.items()},{n:b.decode() for n,b in joined.items()})
 need(externals==gate['external_calls'] and S.external(current)==S.external(joined),'all3335 complete SSA, call arities and dependency DAG')
 need(gate['status']=='PASS_COMPLETE_SOURCE_ONLY' and gate['parent']==SOURCE and gate['source']==P['source']
      and gate['functions']==3335 and gate['common']==P['common'] and gate['component']==P['component']
      and gate['changed']==P['changed'] and gate['added']==P['added'] and gate['whole_parent_inverse'] is True
      and gate['whole_component_parent_inverse'] is True and gate['whole_component_reproduced'] is True
      and gate['diagnostic_reply_source_unchanged'] is True,'actual full source gate matched by independent reconstruction')

 B=Path(P['builder']);partition_path='tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py'
 stem='tools/current_runtime/integrated_is_set_to1317_v1/'
 dense_root=Path(P['dense_source_root'])
 old_partition=bind(dense_root/'original-partition.py',P['partition_basis'])
 new_partition=bind(B/partition_path,P['partition_source'])
 partition_proof=data(dense_root/'partition-inverse.json',P['partition_proof'])
 need(partition_proof['original']==P['partition_basis'] and partition_proof['generated']==P['partition_source']
      and partition_proof['whole_original_inverse'] is True,'whole dense partition identities')
 reversed_partition=new_partition
 for edit in reversed(partition_proof['edits']):
  at=edit['offset'];before=edit['before'].encode();after=edit['after'].encode()
  need(reversed_partition[at:at+len(after)]==after,'complete dense inverse exact offset')
  reversed_partition=reversed_partition[:at]+before+reversed_partition[at+len(after):]
 need(reversed_partition==old_partition,'complete sealed original partition recovered')
 outside=[]
 for raw in (old_partition,new_partition):
  tree=ast.parse(raw)
  need(sum(isinstance(n,ast.FunctionDef) and n.name=='partition' for n in tree.body)==1,'one entire partition function')
  tree.body=[n for n in tree.body if not (isinstance(n,ast.FunctionDef) and n.name=='partition')]
  outside.append(ast.dump(tree,include_attributes=False))
 need(outside[0]==outside[1],'all non-partition syntax and strict checks retained')
 for relative,want in P['builder_pins'].items():
  new=bind(B/relative,want);old=bind(REPO/'composed/builder'/relative)
  need(new==(new_partition if relative==partition_path else old),'only exact partition body changes in all eight builder files')
  if relative==partition_path:need(old==old_partition,'complete old builder partition')
 need(len(P['builder_pins'])==8 and {p.relative_to(B).as_posix() for p in B.rglob('*') if p.is_file()}==set(P['builder_pins']),'entire dense builder census')
 partition=_joint3335_load(B/partition_path,'joint3335_exact_dense_partition')
 G=partition.build
 old_limits=data(REPO/'native-first/build.json')['limits']
 need(G.LIMITS['objects']==64 and G.LIMITS['functions']==256 and G.LIMITS['instructions']==8192
      and G.LIMITS['blocks']==2560 and G.LIMITS['source_bytes']==G.LIMITS['object_bytes']==1048576,'sealed whole native unit limits')
 rng=bind(B/(stem+'rng03.hepta'));owners=bind(B/(stem+'owners.hepta'))
 need(pin(owners)==dict(bytes=20509,sha256='7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806'),'entire same diagnostic Owner profile')
 units=partition.partition(source,rng,owners,'r136joint')
 need(len(units)==29,'complete deterministic29-unit partition')
 parsed=G.parse_source(source)
 manifest=dict(schema='heptatorch.complete-runtime-source.v1',name='joint3335-r136-v1',
   runtime=dict(path='runtime.hepta',sha256=P['source']['sha256'],**{k:parsed[k] for k in ('functions','blocks','instructions')}),
   units=[dict(name=n,path='units/'+n+'.hepta',sha256=pin(raw)['sha256']) for n,raw in units])
 manifest_raw=bind(root/'partition/manifest.json')
 need(manifest_raw==G.json_bytes(manifest),'whole exact independently regenerated manifest')
 need(bind(root/'partition/runtime.hepta',P['source'])==source,'whole actual partition input')
 for name,raw in units:need(bind(root/'partition/units'/(name+'.hepta'))==raw,'every entire29 compiled module source regenerated')
 def source_reader(path,expected=None):
  raw=bind(path)
  if expected is not None:need(pin(raw)['sha256']==expected,'whole checked module digest')
  return raw
 _,_,summary=G.check_sources(manifest,root/'partition',source_reader)
 part=data(root/'partition/partition.json')
 need(part['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN' and part['functions']==3335
      and part['units_planned']==29 and part['manifest_sha256']==pin(manifest_raw)['sha256']
      and all(part[k]==v for k,v in summary.items()) and part['compiler_executed'] is False
      and part['runtime_executed'] is False,'all source bodies, signatures, exports and module DAG independently checked')
 for path,digest in part['inputs'].items():need(pin(bind(path))['sha256']==digest,'complete actual partition input')
 def complete_process(r):
  need(r['started'] is True and r['exit_code']==0 and r['stdout_EOF'] is True and r['stderr_EOF'] is True
       and r['stderr_bytes']==0 and not any(r.get(k) for k in ('timed_out','execution_error','error','forced_cleanup',
          'cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')),'complete actual successful process')
 empty=dict(bytes=0,sha256=hashlib.sha256(b'').hexdigest());builds=[]
 for label in ('native-first','native-second'):
  where=root/label;record=pair['builds'][label];actual=data(where/'build.json',record['build'])
  need(actual['status']=='PASS_NATIVE_BUILD_ONLY' and actual['functions']==3335
       and actual['source_sha256']==P['source']['sha256'] and actual['native_sha256']==P['native']['sha256']
       and actual['native_bytes']==P['native']['bytes'] and actual['units_planned']==len(actual['units'])==29
       and len(actual['processes'])==30 and actual['objects_reused']==0 and actual['all_inputs_unchanged'] is True
       and actual['link_exit']==0 and actual['limits']==old_limits,'complete current cold build and every old object/module/link/stack limit')
  need(actual['compiler_sha256']==P['tool_pins']['compiler']['sha256']
       and actual['linker_sha256']==P['tool_pins']['linker']['sha256']
       and actual['linker_image16_derivation']==data(REPO/'native-first/build.json')['linker_image16_derivation'],'entire old native toolchain and image16 derivation')
  need(record['native']==P['native'] and record['units']==29 and len(record['products'])==94,'complete declared new build product census')
  need(bind(where/'manifest.json')==manifest_raw and bind(where/'runtime.hepta',P['source'])==source,'whole actual compiled manifest and aggregate')
  bind(where/'heptatorch',P['native'])
  required={'heptatorch','runtime.hepta','manifest.json','link.request.bin','link.stderr','toolchain/stack-module-compiler','toolchain/stack-linker-session'}
  for (name,raw),unit,receipt in zip(units,actual['units'],actual['processes']):
   need(name==unit['name']==receipt['name'] and unit['source_sha256']==pin(raw)['sha256']
        and unit['compiler_exit']==0 and unit['compiler_stderr_bytes']==0,'entire native compile unit attribution')
   need(bind(where/(name+'.hepta'))==raw,'whole compiler input module')
   obj=bind(where/(name+'.o'),dict(bytes=unit['object_bytes'],sha256=unit['object_sha256']))
   bind(where/(name+'.stderr'),empty);complete_process(receipt)
   need(pin(raw)==dict(bytes=receipt['input_bytes'],sha256=receipt['input_sha256'])
        and pin(obj)==dict(bytes=receipt['stdout_bytes'],sha256=receipt['stdout_sha256']),'whole actual compiler stdin/stdout pair')
   required.update(name+s for s in ('.hepta','.o','.stderr'))
  link=actual['processes'][-1];complete_process(link)
  need(link['name']=='link' and P['native']==dict(bytes=link['stdout_bytes'],sha256=link['stdout_sha256']),'complete linker output attribution')
  bind(where/'link.request.bin',dict(bytes=link['input_bytes'],sha256=link['input_sha256']));bind(where/'link.stderr',empty)
  for key,name in (('compiler','stack-module-compiler'),('linker','stack-linker-session')):bind(where/'toolchain'/name,P['tool_pins'][key])
  products={}
  for path in sorted(where.rglob('*')):
   need(not path.is_symlink(),'no indirect cold products')
   if path.is_file() and path.name!='build.json':
    products[path.relative_to(where).as_posix()]=dict(mode=stat.S_IMODE(path.lstat().st_mode),**pin(bind(path)))
  need(products==record['products'] and set(products)==required and len(products)==94,'all and only94 complete cold products and modes')
  for path,want in actual['inputs'].items():bind(path,want)
  stack=actual['stack']
  need(stack['required_stack_bytes']==stack['maximum_path_bytes']+stack['reserved_helper_and_startup_bytes']
       and stack['reserved_helper_and_startup_bytes']==old_limits['stack_reserve_bytes']
       and stack['required_stack_bytes']<=old_limits['stack_bytes'],'complete original stack envelope')
  builds.append(dict(path=str(where),report=record['build'],products=products))
 need(builds[0]['products']==builds[1]['products'],'two actual cold builds, all94 product bytes and modes identical')
 need([r['phase'] for r in pair['processes']]==['compose','partition','native-first','native-second'],'all four actual cold stages')
 for row in pair['processes']:
  directory=root/'processes'/row['phase'];r=row['terminal'];complete_process(r)
  need(r['pid']>0 and data(directory/'terminal.json')==r==data(directory/'runner.json'),'original complete process termination')
  intent=data(directory/'request.json')
  need(intent['argv']==r['argv'] and intent['timeout_seconds']==r['timeout_seconds'],'exact original stage intent')
  for channel in ('stdout','stderr'):bind(directory/('runner.'+channel),dict(bytes=r[channel+'_bytes'],sha256=r[channel+'_sha256']))
 for path,want in ledger.items():need(pin(read(path))==want,'all complete joined admission inputs unchanged')
 comparison=dict(status='PASS_TWO_ACTUAL_COLD_BUILDS_ALL94_PRODUCTS_IDENTICAL',source=P['source'],native=P['native'],
                 units=29,products=94,builds=builds)
 return dict(report=P['pair'],source=P['source'],native=P['native'],products_per_build=94,units_per_build=29,
  inputs=ledger,comparison=comparison,cold_builds_repeated=False,whole_original3324_admission_executed=True,
  complete3324_parent_inverse=True,complete3334_component_reproduced=True,all3320_unrelated_functions_unchanged=True,
  full_partition_inverse=True,numerical_qualification_transferred=False)
