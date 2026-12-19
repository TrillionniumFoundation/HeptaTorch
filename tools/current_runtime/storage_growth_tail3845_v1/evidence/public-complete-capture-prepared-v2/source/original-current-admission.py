"""Complete physical admission of storagegrowth3845 with the whole3844 parent gate."""
import gc,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE=dict(bytes=12613081,sha256='096c0d2d0247ab85fbf26cbad40cb2cacf0320acede7d15dc7ea8207b6d188c6')
PARENT=dict(bytes=12608599,sha256='7fa7698f10af69faf394a76c063987657fd3c2c7a51b188694d8a393f1a563bb')
NATIVE=dict(bytes=13402112,sha256='033efae27a773e81c8e939431571ad4e92be5ac0e37767a89297a016ff463d67')
PARENT_ADMISSION=dict(bytes=10067525,sha256='9816dfa0681432c06fbd8da54ed003b2d5d806c615a6c15f03d74afe0ab7789e')
GUARD=dict(bytes=19568,sha256='f93eecaba3fc2254b028929d241a8d2a2e7d9c37b7faa8d380f5a1e64a637f0b')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(s):return[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def admit(source_root,build_root,basis,read,*,source_package=None):
 source_root=Path(source_root).resolve(strict=True);build_root=Path(build_root).resolve(strict=True);basis=Path(basis).resolve(strict=True)
 ledger={};cache={};contents={}
 def R(path,want=None,mode=0o644):
  path=Path(path);s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==mode,'ordinary exact-mode complete input '+str(path))
  raw=read(path);need(type(raw)is bytes and ident(s)==ident(path.lstat())and len(raw)==s.st_size,'stable complete physical read')
  if isinstance(want,str):need(pin(raw)['sha256']==want,'entire expected SHA')
  elif want is not None:need(pin(raw)=={k:want[k]for k in('bytes','sha256')},'entire expected source '+str(path))
  row=dict(**pin(raw),mode=mode,physical=ident(s));key=str(path.resolve())
  need(key not in ledger or(ledger[key]==row and cache[key]==raw),'whole physical identity and bytes unchanged')
  content_key=(len(raw),row['sha256'])
  if content_key in contents:need(contents[content_key]==raw,'whole equality before immutable sharing');raw=contents[content_key]
  else:contents[content_key]=raw
  ledger[key]=row;cache[key]=raw;return raw
 def module(path,name,want=None):R(path,want);return load(path,name)
 def ordinary(path):
  mode=stat.S_IMODE(Path(path).lstat().st_mode);need(mode in(0o644,0o500),'original source/executable modes');return R(path,mode=mode)
 checker=module(HERE/'source_check.py','cumprod3844_complete_package_gate');package=checker.validate()
 for name,want in package['files'].items():R(HERE/name,want)
 E=module(HERE/'source_evidence.py','cumprod3844_complete_original_readers')
 binding_raw=R(build_root.parent/'portable-admission-inputs.json');binding=json.loads(binding_raw)
 need(binding['schema']=='heptatorch.storagegrowth3845.complete-physical-binding.v1','exact current input binding')
 roots={k:Path(v).resolve(strict=True)for k,v in binding['roots'].items()}
 required={'source_root','source_package','build_root','basis','runtime_package','projection_package','canonical',
           'previous_source_root','previous_build_root','previous_basis','previous_source_package',
           'previous_admission_package','previous_admission_report'}
 need(set(roots)==required and roots['source_root']==source_root and roots['build_root']==build_root
      and roots['basis']==basis and roots['source_package']==Path(source_package).resolve(strict=True),'entire physical roots')
 runtime=roots['runtime_package'];projection_root=roots['projection_package'];canonical_path=roots['canonical']
 need(source_root.parent==build_root.parent and projection_root==source_root.parent/'projection-package'
      and roots['source_package']==runtime/'source-package','actual current source locations')
 old_reader=roots['previous_admission_package']/'admission.py'
 need(R(old_reader)==R(HERE/'basis3844/admission.py'),'entire unchanged parent J source')
 L=module(old_reader,'cumprod3844_original_complete_parent3840')
 parent=L.admit(roots['previous_source_root'],roots['previous_build_root'],roots['previous_basis'],ordinary,source_package=roots['previous_source_package'])
 gc.collect();parent_raw=R(roots['previous_admission_report'],PARENT_ADMISSION)
 Q=module(HERE/'parent_reproduction.py','storagegrowth3845_parent_reproduction')
 parent_reproduction=Q.compare_parent(parent,parent_raw)
 need(parent['source']==PARENT and parent['native']==L.NATIVE and parent['units']==31 and parent['products_per_side']==66
      and parent['processes']==64 and parent['original_limits']==E.LIMITS,'all complete original parent predicates')
 runtime_names={name[len('runtime/'):]for name in package['files']if name.startswith('runtime/')}
 need(len(runtime_names)==37 and not any(p.is_symlink()for p in runtime.rglob('*'))
      and{p.relative_to(runtime).as_posix()for p in runtime.rglob('*')if p.is_file()}==runtime_names,'complete current37 production sources')
 for name in runtime_names:need(R(runtime/name)==R(HERE/'runtime'/name),'entire fixed current producer source')
 basis_record=json.loads(R(HERE/'basis3844/basis3840/basis3838/basis3837/basis-lock.json',E.BASIS_LOCK))
 need(len(basis_record['files'])==88 and basis_record['package_files']==86 and basis_record['toolchain_files']==2,'entire original88 basis')
 for row in basis_record['files']:
  need(R(basis/row['path'],row,row['mode'])==R(roots['previous_basis']/row['path'],row,row['mode']),'all actual current/parent basis sources and modes')
 for directory in('package','inputs/toolchain'):
  need({p.relative_to(basis).as_posix()for p in(basis/directory).rglob('*')if p.is_file()}
       =={r['path']for r in basis_record['files']if r['path'].startswith(directory+'/')},'entire current basis closure')
 guard_path=source_root.parent.parent/'report.json';guard_raw=R(guard_path,GUARD);guard=json.loads(guard_raw)
 need(guard['status']=='PASS_COMPLETE_3845_REPAIRED_SOURCE_AND_PAIRED_NATIVE_BUILD_ONLY'
      and guard['source']==SOURCE and guard['native']==NATIVE and guard['all_parent_inputs_unchanged'],'whole actual current producer')
 for path,want in guard['inputs'].items():R(Path(path),want)
 parent_source=roots['previous_source_root']/'aggregate.hepta';parent_source_raw=R(parent_source,PARENT)
 candidate_path=source_root/'aggregate.hepta';candidate=R(candidate_path,SOURCE)
 derive=module(runtime/'source-package/derive.py','cumprod3844_complete_source_derivation')
 expected,old,current=derive.derive(parent_source_raw)
 need(candidate==expected and len(current)==3845 and derive.TARGET=='storage_capacity'
      and derive.HELPER=='storagegrowth3845_increment' and all(current[n]==b for n,b in old.items()if n!=derive.TARGET),
      'whole fixed3844 inverse and all3843 untouched bodies')
 preparation=json.loads(R(source_root/'preparation.json',dict(bytes=1197,sha256='09fc468f4418d2dd2b1c22c045ca9e1c1748b20ba790a8542f31e66a711b1354')))
 need(preparation['source']==SOURCE and preparation['parent']==PARENT
      and preparation['edits']==[dict(before=derive.BEFORE,after=derive.AFTER)]
      and preparation['functions']==3845 and preparation['unchanged_functions']==3843
      and preparation['whole_parent_inverse']and preparation['whole_function_inverse']
      and preparation['Owner_transaction_implementation_unchanged'],'entire actual HIA derivation record')
 for name in(derive.TARGET,derive.HELPER):need(R(source_root/'functions'/(name+'.hepta'))==current[name],'each whole changed/helper body')
 need(R(source_root/'originals'/(derive.TARGET+'.hepta'))==old[derive.TARGET],'whole original storage-capacity body')
 F=module(HERE/'basis3844/basis3840/admission.py','storagegrowth3845_original_source_helpers')
 G,function_pins=F.explicit_functions(R(projection_root/'basis-joint-compose.py',E.COMPOSER).decode(),projection_root,R)
 need(function_pins==parent['frozen_source_functions'],'every original grammar/SSA/source verifier function')
 D=module(projection_root/'basis-build-portable.py','cumprod3844_original_dense',dict(bytes=18770,sha256='46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71'))
 C=module(projection_root/'basis-source-checker.py','cumprod3844_original_grammar');S=module(projection_root/'basis-ssa-slot-checker.py','cumprod3844_original_ssa')
 projection=E.projection_records(R,module,source_root,build_root,basis,projection_root,canonical_path,candidate,D,F.original_adapter_controls)
 original=R(build_root/'reachable/original-project/aggregate.hepta',E.ORIGINAL_PROJECTED)
 projected=R(build_root/'reachable/aggregate.hepta',E.PROJECTED)
 math={name:G.checked_math(raw,D,C,S)for name,raw in(('full3845',candidate),('original3639',original),('retained3641',projected))}
 need([math[n]['functions']for n in('full3845','original3639','retained3641')]==[3845,3639,3641]
      and all(r['highest_ssa_slot']<=2047 for r in math.values()),'all complete current source and SSA bounds')
 canonical=D.parse_source(R(canonical_path,E.CANONICAL))['definitions'];compiled=D.parse_source(projected)['definitions']
 need(len(canonical)==800 and set(canonical)<=set(compiled)and derive.TARGET in canonical,'every original800 selected name retained')
 need(all(compiled[n]==old[n]for n in canonical if n!=derive.TARGET),'all799 other selected current parent bodies retained')
 need(compiled[derive.TARGET]==current[derive.TARGET]and current[derive.TARGET].replace(derive.AFTER.encode(),derive.BEFORE.encode(),1)==old[derive.TARGET],
      'explicit whole selected storage-capacity body inverse; no old numeric qualification transfer')
 source_gate_raw=R(build_root/'complete-source.json',guard['complete_source_gate']);source_gate=json.loads(source_gate_raw)
 need(source_gate['whole_source_checks']==math and source_gate['source']==SOURCE and source_gate['projected']==E.PROJECTED
      and source_gate['unit_count']==31 and source_gate['external_calls']==30961
      and source_gate['status']=='PASS_COMPLETE_ORIGINAL_SOURCE_GATES_AFTER_31_UNIT_REPAIR'
      and source_gate['whole_current_parent_selected800_unchanged']is False
      and source_gate['selected800_changed_functions']==[derive.TARGET] and source_gate['selected800_changed_body_whole_inverse']
      and source_gate['complete3844_parent_inverse'] and source_gate['unchanged_other_parent_functions']==3843,
      'all full source checks independently reexecuted and selected changed body explicit')
 for path,want in source_gate['inputs'].items():R(Path(path),want)
 repair=E.repair_records(R,module,build_root,basis,projected,D,C,S)
 partition_root=build_root/'repaired/partition';manifest_raw=R(partition_root/'manifest.json');manifest=json.loads(manifest_raw)
 need(manifest['name']=='complete_dependency_refined_repacked3845_v1'and len(manifest['units'])==31,'complete actual final31 compiler inputs')
 for report_path in(build_root/'repaired/report.json',build_root/'repaired/refined32/report.json',partition_root/'report.json'):
  report=json.loads(R(report_path));E.original_physical_inputs(R,report['inputs'])
 pair_raw=R(build_root/'paired.json',guard['paired']);pair=json.loads(pair_raw)
 need(pair['schema']=='heptatorch.storagegrowth3845-retain800.paired-native.v1'
      and pair['status']=='PASS_COMPLETE_SOURCE_AND_IDENTICAL_PAIRED_NATIVE_BUILD_ONLY'
      and pair['source']==SOURCE and pair['projected_source']==E.PROJECTED and pair['native']==NATIVE
      and pair['projection_package']==E.PROJECTION_LOCK and pair['canonical']==E.CANONICAL,'whole current paired identities')
 need(pair['products_count']==len(pair['products'])==66 and pair['all_products_whole_bytes_and_modes_identical']
      and pair['original_phase_timeout_seconds']==1200 and pair['original_native_image_limit_bytes']==16777216
      and pair['all_inputs_unchanged'],'all original paired predicates')
 frozen=basis/'package/capacity/frozen-builder/tools/current_runtime';support=frozen/'integrated_is_set_to1317_v1'
 compiler=basis/'inputs/toolchain/stack-module-compiler';linker=basis/'inputs/toolchain/stack-linker-session'
 for name,want in pair['inputs'].items():R(Path(name),want,0o500 if Path(name)in(compiler,linker)else 0o644)
 expected_inputs={candidate_path,projection_root/'project.py',basis/'package/capacity/partition.py',support/'build_portable.py',
    frozen/'linker_image16_v1/portable.py',compiler,linker,support/'rng03.hepta',support/'owners.hepta',canonical_path,
    projection_root/'source-lock.json',runtime/'native-package/check_repaired.py',parent_source}
 expected_inputs|={projection_root/r['path']for r in json.loads(R(projection_root/'source-lock.json'))['files']}
 expected_inputs|={p for p in(runtime/'repair-package').rglob('*')if p.is_file()}
 expected_inputs|={p for p in(runtime/'source-package').rglob('*')if p.is_file()}
 need(set(pair['inputs'])==set(map(str,expected_inputs))and len(expected_inputs)==42,'all42 whole paired producer inputs')
 native=E.native_products(R,module,projected,build_root,partition_root,manifest_raw,manifest,pair,compiler,linker,basis,frozen)
 phases=production_records(R,roots,guard,pair,E)
 for path,row in list(ledger.items()):R(Path(path),row,row['mode'])
 return dict(schema='heptatorch.storagegrowth3845.complete-read-only-physical-admission.v1',
     status='PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION',source=SOURCE,projected_source=E.PROJECTED,native=NATIVE,
     units=31,products_per_side=66,processes=64,external_call_sites=30961,original_global_patch_capacity=32768,
     original_limits=E.LIMITS,all_actual_modes_and_executable_bits_verified=True,
     full_original_linker_frames_reconstructed=True,whole_object_stack_recomputed=True,
     all_inputs_whole_bytes_and_identity_rechecked=True,whole_parent_admission=parent,
     whole_parent_admission_original=pin(parent_raw),whole_parent_source_inverse=True,unchanged_parent_functions=3843,
     selected800_changed_functions=[derive.TARGET],selected800_changed_body_whole_inverse=True,
     parent_reexecution=parent_reproduction,
     complete_source_checks=math,complete_projection=projection,complete_repair=repair,
     complete_native=native,complete_producer_phases=phases,frozen_source_functions=function_pins,
     complete_source_package=package,portable_input_binding=pin(binding_raw),actual_guard=pin(guard_raw),
     source_gate=pin(source_gate_raw),paired=pin(pair_raw),inputs=ledger,
     original_phase_timeout_seconds=1200,new_native_executed=False,Torch_executed=False,
     numerical_qualification_granted=False,original35_qualified=False,full_PyTorch_rewrite_complete=False)

