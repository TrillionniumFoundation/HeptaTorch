import ast,hashlib,json,os,pathlib,resource,signal,stat,sys,time,zlib,types
from pathlib import Path
F=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns');watch={}
REQUEST_PIN={'bytes': 541065, 'sha256': 'a23fffc24d5d4852cf96ce6510506aa78fa068a3a2e4cafd595d9f2efc41bc32'}
OUTPUT_ROOT='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-comparison-controls-v1'
OUTPUT_ACTUAL='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-comparison-actual-v1'
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20))
def alarm(signum,frame):raise TimeoutError('complete bounded numerical source materialization')
signal.signal(signal.SIGALRM,alarm);signal.alarm(30)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())


def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()


def read(p,e=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),str(p);ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b


def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))


def tree(root,pins):
 root=Path(root);assert {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(pins),str(root)
 return {n:read(root/n,e)for n,e in pins.items()}


def finish_watch():
 for p,v in list(watch.items()):read(p,v)

def allowed_path(value):
 p=pathlib.Path(os.fsdecode(value));need(p.is_absolute() and '..' not in p.parts and p.resolve(strict=False).is_relative_to(out),'write remains in independent binding output')


def audit(event,args):
 if event=='subprocess.Popen' or event in ('os.system','os.fork','os.forkpty') or event.startswith(('os.exec','os.spawn','socket.connect')):
  raise ValueError('pure binding forbids process and network: '+event)
 if event=='import' and (args[0]=='torch' or str(args[0]).startswith('torch.')):raise ValueError('pure binding does not import Torch')
 if event=='open':
  p,mode,flags=args;writing=isinstance(mode,str) and any(c in mode for c in 'wax+') or isinstance(flags,int) and flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)
  if writing:
   need(phase=='publish' and not isinstance(p,int),'only complete create-only publication');allowed_path(p)
 if event in ('os.mkdir','os.chmod','os.remove','os.rmdir','os.rename','os.link','os.symlink'):
  need(phase=='publish' and event in ('os.mkdir','os.chmod'),'only exact fresh output creation');allowed_path(args[0])

qraw=sys.stdin.buffer.read(1048577)
assert len(qraw)<=1048576 and pin(qraw)==REQUEST_PIN
q=json.loads(qraw)
assert set(q)=={'schema','output','original_installation','original_files','source_index','source_preparation','cold','machine','old_ready','old_binding_report','metadata','extra_files','new_request','new_launch','whole_inverses','page_stack_binding'}
assert q['schema']=='r54.page-stack.original-numerical-rerun.preparation.v1' and q['output']==OUTPUT_ROOT
O=Path(OUTPUT_ROOT)
assert not O.exists()and not O.is_symlink()and O.parent.resolve(strict=True)==O.parent
out=O;phase='derive';sys.addaudithook(audit)
original=json.loads(read(q['original_installation']['path'],q['original_installation']))
assert original['status']=='PASS_COMPLETE_FROZEN_COMPARISON_INPUTS_AND_AST_ONLY'
assert original['files']==q['original_files'] and len(original['files'])==92
assert original['original_cases']==731 and original['original_calls']==2193 and original['added_cases']==1068 and original['added_calls']==3204
before={}
for name,row in sorted(original['files'].items()):
 p=Path(name);assert name and not p.is_absolute()and '..'not in p.parts and str(p)==name
 before[name]=read(row['path'],row)
assert len(before)==92 and sum(map(len,before.values()))==3064906
S=json.loads(read(q['source_index']['path'],q['source_index']))
assert S['schema']=='r54.copy-entry-phase64.complete110-input.v1'and(S['functions'],S['blocks'],S['instructions'],S['external_calls'],S['unit_count'])==(4470,44359,211317,26477,64)
assert S['qualification']is None and S['full_SOURCE_admission']is None and S['actual_native']is None
sources={}
for group,prefix,count in(('source82','source82/',82),('client14','client14/',14),('canonical_client14','canonical-client14/',14)):
 assert len(S[group])==count
 for name,row in sorted(S[group].items()):
  assert row['path']==q['cold']['candidate']+'/'+prefix+name
  raw=read(row['path'],row);sources[prefix+name]=pin(raw)
