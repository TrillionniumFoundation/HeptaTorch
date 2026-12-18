#!/usr/bin/env python3
"""Read-only admission of the exact3308 cold pair with whole source inverse and all product bytes."""
import hashlib,importlib.util,json,re,stat
from pathlib import Path
SOURCE=dict(bytes=10834921,sha256='3f252d5aa12663bce8b3bdb633729c503a80365473fb117cda432ecba1eb7022')
NATIVE=dict(bytes=12255232,sha256='dcd774f7b6541784f7f67f9c30627607baaba465033a02291b55e80b20cbd56f')
PAIR=dict(bytes=86587,sha256='500106033ee8fe97edd3360e5b63349d57b50da7b0dc10aa84defbfccc14c8c8')
# Both whole build-report pins are read from the SHA-bound complete PAIR below.
LOCK=dict(bytes=5389,sha256='1810b770a36a212d6fa89a8109678ad5e2792da5328789b77e30877064eeec13')
BUILDER=dict(bytes=5827,sha256='e47ffcef9ff059332565f1177d73fb2c7975bfff9c32fa77e42b9517978deff3')
SUPERVISOR=dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
REPO=Path('/data/heptatorch-root-scalartype3308-r130-v2')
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
 need(p['schema']=='heptatorch.scalartype3308.paired-cold.r130.v2' and p['status']=='PASS_COMPLETE_PAIRED_COLD_BUILD_ONLY' and p['functions']==3308 and p['source']==SOURCE and p['native']==NATIVE and p['complete_products_identical'] is True and p['all_inputs_unchanged'] is True and p['actual_native_application_executed'] is False and p['numerical_qualification_transferred'] is False and p['error'] is None,'exact new3308 cold pair')
 need(paired.resolve()==REPO,'exact3308 capture root')
 bind(paired/'controller.py',BUILDER)
 lock=json.loads(bind(paired/'inputs.json',LOCK));need(len(lock)==27,'complete27 actual producer builder parent toolchain inputs')
 need(sum(w==SUPERVISOR for w in lock.values())==1,'one whole original supervisor in exact input map')
 for name,w in lock.items():
  rel=Path(name);need(rel.is_absolute() and '..' not in rel.parts,'explicit complete bound source input');bind(rel,w)
 bind(paired/'request.json')
 bind(paired/'composed/aggregate.hepta',SOURCE)
 a=json.loads(bind(paired/'composed/report.json',p['source_admission']))
 PARENT=dict(bytes=10815705,sha256='3b2556395ae1c4d8c032ad79805ade8920a5815e5d909fe5eac31af8444805a3')
 need(a['schema']=='heptatorch.scalartype3308.complete-source.r130.v1' and a['status']=='PASS_COMPLETE_SOURCE_ONLY' and a['source']==SOURCE and a['functions']==3308 and a['parent']==PARENT and a['whole_parent_inverse'] is True,'whole complete3308 source gate')
 index=json.loads(bind(paired/'source/source-index.json',a['source_index']))
 need(index['files']==a['inputs'] and len(index['files'])==14 and {x.name for x in (paired/'source').iterdir()}==set(index['files'])|{'source-index.json'},'whole fifteen-file producer source census')
 for name,w in a['inputs'].items():
  rel=Path(name);need(not rel.is_absolute() and '..' not in rel.parts,'contained source package input');bind(paired/'source'/rel,w)
 need(a['changed']==['command'] and len(a['added'])==14 and len(set(a['added']))==14 and a['all_other_3293_original_functions_unchanged'] is True and a['complete_original_command_fallback_preserved'] is True and a['original_frame_valid_family_entry_and_Owner_code_unchanged'] is True,'only outer dispatcher changed, all old entry and Owner predicates preserved')
 request=json.loads(bind(paired/'request.json'));parent=bind(request['parent'],PARENT);current=bind(paired/'composed/aggregate.hepta',SOURCE)
 def functions(raw):
  found=list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n',raw,re.M));out={m[1].decode():m[0] for m in found};need(len(out)==len(found),'unique complete function names');return out
 before=functions(parent);after=functions(current)
 need(len(before)==3294 and len(after)==3308 and set(after)==set(before)|set(a['added']) and {n for n in before if before[n]!=after[n]}=={'command'},'complete independent whole-function inventory inverse')
 alias=after['scalartype3294_previous_command'];need(alias.replace(b'fn scalartype3294_previous_command(',b'fn command(',1)==before['command'],'complete old dispatcher fallback')
 suffix=b''.join(after[n] for n in a['added']);need(current.endswith(suffix) and current[:-len(suffix)].replace(after['command'],before['command'],1)==parent,'entire ordered original aggregate byte inverse')
 contracts=json.loads(bind(paired/'source/original-dispatch.json'))
 for name,body in contracts.items():need(before[name]==body.encode() and (name=='command' or after[name]==body.encode()),'complete original17 dispatch/entry/family contracts')
 for root,want in a['pure_semantic_closures'].items():
  found=set();todo=[root]
  while todo:
   name=todo.pop()
   if name in found:continue
   need(name in after and name.startswith('scalartype3294_'),'entire pure semantic call closure');found.add(name);body=after[name]
   need(b'mutbuf' not in body and b'readbuf' not in body and not re.search(rb'\b(?:buffer\.|owner\.|syscall|memory\.)',body),'pure type semantics have no state/storage/host access')
   todo.extend(x.decode() for x in re.findall(rb'"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"',body))
  need({name:pin(after[name]) for name in sorted(found)}==want,'every whole pure semantic function bound')
 kernel=bind(paired/'source/kernels.hepta');old_op=b'int.shr(choice12,shift)';new_op=b'int.shr.checked(choice12,shift)'
 need(kernel.count(new_op)==1 and not kernel.count(old_op) and pin(kernel.replace(new_op,old_op,1))==dict(bytes=19184,sha256='3629b1cd73aa8f6b91c2f7f050ee3b9126bc79b9f8179489b66e19d06298562a'),'whole actual failed-kernel inverse at one compiler operation')
 need(a['valid_native_enum_domain']==[0,47] and a['opcodes']==dict(can_cast=61100,promote_types=61101) and a['semantic_errors']==dict(float8=259,index_a=261,index_b=262,invalid_enum=263,quantized=258,unsigned=260,unsupported=257),'entire declared public type protocol')
 part=json.loads(bind(paired/'partition/partition.json'));need(part['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN' and part['source_sha256']==SOURCE['sha256'] and part['functions']==3308 and part['units_planned']==63,'exact complete63 partition')
 bind(paired/'partition/manifest.json')
 builds=[]
 for label in ('native-first','native-second'):
  root=paired/label;record=p['builds'][label];b=json.loads(bind(root/'build.json',BUILDS[label]))
  need(record['build']==BUILDS[label] and record['native']==NATIVE and record['units']==63 and len(record['products'])==196,'exact whole product record')
  need(b['status']=='PASS_NATIVE_BUILD_ONLY' and b['functions']==3308 and b['source_sha256']==SOURCE['sha256'] and b['native_sha256']==NATIVE['sha256'] and b['native_bytes']==NATIVE['bytes'] and b['units_planned']==len(b['units'])==63 and len(b['processes'])==64 and b['objects_reused']==0 and b['all_inputs_unchanged'] is True and b['link_exit']==0,'complete actual63-unit cold build')
  need(b['limits']['image_bytes']==16777216 and b['linker_image16_derivation']['complete_original_source_inverse'] is True,'whole original linker limit and inverse')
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