def production_records(R,roots,guard,pair,E):
 runtime=roots['runtime_package'];source=roots['source_root'];build=roots['build_root'];basis=roots['basis']
 projection=roots['projection_package'];canonical=roots['canonical'];parent=roots['previous_source_root']/'aggregate.hepta'
 support=basis/'package/capacity/frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1'
 portable=basis/'package/capacity/frozen-builder/tools/current_runtime/linker_image16_v1/portable.py'
 compiler=basis/'inputs/toolchain/stack-module-compiler';linker=basis/'inputs/toolchain/stack-linker-session'
 expected={
  'derive':[runtime/'source-package/derive.py','--parent',parent,'--output',source],
  'projection-package':[runtime/'prepare_projection.py','--package',roots['previous_source_root'].parent/'projection-package',
      '--parent',parent,'--candidate',source/'aggregate.hepta','--basis',basis,'--source-package',runtime/'source-package','--output',projection],
  'native':[runtime/'native-package/build.py','--source',source/'aggregate.hepta','--parent-source',parent,
      '--base',basis,'--projection-package',projection,'--canonical-source',canonical,'--repair-package',runtime/'repair-package',
      '--compiler',compiler,'--linker',linker,'--output',build]}
 direct=[]
 for name in('derive','projection-package','native'):
  folder=source.parent/(name+'-control');intent=json.loads(R(folder/'request-intent.json'));terminal=json.loads(R(folder/'runner.json'))
  argv=terminal['argv'];need(argv[1:4]==['-I','-S','-B']and Path(argv[0]).is_absolute()
      and argv==[argv[0],'-I','-S','-B',*map(str,expected[name])],'entire direct producer argv')
  need(intent==dict(argv=argv,timeout_seconds=1200,source=SOURCE),'entire direct producer request')
  need(terminal['started']and terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']
      and terminal['stderr_bytes']==0 and terminal['timeout_seconds']==1200 and not any(terminal.get(k)for k in E.BAD),
      'complete original direct process outcome and1200 budget')
  for channel in('stdout','stderr'):R(folder/('runner.'+channel),dict(bytes=terminal[channel+'_bytes'],sha256=terminal[channel+'_sha256']))
  direct.append(dict(name=name,directory=str(folder),receipt=terminal))
 need(guard['phases']==direct,'every complete original outer phase')
 py=direct[-1]['receipt']['argv'][0]
 expected={
  'project':[projection/'project.py','--source',source/'aggregate.hepta','--source-sha256',SOURCE['sha256'],
      '--builder',support/'build_portable.py','--output',build/'reachable','--canonical-source',canonical,
      '--expected-source-lock-sha256',E.PROJECTION_LOCK['sha256']],
  'partition':[basis/'package/capacity/partition.py','--runtime',build/'reachable/aggregate.hepta',
      '--rng',support/'rng03.hepta','--owners',support/'owners.hepta','--name','original35_joint3836_retain800_v1',
      '--prefix','retain800v1','--output',build/'original-partition'],
  'repair':[runtime/'repair-package/repair.py','--capacity-basis',basis/'package/capacity','--original-partition',build/'original-partition',
      '--runtime',build/'reachable/aggregate.hepta','--output',build/'repaired'],
  'complete-source':[runtime/'native-package/check_repaired.py','--source',source/'aggregate.hepta','--parent-source',parent,
      '--projection-package',projection,'--projection',build/'reachable','--repair',build/'repaired','--canonical',canonical,'--output',build/'complete-source.json']}
 for side in('native-first','native-second'):
  expected[side]=[portable,'--manifest',build/'repaired/partition/manifest.json','--source-root',build/'repaired/partition',
      '--compiler',compiler,'--linker',linker,'--output',build/side]
 phases=[]
 for name,args in expected.items():
  folder=build/(name+'-control');request=json.loads(R(folder/'request.json'));terminal=json.loads(R(folder/'terminal.json'))
  need(request==dict(argv=[py,'-I','-S','-B',*map(str,args)],timeout_seconds=1200,env={'PATH':''})
      and terminal['args']==request['argv']and terminal['name']==name and terminal['returncode']==0
      and terminal['both_eof']and terminal['timeout_seconds']==1200,'entire original subprocess request, outcome and bound')
  for channel in('stdout','stderr'):R(folder/(channel+'.bin'),terminal[channel])
  need(terminal['stderr']['bytes']==0,'whole empty original subprocess stderr')
  phases.append(terminal);need(json.loads(R(build/('phases-through-'+name+'.json')))==phases,'entire phase prefix chain')
 stdout=b''.join((json.dumps(t,sort_keys=True)+'\n').encode()for t in phases)+(json.dumps({k:v for k,v in pair.items()if k not in('products','inputs')},sort_keys=True)+'\n').encode()
 need(R(source.parent/'native-control/runner.stdout')==stdout,'entire original paired builder stdout')
 return dict(direct=direct,paired=phases,all_original_budgets_unchanged=True)