assert len(sources)==110 and len(S['limits'])==14 and S['limits']['image_bytes']==16777216
prep=json.loads(read(q['source_preparation']['path'],q['source_preparation']))
assert prep['status']=='PASS_COMPLETE110_SOURCE_PREPARATION_ONLY'and prep['source_index']==q['source_index']
assert(prep['source_members'],prep['changed_members'],prep['unchanged_members'])==(110,6,104)
assert prep['original64_gate_executed']is True and prep['original_limits']==S['limits']
assert q['cold']['source_index']==prep['composition_index']
composition=json.loads(read(q['cold']['source_index']['path'],q['cold']['source_index']))
assert composition['schema']=='heptatorch.integrated-compat.source110.r53.v1'and composition['status']=='PASS_INTEGRATED_SOURCE_ONLY'
assert composition['actual_source']is True and composition['unit_count']==64 and composition['files']==sources and composition['limits']==S['limits']
CR=json.loads(read(q['cold']['supervised_report']['path'],q['cold']['supervised_report']))
assert CR['schema']=='r54.page-stack.supervised-original65-build.v1'and CR['status']=='PASS_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD'
assert CR['original65_child_argv_cwd_env_runtime_observed']is True and CR['all65_children_completed']is True and len(CR['children'])==65
assert CR['source_index']==q['source_index']and CR['composition']==q['cold']['source_index']and CR['build']==q['cold']['build_report']and CR['native']==q['cold']['native']
B=json.loads(read(CR['build']['path'],CR['build']))
assert B['schema']=='heptatorch.complete-runtime-build.v1'and B['status']=='PASS_NATIVE_BUILD_ONLY'and B['objects_reused']is False
assert B['units_planned']==len(B['units'])==64 and len(B['processes'])==65 and len(B['inputs'])==70 and B['limits']==S['limits']
assert B['source_sha256']==sources['source82/tools/current_runtime/source/runtime.hepta']['sha256']
assert B['native_sha256']==CR['native']['sha256']and B['native_bytes']==CR['native']['bytes']==16773120
read(CR['native']['path'],CR['native'])
M=json.loads(read(q['machine']['report']['path'],q['machine']['report']))
assert M['schema']=='r54.page-stack.h-original65-all64-diagnostic-machine-readback.v1'and M['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and M['units_decoded']==64
assert M['source_index']==q['source_index']and M['native']==CR['native']and M['original65']==CR['build']
assert M['all14_limits_unchanged']and M['all64_call_matrices_recomputed']and M['whole_stack_longest_path_recomputed']and M['all_inputs_unchanged']
assert M['original65_child_argv_cwd_env_runtime_observed']is True and M['complete_machine_proof']==q['machine']['proof']
compressed=read(q['machine']['proof']['compressed']['path'],q['machine']['proof']['compressed'])
z=zlib.decompressobj();decoded=z.decompress(compressed,16<<20)+z.flush()
assert z.eof and not z.unused_data and not z.unconsumed_tail and pin(decoded)==q['machine']['proof']['decoded']
assert decoded.decode('utf-8').encode('utf-8')==decoded
old_ready_raw=read(q['old_ready']['path'],q['old_ready']);old_ready=json.loads(old_ready_raw)
old_binding=json.loads(read(q['old_binding_report']['path'],q['old_binding_report']))
assert old_binding['status']=='PASS_ACTUAL_REFERENCE_ENDPOINT_BINDING_ONLY'and old_binding['files']['NATIVE_REQUEST.ready.json']==q['old_ready']
assert(old_binding['original_cases'],old_binding['original_calls'],old_binding['added_cases'],old_binding['added_calls'])==(731,2193,1068,3204)
assert old_binding['reference_qualification']is None and old_binding['native_qualification']is None
after=dict(before)
assert set(q['metadata'])=={'repository/tests/r54_smallint_classify_v1/EXPECTED_SOURCE.json','repository/tests/r54_smallint_classify_v1/COMPLETE_SOURCE_INPUTS.json','repository/tests/r54_smallint_classify_v1/native_compare.py','repository/tests/r54_smallint_classify_v1/current_build.py'}
assert set(q['extra_files'])=={'repository/tests/r54_smallint_classify_v1/REFERENCE_PROVENANCE.py','repository/tests/r54_smallint_classify_v1/PAGE_STACK_BUILD_BINDING.py'}
for name,record in {**q['metadata'],**q['extra_files']}.items():
 data=record['whole_utf8'].encode();assert pin(data)=={k:record[k]for k in('bytes','sha256')};after[name]=data
expected=json.loads(after['repository/tests/r54_smallint_classify_v1/EXPECTED_SOURCE.json'])
assert expected['files']==sources and expected['limits']==S['limits']and expected['runtime']==sources['source82/tools/current_runtime/source/runtime.hepta']
assert expected['actual_supervised_report']==q['cold']['supervised_report']and expected['native_qualification']is None and expected['source_qualification']is None
assert expected['page_stack_binding']==q['page_stack_binding']and expected['page_stack_binding']['canonical_source_index']==q['source_index']and expected['page_stack_binding']['machine_report']==q['machine']['report']and expected['page_stack_binding']['machine_proof']==q['machine']['proof']
manifest=json.loads(after['repository/tests/r54_smallint_classify_v1/COMPLETE_SOURCE_INPUTS.json'])
assert manifest['schema']=='heptatorch.r54.smallint-classify.comparison-source-inputs.v1'and manifest['qualification']is None and len(manifest['files'])==90
assert manifest['files']=={name.removeprefix('repository/'):pin(raw)for name,raw in after.items()if name.startswith('repository/')and not name.endswith('/COMPLETE_SOURCE_INPUTS.json')}
assert sorted(n for n in before if before[n]!=after[n])==sorted(q['metadata'])
original_66=json.loads(after['repository/tests/r54_smallint_classify_v1/ORIGINAL_INPUTS.json']);assert len(original_66)==66
for name,wanted in original_66.items():assert pin(after['repository/'+name])==wanted
for label,inv in q['whole_inverses'].items():
 b=inv['before']['whole_utf8'].encode();a=inv['after']['whole_utf8'].encode();assert pin(b)=={k:inv['before'][k]for k in('bytes','sha256')}and pin(a)=={k:inv['after'][k]for k in('bytes','sha256')}
 work=b
 for step in inv['steps']:
  off,old,new=step['offset'],step['removed'].encode(),step['inserted'].encode()
  assert pin(work)==step['before']and work[off:off+len(old)]==old;work=work[:off]+new+work[off+len(old):];assert pin(work)==step['after']
 assert work==a
 for step in reversed(inv['steps']):
  off,old,new=step['offset'],step['removed'].encode(),step['inserted'].encode();assert work[off:off+len(new)]==new;work=work[:off]+old+work[off+len(new):]
 assert work==b
 if label in q['metadata']:assert b==before[label]and a==after[label]
 if label in q['extra_files']:assert b==b''and a==after[label]
new_request=q['new_request'];assert new_request['schema']==old_ready['schema']and new_request['ready']is True
assert new_request['cold']==q['cold']and new_request['source_manifest']==dict(path=str(O/'repository/tests/r54_smallint_classify_v1/COMPLETE_SOURCE_INPUTS.json'),**pin(after['repository/tests/r54_smallint_classify_v1/COMPLETE_SOURCE_INPUTS.json']))
assert new_request['legacy_reference']==old_ready['legacy_reference']and new_request['added_reference']==old_ready['added_reference']
assert new_request['output']==OUTPUT_ACTUAL
for key in('legacy_reference','added_reference'):
 row=new_request[key]['report'];ref=json.loads(read(row['path'],row));assert ref['status']=='PASS_ACTUAL_PINNED_TORCH_REFERENCE'
 assert ref['torch_git']=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e'and ref['torch_version']=='2.15.0+cpu'and ref['cpu_capability']=='AVX2'
 count,calls=(731,2193)if key=='legacy_reference'else(1068,3204)
 assert(ref['cases'],ref['calls'],ref['success_calls'],ref['error_calls'])==(count,calls,calls,0)
assert q['whole_inverses']['native_request']['before']['whole_utf8'].encode()==old_ready_raw and q['whole_inverses']['native_request']['after']['whole_utf8'].encode()==enc(new_request)
launch=q['new_launch'];assert launch['host']=='ai395'and launch['timeout_seconds']==1200 and launch['memory_max_bytes']==4<<30 and launch['nice']==19 and launch['env']=={}and launch['stdin']==''
assert launch['args']==['-I','-S','-B',str(O/'repository/tests/r54_smallint_classify_v1/native_compare.py'),'--request',str(O/'NATIVE_REQUEST.ready.json')]
assert q['whole_inverses']['native_launch']['after']['whole_utf8'].encode()==enc(launch)
syntax={}
for name,data in after.items():
 if name.endswith('.py'):ast.parse(data,filename=name);compile(data,name,'exec');syntax[name]=pin(data)
assert len(syntax)==75
finish_watch()
phase='publish'
O.mkdir(mode=0o700)
written={name:put(O/name,data)for name,data in sorted(after.items())}
for name,inv in q['whole_inverses'].items():put(O/'evidence'/((name.replace('/','__'))+'.whole-inverse.json'),enc(inv))
written['NATIVE_REQUEST.ready.json']=put(O/'NATIVE_REQUEST.ready.json',enc(new_request))
written['NATIVE_LAUNCH.ready.json']=put(O/'NATIVE_LAUNCH.ready.json',enc(launch))
argv_raw=Path('/proc/self/cmdline').read_bytes().split(b'\0')
assert argv_raw[-1]==b''and len(argv_raw)==7 and argv_raw[1:5]==[b'-I',b'-S',b'-B',b'-c']
put(O/'CONTROLLER.py',argv_raw[5])
put(O/'REQUEST.raw.json',qraw)
for name,row in written.items():assert read(row['path'],row)==(after[name]if name in after else enc(new_request)if name=='NATIVE_REQUEST.ready.json'else enc(launch))
# Actual full readers execute here with their original predicates and actual captures.
aggregate_path=O/'repository/tests/r54_smallint_classify_v1/native_compare.py'
aggregate=types.ModuleType('current_copy_phase64_original_numerical_preflight');aggregate.__file__=str(aggregate_path)
exec(compile(read(aggregate_path),str(aggregate_path),'exec'),aggregate.__dict__)
runtime=aggregate.module(aggregate.HERE/'runtime_support.py','current_reference_preflight_runtime')
repository,strict,cases,scopes,original_manifest=runtime.load()
cold_module=aggregate.module(aggregate.HERE/'current_build.py','current_actual_page_stack_cold_preflight')
cold_binder=cold_module.prepare(repository,aggregate.HERE,new_request['cold'],strict)
cold_arguments=(Path(new_request['cold']['build_report']['path']),Path(new_request['cold']['native']['path']),cold_binder.SOURCE_SHA256,Path(new_request['cold']['candidate'])/'source82/tools/current_runtime/source/runtime.hepta')
actual_cold_readback=cold_binder.bind(*cold_arguments)
assert actual_cold_readback['complete_cold_build_bound']is True and actual_cold_readback['machine_graph_reaudit_performed']is False
assert actual_cold_readback['complete_executed_toolchain_relation']['original24MiB_resource_test_preserved']is True
added_module=aggregate.module(aggregate.HERE/'reference_readback.py','current_reference_preflight_added')
provenance_module=aggregate.module(aggregate.HERE/'REFERENCE_PROVENANCE.py','current_reference_preflight_provenance')
reference_readers,reference_binding=provenance_module.bind(strict,repository,new_request,scopes.original_run,added_module)
actual_reference_readback={}
for role,key,count,calls in [('original731','legacy_reference',731,2193),('additional1068','added_reference',1068,3204)]:
 result=reference_readers[role](Path(new_request[key]['directory']))
 assert len(result[0])==len(result[1])==result[2]['cases']==count and result[2]['calls']==calls
 assert result[0]==(cases.legacy if role=='original731'else cases.added)
 assert reference_readers[role](Path(new_request[key]['directory']))==result
 actual_reference_readback[role]=dict(cases=count,calls=calls,complete_original_return=pin(enc(result)),all_original_predicates_executed=True,full_repeated_read_equal=True)
provenance_module.final_read(strict,reference_binding)
assert cold_binder.bind(*cold_arguments)==actual_cold_readback
finish_watch()
report=dict(schema='r54.page-stack.original-numerical-rerun.preparation.actual.v1',status='PASS_ORIGINAL731_AND1068_CURRENT_ENDPOINT_PREPARATION_ONLY',
 original_input_files=92,current_input_files=94,original_repository_files=89,current_repository_files=91,unchanged_original_files=88,changed_original_files=4,added_files=2,python_AST_and_compile=len(syntax),original66_inputs_unchanged=True,
 original_cases=731,original_calls=2193,added_cases=1068,added_calls=3204,all_original731_main_and_reader_code_objects_unchanged=True,all_original_numerical_controls_bytes_unchanged=True,actual_reference_readback=actual_reference_readback,complete_reference_binding=reference_binding,actual_cold_readback=actual_cold_readback,
 source_index=q['source_index'],cold=q['cold'],machine=q['machine'],reference_endpoints={k:new_request[k]for k in('legacy_reference','added_reference')},
 files=written,complete_inputs=watch,source_members=110,whole_inverses=8,resources=dict(cpu_seconds=15,alarm_seconds=30,memory_bytes=256<<20,outer_seconds=35),
 qualification=None,native_executed=False,torch_executed=False)
rp=put(O/'REPORT.json',enc(report));hp=put(O/'HANDOFF.json',enc(dict(status=report['status'],report=rp,native_request=written['NATIVE_REQUEST.ready.json'],native_launch=written['NATIVE_LAUNCH.ready.json'],qualification=None)))
print(json.dumps(dict(status=report['status'],report=rp,handoff=hp,native_request=written['NATIVE_REQUEST.ready.json'],native_launch=written['NATIVE_LAUNCH.ready.json']),sort_keys=True),flush=True)
