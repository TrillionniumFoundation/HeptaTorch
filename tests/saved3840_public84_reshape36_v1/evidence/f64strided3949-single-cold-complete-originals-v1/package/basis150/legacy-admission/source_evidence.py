"""Complete3840 source evidence after the unchanged full actual3838 admission."""
import ast,gc,hashlib,importlib.util,json,re,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE={'bytes': 12592828, 'sha256': '215c7185138cf782728dc0a919b3ff32193a6bf105134c28cb40fe72998daca1'}
PREVIOUS={'bytes': 12576479, 'sha256': '59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec'}
PARENT={'bytes': 12564779, 'sha256': '1b15b7fcfa5a5c0196c2fc14c707b818b62d284c49920c9c0fc2f545e70071d0'}
PROJECTED={'bytes': 11451849, 'sha256': '0fc12058621914abdf06f49b52e096a0fdb0469acef7939e972ed1580e577414'}
ORIGINAL_PROJECTION={'bytes': 11444465, 'sha256': 'ac296d1d2162fa5fbeeac6e87131fb6dc715ec60005d7041dcab693e976ccb85'}
PROJECTION_LOCK={'bytes': 2889, 'sha256': '9fa5a8e17cfb2dbc16c69b5a5354537758c07702511d574f44b90dd0ffedc9c0'}
RUNTIME_LOCK={'bytes': 5610, 'sha256': 'fc8b4e010b201fcdc983d2f10431c29371d8ec2a8c274353dea55476c161f6b4'}
PREVIOUS_ADMISSION={'bytes': 3249894, 'sha256': '58814b0b77d3fc0de6f78347e5dde1572c70c2fcfe540ee420ff1898461e826f'}
PREVIOUS_BINDING={'bytes': 3710, 'sha256': '8f8bf0fb74a632e0dd5ba5aeb611418bde7b32231d06c0e86e2363c06a591d07'}
CANONICAL=dict(bytes=2664217,sha256="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")
SUPERVISOR=dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
LIMITS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
PARTITION_LIMITS={k:v for k,v in LIMITS.items()if k!="image_bytes"}
PARTITION_LIMITS["link_bytes"]=8388608
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
ORIGINAL_NEGATIVE=["remove-publicly-reachable-body","discard-missing-original","alter-retained-body","reinsert-unreachable-body","mutate-removal-body"]
ADAPTER_NEGATIVE=["remove-original-reachable-body","omit-required-retained-root","reuse-original-projection-with-missing800","alter-complete-added-body","alter-complete-inverse-added-body","reinsert-unrequested-unreachable-body"]
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def receipt(t,seconds):
 need(t["started"]and t["exit_code"]==0 and t["stdout_EOF"]and t["stderr_EOF"]and t["stderr_bytes"]==0 and t["timeout_seconds"]==seconds and not any(t.get(k)for k in BAD),"entire original supervised terminal")
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def whole_inverse(before,after,d):
 need(pin(before)==d["original"]and pin(after)==d["derived"],"whole inverse input identities");value=before
 for e in d["changes"]:
  a,b=e["before"].encode(),e["after"].encode();need(value.count(a)==e["count"],"unique complete forward edit");value=value.replace(a,b)
 need(value==after,"whole forward result")
 for e in reversed(d["changes"]):
  a,b=e["before"].encode(),e["after"].encode();need(value.count(b)==e["count"],"unique complete inverse edit");value=value.replace(b,a)
 need(value==before,"whole original recovered")
def ident(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def validate_preflight(p,outer,*,expected_preflight):
 need(p['schema']=='heptatorch.original800.retain-projection-preflight.v1'and p['status']=='PASS_ORIGINAL800_PROJECTION_AND_ORIGINAL_CAPACITY_SOURCE_ONLY','actual original complete capacity preflight')
 need(p['source']==SOURCE and p['original_projection']==ORIGINAL_PROJECTION and p['projected']==PROJECTED and p['source_lock']==PROJECTION_LOCK and p['functions']==3636,'whole projected source and adapter identities')
 need(p['original_negative_controls']==ORIGINAL_NEGATIVE and p['adapter_negative_controls']==ADAPTER_NEGATIVE,'all five original and six adapter refusals')
 need(p['complete_two_layer_inverse']and p['all_original800_in_actual_partition']and p['additional_roots']==['conv_no_grad_forward','conv_term_forward']and p['added_functions']==['conv_term_forward','conv_no_grad_forward'],'complete original800 retention and both inverses')
 cap=p['partition_capacity'];need(cap['status']=='PASS_SOURCE_ONLY'and cap['units']==len(p['units'])==31 and cap['external_call_sites']==31609 and cap['global_patch_capacity']==32768,'original31 units and32768 global call capacity')
 need(cap['external_call_sites']<=cap['global_patch_capacity']and cap['conservative_instruction_ceiling']==7000 and max(x['instructions']for x in cap['source_units'])<=7000,'original global and per-unit capacities')
 need(cap['all_complete_function_bodies_unchanged']and cap['all_original_unit_limits_preserved']and cap['original_unit_limits']==PARTITION_LIMITS and cap['complete_original_partition_source_inverse']and cap['partition_derivation']['complete_original_file_inverse'],'complete original partition and limits')
 need(p['unchanged_required_image_capacity_bytes']==16777216 and p['pure_source_audit']==dict(process_attempts=0,Torch_import_attempts=0),'original image boundary and source audit')
 need(not any(p[k]for k in ('compiler_executed','linker_executed','native_executed','Torch_executed','original35_qualified','original_F64_1124_1175_qualified','whole_pytorch_rewrite_complete')),'source-only scope')
 run=p['original_partition_execution'];need(run['exit_code']==0 and run['stderr']==pin(b'')and run['mode']=='complete_original_main_in_same_checked_process','actual entire partition execution')
 for name,want,count in [('full3836',SOURCE,3840),('original3630',ORIGINAL_PROJECTION,3634),('retained800',PROJECTED,3636)]:
  x=p['whole_source_checks'][name];need(x['source']==want and x['functions']==count and x['complete_original_parser_and_all_function_checks']and x['complete_call_DAG']and x['highest_ssa_slot']<=2047,'whole original source checks '+name)
 need(outer['schema']=='heptatorch.original800.supervised-retain-projection.v1'and outer['status']=='PASS_SUPERVISED_SOURCE_PREFLIGHT_ONLY'and outer['inner_report']==expected_preflight and outer['source_lock']==PROJECTION_LOCK and outer['original_phase_seconds']==1200,'original complete source supervisor')
 receipt(outer['terminal'],1200)

ROOT_NAMES=('source_root','source_package','basis','build_root','previous_source_root','previous_build_root','previous_source_package','previous_admission_package','previous_admission_report','source_request','source_control','projection_package','preflight','runtime_package','original_projection_package','canonical')
REPORT_NAMES=('source_proof','source_request','source_terminal','projection_adaptation','projection_supervisor_request','preflight','supervised_preflight','previous_admission','paired','native_request','native_terminal','preflight_wrapper_request','preflight_wrapper_terminal','guard_report')
def context(binding,source_root,build_root,basis,source_package):
 need(set(binding)=={'schema','roots','reports'}and binding['schema']=='heptatorch.joint3840.explicit-current-physical-inputs.v1','closed current3840 binding')
 need(set(binding['roots'])==set(ROOT_NAMES)and set(binding['reports'])==set(REPORT_NAMES),'all explicit current roots/report identities')
 roots={k:Path(v)for k,v in binding['roots'].items()}
 need(all(p.is_absolute()and '..'not in p.parts for p in roots.values()),'absolute explicit current roots')
 for k,p in [('source_root',source_root),('build_root',build_root),('basis',basis),('source_package',source_package)]:need(roots[k].resolve(strict=True)==p.resolve(strict=True),'actual caller root '+k)
 need(roots['source_package']==roots['runtime_package']/'source-package'and roots['projection_package']==source_root/'projection-package'and roots['build_root']==source_root.parent/'native/build'and roots['source_control']==source_root.parent/'source-control'and roots['source_request']==roots['source_control']/'request-intent.json'and roots['preflight']==source_root.parent/'projection/preflight/report.json','entire actual output/source layout')
 for row in binding['reports'].values():need(set(row)=={'bytes','sha256'}and type(row['bytes'])is int and row['bytes']>=0 and re.fullmatch('[0-9a-f]{64}',row['sha256']),'complete actual original report pin')
 need(binding['reports']['previous_admission']==PREVIOUS_ADMISSION,'complete fixed actual parent original')
 return roots

def focused_report(component,parent,candidate,D,F,C):
 oldb=D.functions(parent);newb=D.functions(candidate);need(len(oldb)==3838 and len(newb)==3840,'entire current and parent populations')
 expected=parent;changes={}
 for name,fn in [('f32savedfill3838_incoming_valid',D.incoming),('f32savedfill3836_metadata',D.metadata)]:
  text,edits=fn(oldb[name].decode());raw=text.encode();need(newb[name]==raw and expected.count(oldb[name])==1,'whole old/new Saved body')
  expected=expected.replace(oldb[name],raw,1);v=text
  for e in reversed(edits):need(v.count(e['after'])==1,'one complete reverse edit');v=v.replace(e['after'],e['before'],1)
  need(v.encode()==oldb[name],'entire old function recovered');changes[name]=dict(before=pin(oldb[name]),after=pin(raw),edits=edits)
 additions={'f32savedfill3840_saved_refs':D.saved_reader(oldb['binary_saved_audit'].decode()).encode(),'f32savedfill3840_retained_valid':component['retained_valid.hepta']}
 suffix=b''.join(additions.values());need(expected+suffix==candidate and set(newb)==set(oldb)|set(additions),'entire candidate from exact parent and only two additions')
 need(all(newb[n]==b for n,b in additions.items())and all(newb[n]==oldb[n]for n in set(oldb)-set(changes)),'complete two helpers and3836 unchanged bodies')
 restored=candidate[:-len(suffix)]
 for n in reversed(list(changes)):restored=restored.replace(newb[n],oldb[n],1)
 need(restored==parent,'whole actual parent inverse')
 old={n:b.decode()for n,b in oldb.items()};new={n:b.decode()for n,b in newb.items()};full_blocks=full_ssa=0
 for body in new.values():
  _,blocks,types=F.P.parse(body);full_blocks+=len(blocks);full_ssa+=len(types)
 structure={}
 for name in[*changes,*additions]:
  _,blocks,types=F.P.parse(new[name]);calls=F.P.call_abis(new[name],new);structure[name]=dict(body=pin(newb[name]),blocks=len(blocks),SSA_names=len(types),calls=calls)
 domain=F.check_domains(old,new);negative=C.controls(F,old,new)
 need(len(domain['cases'])==54 and domain['positive']==16 and domain['negative']==38 and len(negative)==17,'all54 source domains/17 actual semantic refusal controls')
 report=dict(schema='heptatorch.f32_saved_binary_retains3840.focused_source.v1',status='PASS_FOCUSED_SOURCE_ONLY',parent=pin(parent),candidate=pin(candidate),whole_parent_inverse=True,unchanged_functions=3836,functions=3840,full_global_SSA_names=full_ssa,full_blocks=full_blocks,structure=structure,changes=changes,domains=domain,negative_controls=negative,old_binary_saved_audit_unchanged=True,old_saved_versions_remain_until_backward=True,read_only_accepted_census=True,word_memory_primitives=['getw','putw','so_uget','so_uput'],native_executed=False,Torch_executed=False,all_inputs={n:pin(b)for n,b in component.items()},whole_original_projection_capacity_gate_pending=True,full_parent_physical_admission_pending=True,numeric_qualification_granted=False)
 preparation=dict(schema='heptatorch.f32-saved-binary-retains3840.preparation.v1',status='SOURCE_DERIVED_NOT_QUALIFIED',parent=PREVIOUS,source=pin(candidate),functions=3840,unchanged=3836,changed={n:dict(before=pin(oldb[n]),after=pin(newb[n]))for n in changes},added={n:pin(b)for n,b in additions.items()},edits={n:r['edits']for n,r in changes.items()},saved_reader_whole_inverse=dict(before=oldb['binary_saved_audit'].decode(),after=additions['f32savedfill3840_saved_refs'].decode()),whole_parent_inverse_equal=True,native_executed=False,reference_reexecuted=False)
 return report,preparation,changes,additions

def projection_values(component,parent,candidate,originals,D,B,P,owners,rng):
 old=D.functions(parent);new=D.functions(candidate);replacements={n:fn(old[n].decode())[0].encode()for n,fn in [('f32savedfill3838_incoming_valid',D.incoming),('f32savedfill3836_metadata',D.metadata)]}
 added={'f32savedfill3840_saved_refs':D.saved_reader(old['binary_saved_audit'].decode()).encode(),'f32savedfill3840_retained_valid':component['retained_valid.hepta']}
 def original(raw):
  modules,definitions,edges,roots,reached=P.graph(B,raw,owners,rng);header=raw[:raw.index(b'fn ')]
  return header+b''.join(body for n,body in modules['core']['definitions'].items()if('core',n)in reached)
 before=original(parent);after=original(candidate);policy=json.loads(originals['policy.json'])
 need(pin(parent)=={k:policy['source'][k]for k in('bytes','sha256')}and pin(before)=={k:policy['original_projection'][k]for k in('bytes','sha256')},'entire actual old projection and source')
 recovered=after
 for n,b in added.items():need(recovered.count(b)==1,'complete new helper stays reachable');recovered=recovered.replace(b,b'',1)
 for n,b in reversed(list(replacements.items())):need(recovered.count(b)==1,'one projected body inverse');recovered=recovered.replace(b,old[n],1)
 need(recovered==before,'entire old projection delta inverse')
 newpolicy=json.loads(originals['policy.json']);newpolicy['source']=dict(**pin(candidate),functions=3840);newpolicy['original_projection']=dict(**pin(after),functions=B.parse_source(after)['functions'])
 text=originals['policy.json'].decode();edits=[]
 for k in('source','original_projection'):
  a=json.dumps(policy[k],indent=2).replace('\n','\n  ');b=json.dumps(newpolicy[k],indent=2).replace('\n','\n  ')
  need(text.count(a)==1,'one complete old policy value');text=text.replace(a,b,1);edits.append(dict(key=k,before=a,after=b))
 policynew=text.encode();need(json.loads(policynew)==newpolicy and len(policynew)==len(originals['policy.json']),'only two full policy values')
 back=text
 for e in reversed(edits):need(back.count(e['after'])==1,'one complete policy reverse');back=back.replace(e['after'],e['before'],1)
 need(back.encode()==originals['policy.json'],'entire old policy recovered')
 oldsha=pin(originals['policy.json'])['sha256'];newsha=pin(policynew)['sha256'];locktext=originals['source-lock.json'].decode();need(locktext.count(oldsha)==1,'one old policy lock row')
 locknew=locktext.replace(oldsha,newsha,1).encode();need(locknew.decode().replace(newsha,oldsha,1).encode()==originals['source-lock.json'],'entire old lock recovered')
 outputs=dict(originals,**{'policy.json':policynew,'source-lock.json':locknew})
 report=dict(schema='heptatorch.saved3840.projection-source-derivation.v1',status='PASS_EXACT_SOURCE_AND_PROJECTION_INVERSES_ONLY',parent=pin(parent),source=pin(candidate),original_parent_projection=pin(before),original_projection=pin(after),source_lock=pin(locknew),policy_inverse=dict(before=pin(originals['policy.json']),after=pin(policynew),edits=edits),lock_inverse=dict(before=pin(originals['source-lock.json']),after=pin(locknew),only_changed_row='policy.json'),unchanged12_files={n:pin(b)for n,b in originals.items()if n not in('policy.json','source-lock.json')},original_budgets_unchanged=policy['budgets']==newpolicy['budgets'],whole_parent_inverse=True,whole_projection_delta_inverse=True,compiler_executed=False,native_executed=False,numeric_qualification_granted=False)
 return outputs,report

def validate_source_request(request,source_root,runtime,roots):
 need(type(request)is dict and set(request)=={'argv','cwd','timeout_seconds','original_supervisor'},'whole actual four-key source request')
 need(request['timeout_seconds']==1200 and type(request['timeout_seconds'])is int and request['original_supervisor']==SUPERVISOR and request['cwd']==str(source_root.parent),'actual original source budget/supervisor/cwd')
 names=['--parent-source-root','--parent-build-root','--basis','--parent-source-package','--parent-admission-package','--parent-admission-original','--parent-projection-package','--canonical-source','--output']
 values=[roots['previous_source_root'],roots['previous_build_root'],roots['basis'],roots['previous_source_package'],roots['previous_admission_package'],roots['previous_admission_report'],roots['original_projection_package'],roots['canonical'],source_root]
 argv=request['argv'];need(type(argv)is list and len(argv)==23 and all(type(x)is str for x in argv),'all23 actual source arguments')
 need(Path(argv[0]).is_absolute()and argv[1:5]==['-I','-S','-B',str(runtime/'source_stage.py')]and argv[5::2]==names and argv[6::2]==list(map(str,values)),'entire original actual source argv and every input path')
 need(all('..'not in Path(x).parts for x in[argv[0],argv[4],*argv[6::2]]),'bounded actual absolute arguments')
 return argv

def admit(source_root,source_package,projection_package,preflight,basis,canonical,read,*,binding,previous,math):
 roots=context(binding,source_root,Path(binding['roots']['build_root']),basis,source_package);pins=binding['reports'];ledger={}
 def R(path,want=None,mode=0o644,physical=None):
  path=Path(path);s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==mode,'complete regular exact-mode input '+str(path));b=read(path)
  need(type(b)is bytes and ident(s)==ident(path.lstat())and len(b)==s.st_size,'whole stable callback bytes')
  if want is not None:need(pin(b)=={k:want[k]for k in('bytes','sha256')},'entire expected source input '+str(path))
  if physical is not None:need(ident(s)==physical,'same recorded actual physical identity '+str(path))
  row=dict(**pin(b),mode=mode,physical=ident(s));key=str(path.resolve())
  if key in ledger:need(ledger[key]==row,'whole physical input unchanged')
  ledger[key]=row;return b
 def module(path,name,want=None):R(path,want);return load(path,name)
 runtime=roots['runtime_package'];lock_raw=R(runtime/'package-lock.json',RUNTIME_LOCK);lock=json.loads(lock_raw);names={r['path']for r in lock['files']}|{'package-lock.json'}
 need(lock['schema']=='heptatorch.saved3840.closed-production-package.v1'and len(lock['files'])==29 and len(names)==30 and not any(p.is_symlink()for p in runtime.rglob('*'))and {p.relative_to(runtime).as_posix()for p in runtime.rglob('*')if p.is_file()}==names,'entire30 original source/phase/controller closure')
 for row in lock['files']:
  need(row['mode']==0o644,'ordinary frozen source mode');need(R(runtime/row['path'],row)==R(HERE/'runtime'/row['path'],row),'whole frozen original production source')
 need(R(HERE/'runtime/package-lock.json',RUNTIME_LOCK)==lock_raw,'whole production package lock copy')
 need(previous['source']==PREVIOUS and previous['units']==31 and previous['products_per_side']==66 and previous['processes']==64 and previous['external_call_sites']==31568 and previous['original_limits']==LIMITS and previous['all_inputs_whole_bytes_and_identity_rechecked'],'entire actual3838 parent J required')
 previous_raw=R(roots['previous_admission_report'],PREVIOUS_ADMISSION);need(encode(dict(previous,audit=dict(process_attempts=0,Torch_import_attempts=0)))==previous_raw,'entire parent API/actual original standalone join')
 need(R(source_root/'parent-admission-original.json',PREVIOUS_ADMISSION)==previous_raw,'entire copied original parent report')
 parent_binding=R(roots['previous_build_root'].parent/'portable-admission-inputs.json',PREVIOUS_BINDING)
 need(R(source_root/'parent-physical-binding.json',PREVIOUS_BINDING)==parent_binding,'entire original actual parent path declaration')
 pb=json.loads(parent_binding);need(Path(pb['roots']['projection_package'])==roots['original_projection_package']and Path(pb['roots']['canonical'])==canonical,'actual original projection/canonical source paths')
 stage=module(runtime/'source_stage.py','saved3840_actual_complete_parent_source_stage');need(stage.SOURCE==SOURCE and stage.PARENT==PREVIOUS and stage.PROJECTION_LOCK==PROJECTION_LOCK and stage.package(R)==RUNTIME_LOCK,'entire actual source stage package gate')
 native_inverse=stage.native_inverse(R)
 request_raw=R(roots['source_request'],pins['source_request']);request=json.loads(request_raw);argv=validate_source_request(request,source_root,runtime,roots)
 terminal_raw=R(roots['source_control']/'terminal.json',pins['source_terminal']);terminal=json.loads(terminal_raw);receipt(terminal,1200)
 need(terminal['argv']==argv and R(roots['source_control']/'runner.json')==terminal_raw,'whole source process argument and duplicate terminal')
 for channel in('stdout','stderr'):R(roots['source_control']/('runner.'+channel),dict(bytes=terminal[channel+'_bytes'],sha256=terminal[channel+'_sha256']))
 parent=R(roots['previous_source_root']/'joint3838/aggregate.hepta',PREVIOUS);candidate=R(source_root/'grafted/aggregate.hepta',SOURCE)
 D=module(source_package/'derive.py','saved3840_complete_derive');F=module(source_package/'focused_check.py','saved3840_full_domain');C=module(source_package/'source_check.py','saved3840_full_source_checker')
 component={p.name:R(p)for p in source_package.iterdir()if p.is_file()};need(len(component)==7 and C.package()==component,'closed complete original7 focused/graft sources')
 focused,preparation,changes,added=focused_report(component,parent,candidate,D,F,C)
 focused_raw=R(source_root/'focused-source.json');need(encode(focused)==focused_raw,'entire actual focused report independently regenerated')
 preparation_raw=R(source_root/'grafted/preparation.json');need(encode(preparation)==preparation_raw,'whole original current preparation report regenerated')
 for name,row in changes.items():need(R(source_root/'grafted/functions'/(name+'.hepta'),row['after'])==D.functions(candidate)[name]and R(source_root/'grafted/originals'/(name+'.hepta'),row['before'])==D.functions(parent)[name],'complete changed function original/output files')
 for name,raw in added.items():need(R(source_root/'grafted/functions'/(name+'.hepta'),pin(raw))==raw,'complete new helper output')
 need(R(source_root/'grafted/originals/binary_saved_audit.hepta')==D.functions(parent)['binary_saved_audit'],'whole original Saved audit output')
 G,g_functions,B,grammar,SSA=math;need(g_functions==previous['frozen_source_functions']and B.LIMITS==PARTITION_LIMITS,'all original frozen source functions/parser limits')
 original_root=roots['original_projection_package'];originals={p.name:R(p)for p in original_root.iterdir()if p.is_file()};need(len(originals)==14 and pin(originals['source-lock.json'])==stage.OLD_PROJECTION_LOCK,'whole original14 actual parent projection closure')
 original_lock=json.loads(originals['source-lock.json']);need(set(originals)=={r['path']for r in original_lock['files']}|{'source-lock.json'}and len(original_lock['files'])==13,'closed original projection sources')
 for row in original_lock['files']:need(pin(originals[row['path']])=={k:row[k]for k in('bytes','sha256')},'complete original projection source pin')
 support=basis/'package/capacity/frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1';owners=R(support/'owners.hepta');rng=R(support/'rng03.hepta');P=module(original_root/'basis-project.py','saved3840_original_projector')
 projection_values_actual,projection_derivation=projection_values(component,parent,candidate,originals,D,B,P,owners,rng)
 need({p.name for p in projection_package.iterdir()}==set(projection_values_actual),'closed14 actual derived projection package')
 for name,raw in projection_values_actual.items():need(R(projection_package/name)==raw==R(runtime/'expected-projection-package'/name),'every complete derived projection source independently regenerated')
 adaptation_raw=R(source_root/'projection-package-derivation.json',pins['projection_adaptation']);need(encode(projection_derivation)==adaptation_raw,'whole original projection derivation report regenerated')
 source_raw=R(source_root/'report.json',pins['source_proof']);proof=json.loads(source_raw)
 expected_inputs=set(previous['inputs'])|{str((runtime/n).resolve())for n in names}|{str(roots['previous_admission_report'].resolve()),str((source_root/'grafted/aggregate.hepta').resolve()),str((source_root/'focused-source.json').resolve()),str((source_root/'projection-package-derivation.json').resolve())}|{str((projection_package/n).resolve())for n in projection_values_actual}
 need(len(expected_inputs)==2029 and set(proof['inputs'])==expected_inputs,'exact complete parent1981 plus30 original source and18 current inputs')
 for name,row in proof['inputs'].items():R(Path(name),row,row['mode'],row['physical'])
 executions=[]
 def execution(path,args,stdout,stem):
  need(R(source_root/(stem+'.stdout'))==stdout and R(source_root/(stem+'.stderr'))==b'','complete original main stdout/stderr '+stem)
  return dict(argv=[str(path),*map(str,args)],execution='whole_frozen_main_in_same_isolated_checked_process',exit_code=0,stdout=pin(stdout),stderr=pin(b''),globals_rewritten=False,source_rewritten=False)
 derive_stdout=(json.dumps({k:v for k,v in preparation.items()if k not in('edits','saved_reader_whole_inverse')},sort_keys=True)+'\n').encode()
 executions.append(execution(source_package/'derive.py',['--parent',roots['previous_source_root']/'joint3838/aggregate.hepta','--output',source_root/'grafted'],derive_stdout,'derive'))
 focused_stdout=(json.dumps(dict(status=focused['status'],source=SOURCE,functions=3840,unchanged=3836,domains=54,negative_controls=17,full_blocks=focused['full_blocks'],full_global_SSA_names=focused['full_global_SSA_names'],report=pin(focused_raw)),sort_keys=True)+'\n').encode()
 executions.append(execution(source_package/'source_check.py',['--parent',roots['previous_source_root']/'joint3838/aggregate.hepta','--candidate',source_root/'grafted/aggregate.hepta','--output',source_root/'focused-source.json'],focused_stdout,'focused-source'))
 projection_stdout=(json.dumps({k:projection_derivation[k]for k in('status','source','original_projection','source_lock')},sort_keys=True)+'\n').encode()
 executions.append(execution(runtime/'prepare_projection.py',['--package',original_root,'--parent',roots['previous_source_root']/'joint3838/aggregate.hepta','--candidate',source_root/'grafted/aggregate.hepta','--basis',basis,'--source-package',source_package,'--output',projection_package],projection_stdout,'prepare-projection'))
 source_inputs={name:ledger[name]for name in proof['inputs']}
 expected_proof=dict(schema='heptatorch.saved3840.complete-parent-and-source.v1',status='PASS_COMPLETE_ORIGINAL_PARENT_AND_CURRENT_SOURCE_ONLY',source=SOURCE,parent=PREVIOUS,parent_admission=previous,parent_admission_original=PREVIOUS_ADMISSION,parent_package_lock=stage.PARENT_J_LOCK,parent_physical_binding=PREVIOUS_BINDING,own_package_lock=RUNTIME_LOCK,projection_package=PROJECTION_LOCK,canonical=CANONICAL,focused_source=pin(focused_raw),whole_focused_report=focused,whole_projection_derivation=projection_derivation,native_controller_inverse=native_inverse,executions=executions,inputs=source_inputs,whole_inputs_unchanged=True,whole_parent_inverse=True,all_original_parent_gates_reexecuted_twice=True,compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False,numeric_qualification_granted=False,original14_qualified=False,original35_qualified=False)
 need(encode(expected_proof)==source_raw,'entire4319746 actual source report independently regenerated')
 source_stdout=(json.dumps(dict(status=proof['status'],source=SOURCE,parent=PREVIOUS,report=pin(source_raw),input_count=len(source_inputs),domains=54,controls=17,projection_package=PROJECTION_LOCK,native_executed=False),sort_keys=True)+'\n').encode()
 need(R(roots['source_control']/'runner.stdout')==source_stdout,'whole actual source producer stdout')
 return finish_source_evidence(roots,binding,previous,math,R,ledger,source_raw,focused,projection_derivation,native_inverse,candidate,source_inputs,executions)

ORIGINAL_PROJECTED=ORIGINAL_PROJECTION
def original_adapter_controls(adapter,raw,P,B,parent,original,candidate,owners,rng,removed,canonical,roots,added):
 tree=ast.parse(raw);fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="project")
 start=next(i for i,n in enumerate(fn.body)if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id=="refused")
 stop=next(i for i,n in enumerate(fn.body)if i>start and isinstance(n,ast.Expr)and isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Attribute)and n.value.func.attr=="write_bytes"and isinstance(n.value.func.value,ast.BinOp)and isinstance(n.value.func.value.right,ast.Constant)and n.value.func.value.right.value=="aggregate.hepta")
 nodes=fn.body[start:stop];need(len(nodes)>=10 and isinstance(nodes[1],ast.FunctionDef)and nodes[1].name=="negative","complete original adapter refusal block")
 core,_,_,_,reached,_,augmented=adapter.augmented_closure(P,B,parent,owners,rng,roots)
 names={name for module,name in augmented if module=="core"}
 env=dict(adapter.__dict__,P=P,B=B,inputs=dict(source=parent,owners=owners,rng03=rng,canonical=canonical),original=original,candidate=candidate,removed=removed,policy=dict(additional_roots=roots),added=added,core=core,names=names)
 exec(compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),"<complete-original-retain800-refusal-block>","exec"),env)
 block="\n".join(raw.splitlines()[nodes[0].lineno-1:nodes[-1].end_lineno])+"\n"
 return dict(controls=env["refused"],whole_original_AST_block=pin(block.encode()),unchanged_original_control_code=True)

def verify_projection_records(projection_directory,source_root,projection_root,canonical_path,basis,candidate,D,R):
 def module(path,name,want=None):R(path,want);return load(path,name)
 adapter_lock=json.loads(R(projection_root/"source-lock.json",PROJECTION_LOCK))
 need(len(adapter_lock["files"])==13 and {p.relative_to(projection_root).as_posix()for p in projection_root.rglob("*")if p.is_file()}=={r["path"]for r in adapter_lock["files"]}|{"source-lock.json"} and not any(p.is_symlink()for p in projection_root.rglob("*")),"closed14 retained projection package")
 for row in adapter_lock["files"]:R(projection_root/row["path"],row)
 canonical=R(canonical_path,CANONICAL)
 adapter=module(projection_root/"project.py","admit3836_retained_original800")
 need(adapter.check_package(PROJECTION_LOCK["sha256"])==PROJECTION_LOCK,"complete unchanged retained-projection source gate")
 policy=json.loads(R(projection_root/"policy.json"))
 frozen=basis/"package/capacity/frozen-builder/tools/current_runtime";support=frozen/"integrated_is_set_to1317_v1"
 rng=R(support/"rng03.hepta");owners=R(support/"owners.hepta");project=module(basis/"package/project.py","admit3836_original_project")
 need(R(projection_root/"basis-project.py")==R(basis/"package/project.py"),"whole preserved original projector")
 reachable=projection_directory;old_root=reachable/"original-project"
 original_projected=R(old_root/"aggregate.hepta",ORIGINAL_PROJECTED);old_report=json.loads(R(old_root/"report.json"))
 removed={name:R(old_root/"removed"/(name+".hepta"),w)for name,w in old_report["removed"].items()}
 need({p.name for p in(old_root/"removed").iterdir()}=={n+".hepta"for n in removed},"all original206 removed complete bodies")
 projection=project.verify(D,candidate,original_projected,owners,rng,removed)
 need(old_report["source"]==SOURCE and old_report["projected"]==ORIGINAL_PROJECTED and old_report["proof"]==projection and old_report["negative_controls"]==["remove-publicly-reachable-body","discard-missing-original","alter-retained-body","reinsert-unreachable-body","mutate-removal-body"],"entire unchanged original projection and all five refusals")
 projected=R(reachable/"aggregate.hepta",PROJECTED);project_report=json.loads(R(reachable/"report.json"));inverse_raw=R(reachable/"inverse.json",project_report["inverse"]);inverse=json.loads(inverse_raw)
 added={name:R(reachable/"added"/(name+".hepta"),row)for name,row in inverse["added"].items()}
 need(set(added)=={"conv_no_grad_forward","conv_term_forward"}and {p.name for p in(reachable/"added").iterdir()}=={n+".hepta"for n in added},"exact two original800 retained definitions")
 retained=adapter.verify(project,D,candidate,original_projected,projected,owners,rng,removed,canonical,policy["additional_roots"],added)
 core=D.parse_source(candidate)["definitions"];expected_inverse=dict(schema="heptatorch.original800.two-layer-projection-inverse.v1",parent=SOURCE,original_projection=ORIGINAL_PROJECTED,candidate=PROJECTED,original_order=list(core),candidate_order=list(D.parse_source(projected)["definitions"]),added={n:dict(**pin(b),body=b.decode("ascii"))for n,b in added.items()},original_removed={n:pin(b)for n,b in removed.items()},original_removed_files_directory="original-project/removed",original_projection_file="original-project/aggregate.hepta",first_whole_inverse=True,second_whole_inverse=True,proof=retained)
 need(inverse==expected_inverse,"entire recorded two-layer projection inverse and all original bodies")
 need(retained["original800_functions"]==800 and retained["original800_missing"]==[]and retained["candidate_functions"]==3636 and retained["original_projector_reinsertion_refusal"]=="retain exactly the complete reachable core closure","original800 membership plus unchanged original reinsertion refusal")
 retained_controls=original_adapter_controls(adapter,R(projection_root/"project.py").decode(),project,D,candidate,original_projected,projected,owners,rng,removed,canonical,policy["additional_roots"],added)
 need(project_report["schema"]=="heptatorch.original800.explicit-retained-projection.v1"and project_report["status"]=="PASS_ORIGINAL_PROJECT_AND_EXPLICIT800_CLOSURE_SOURCE_ONLY"and project_report["source"]==SOURCE and project_report["original_projection"]==ORIGINAL_PROJECTED and project_report["projected"]==PROJECTED and project_report["source_lock"]==PROJECTION_LOCK and project_report["policy"]==pin(R(projection_root/"policy.json"))and project_report["proof"]==retained,"complete actual retained original800 source report")
 need(project_report["original_project_report"]==pin(R(old_root/"report.json"))and project_report["original_negative_controls"]==old_report["negative_controls"]and project_report["adapter_negative_controls"]==retained_controls["controls"]and len(retained_controls["controls"])==6,"whole original5 and exact adapter6 controls")
 execution=project_report["original_project_execution"]
 need(execution==dict(mode="complete_original_main_in_same_checked_process",argv=[str(projection_root/"basis-project.py"),"--source",str(source_root/"grafted/aggregate.hepta"),"--source-sha256",SOURCE["sha256"],"--output",str(old_root),"--builder",str(support/"build_portable.py")],exit_code=0,stdout=pin(R(reachable/"original-project.stdout")),stderr=pin(R(reachable/"original-project.stderr")),original_source_rewritten=False,original_globals_patched=False)and execution["stderr"]["bytes"]==0,"entire unchanged original main invocation and complete streams")
 named_inputs=dict(source=source_root/"grafted/aggregate.hepta",builder=support/"build_portable.py",canonical=canonical_path,project=projection_root/"basis-project.py",policy=projection_root/"policy.json",owners=support/"owners.hepta",rng03=support/"rng03.hepta")
 need(project_report["inputs"]=={n:dict(path=str(p),**pin(R(p)))for n,p in named_inputs.items()},"every whole explicitly bound adapter input")
 return dict(original=projection,retained=retained,retained_controls=retained_controls,inverse=pin(inverse_raw),original_report=pin(R(old_root/"report.json")),project_report=pin(R(reachable/"report.json")))

def preflight_evidence(source_root,projection_package,preflight,basis,canonical,candidate,math,R,pins):
 G,g_functions,D,C,S=math
 preflight_raw=R(preflight,pins['preflight']);p=json.loads(preflight_raw)
 supervised_raw=R(preflight.parent.parent/'report.json',pins['supervised_preflight']);supervised=json.loads(supervised_raw)
 validate_preflight(p,supervised,expected_preflight=pin(preflight_raw))
 projection=preflight.parent/'projection';projected=R(projection/'aggregate.hepta',PROJECTED);original=R(projection/'original-project/aggregate.hepta',ORIGINAL_PROJECTION)
 current_checks=G.checked_math(candidate,D,C,S)
 checks={'full3836':dict(source=SOURCE,**current_checks)}
 for name,data in [('original3630',original),('retained800',projected)]:checks[name]=dict(source=pin(data),**G.checked_math(data,D,C,S))
 need(checks==p['whole_source_checks']and all(x['highest_ssa_slot']<=2047 for x in checks.values()),'entire current/original/retained parser SSA ABI and DAG')
 projected_proof=verify_projection_records(projection,source_root,projection_package,canonical,basis,candidate,D,R)
 need(projected_proof['project_report']==p['projection_report']and projected_proof['inverse']==p['inverse'],'whole preflight source projection reports and both inverses')
 frozen=basis/'package/capacity/frozen-builder/tools/current_runtime';support=frozen/'integrated_is_set_to1317_v1';capacity_path=basis/'package/capacity/partition.py'
 expected_originals=[capacity_path,support/'partition_portable.py',support/'build_portable.py',basis/'package/project.py',capacity_path.parent/'partition-inverse.json',support/'owners.hepta',support/'rng03.hepta']
 originals={str(path):pin(R(path))for path in expected_originals}
 need(p['unchanged_original_inputs']==originals,'all seven complete original preflight input paths and bytes')
 for copied,path in [('basis-capacity-partition.py',capacity_path),('basis-partition-portable.py',support/'partition_portable.py'),('basis-build-portable.py',support/'build_portable.py'),('basis-project.py',basis/'package/project.py')]:need(R(projection_package/copied)==R(path),'whole original frozen checker copy '+copied)
 X=load(capacity_path,'saved3840_unchanged_capacity_planner');O=load(support/'partition_portable.py','saved3840_unchanged_partition')
 _,derivation=X.derive(R(support/'partition_portable.py'));need(derivation==json.loads(R(capacity_path.parent/'partition-inverse.json')),'entire original capacity partition inverse')
 units,capacity=X.pack(projected,R(support/'rng03.hepta'),R(support/'owners.hepta'),'retain800v1',D,O.partition)
 capacity['complete_original_partition_source_inverse']=True;capacity['partition_derivation']=derivation
 need(all(type(row)is tuple and len(row)==2 and all(type(x)is int for x in row)for row in capacity['boundaries']),'original planner tuple boundaries')
 capacity['boundaries']=[list(row)for row in capacity['boundaries']]
 partroot=preflight.parent/'partition';manifest_raw=R(partroot/'manifest.json',p['actual_partition_manifest']);manifest=json.loads(manifest_raw);partition_raw=R(partroot/'partition.json',p['actual_partition_report']);partition=json.loads(partition_raw)
 need(manifest['name']=='original35_joint3836_retain800_v1'and len(manifest['units'])==len(units)==31 and partition['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN'and partition['units_planned']==31,'complete original31 partition output')
 need(capacity==p['partition_capacity']==partition['partition_capacity']and capacity['external_call_sites']==31609 and capacity['global_patch_capacity']==32768 and capacity['conservative_instruction_ceiling']==7000,'entire original planner report regenerated under unchanged capacities')
 need(R(partroot/'runtime.hepta')==projected,'whole actual selected partition source')
 rows=[];names=set()
 for (name,data),item in zip(units,manifest['units'],strict=True):
  need(item['name']==name and R(partroot/item['path'])==data and pin(data)['sha256']==item['sha256'],'every complete planned unit and manifest identity')
  unit=D.parse_source(data,unit=True)
  for n,body in unit['definitions'].items():C.check_function(n,body)
  slots=S.inspect_source(data,D,unit=True);highest=max(x['highest_ssa_slot']for x in slots)
  need(highest<=2047,'unchanged actual per-unit SSA bound')
  rows.append(dict(name=name,source=pin(data),highest_ssa_slot=highest,functions=unit['functions'],signatures=len(unit['signatures']),blocks=unit['blocks'],instructions=unit['instructions']));names.update(unit['definitions'])
 need(rows==p['units'],'all31 complete original grammar/SSA/unit summaries')
 original800=D.parse_source(R(canonical,CANONICAL))['definitions'];need(len(original800)==800 and set(original800)<=names,'all800 original definitions in physical selected units')
 run=dict(mode='complete_original_main_in_same_checked_process',argv=[str(capacity_path),'--runtime',str(projection/'aggregate.hepta'),'--rng',str(support/'rng03.hepta'),'--owners',str(support/'owners.hepta'),'--name','original35_joint3836_retain800_v1','--prefix','retain800v1','--output',str(partroot)],exit_code=0,stdout=pin(R(preflight.parent/'partition.stdout')),stderr=pin(R(preflight.parent/'partition.stderr')))
 need(run==p['original_partition_execution']and run['stderr']==pin(b''),'complete original partition main invocation and exact streams')
 need(set(projected_proof['retained_controls']['controls'])==set(ADAPTER_NEGATIVE),'all original adapter controls executed')
 return dict(source_checks=current_checks,whole_source_checks=checks,projection=projected_proof,capacity=capacity,units=rows,source_proof=SOURCE,preflight=pin(preflight_raw),supervised_preflight=pin(supervised_raw))

def finish_source_evidence(roots,binding,previous,math,R,ledger,source_raw,focused,projection_derivation,native_inverse,candidate,source_inputs,executions):
 source_root=roots['source_root'];runtime=roots['runtime_package'];basis=roots['basis'];projection_package=roots['projection_package'];preflight=roots['preflight'];canonical=roots['canonical'];build_root=roots['build_root'];pins=binding['reports']
 checked=preflight_evidence(source_root,projection_package,preflight,basis,canonical,candidate,math,R,pins)
 original_request=json.loads(R(source_root/'original-supervisor-request.json',pins['projection_supervisor_request']));args=original_request['argv']
 need(len(args)==15 and Path(args[0]).is_absolute()and args[1:5]==['-I','-S','-B',str(projection_package/'run_supervised.py')],'entire original preflight wrapper invocation')
 expected_argv=[args[0],'-I','-S','-B',str(projection_package/'run_supervised.py'),'--source',str(source_root/'grafted/aggregate.hepta'),'--basis',str(basis),'--canonical-source',str(canonical),'--expected-source-lock-sha256',PROJECTION_LOCK['sha256'],'--output',str(preflight.parent.parent)]
 need(original_request==dict(argv=expected_argv,outer_timeout_seconds=3600,original_phase_seconds=1200),'complete original preflight source request')
 phase_rows=[]
 for name,control,request_pin,terminal_pin,expected in [('source',roots['source_control'],pins['source_request'],pins['source_terminal'],None),('preflight',source_root.parent/'projection-control',pins['preflight_wrapper_request'],pins['preflight_wrapper_terminal'],expected_argv),('native',build_root.parent/'control',pins['native_request'],pins['native_terminal'],None)]:
  req=json.loads(R(control/'request-intent.json',request_pin));term_raw=R(control/'terminal.json',terminal_pin);term=json.loads(term_raw);receipt(term,1200)
  need(req==dict(argv=term['argv'],cwd=str(control.parent),timeout_seconds=1200,original_supervisor=SUPERVISOR)and R(control/'runner.json')==term_raw,'whole actual original phase request and terminal '+name)
  if expected is not None:need(term['argv']==expected,'entire preflight outer argument list')
  if name=='source':validate_source_request(req,source_root,runtime,roots)
  if name=='native':
   native_args=[term['argv'][0],'-I','-S','-B',str(runtime/'native-package/build.py'),'--source',str(source_root/'grafted/aggregate.hepta'),'--base',str(basis),'--projection-package',str(projection_package),'--canonical-source',str(canonical),'--compiler',str(basis/'inputs/toolchain/stack-module-compiler'),'--linker',str(basis/'inputs/toolchain/stack-linker-session'),'--output',str(build_root)]
   need(term['argv']==native_args,'all original direct native arguments')
  for channel in('stdout','stderr'):R(control/('runner.'+channel),dict(bytes=term[channel+'_bytes'],sha256=term[channel+'_sha256']))
  phase_rows.append(dict(name=name,request=pin(R(control/'request-intent.json')),terminal=term))
  need(json.loads(R(source_root.parent/('phases-through-'+name+'.json')))==phase_rows,'entire original source/projection/native prefix chain')
 pair_raw=R(build_root/'paired.json',pins['paired']);pair=json.loads(pair_raw)
 need(pair['source']==SOURCE and pair['projected_source']==PROJECTED and pair['projection_package']==PROJECTION_LOCK and pair['products_count']==66 and pair['canonical']==CANONICAL,'actual pair identities join complete physical source')
 native_report=dict(schema='heptatorch.saved3840.supervised-direct-paired-native.v1',status='PASS_ORIGINAL_DIRECT_PAIRED_NATIVE_BUILD_ONLY',process=phase_rows[-1]['terminal'],paired=pin(pair_raw),source=SOURCE,native=pair['native'],units=31,products_per_side=66,original_phase_seconds=1200,original_outer_seconds=3600,numeric_qualification_granted=False)
 native_raw=R(build_root.parent/'report.json');need(encode(native_report)==native_raw,'entire actual direct-builder outer report regenerated')
 guard=dict(schema='heptatorch.saved3840.complete-source-and-paired-production.v1',status='PASS_COMPLETE_PARENT_SOURCE_PROJECTION_AND_PAIRED_NATIVE_BUILD_ONLY',source=SOURCE,projected_source=PROJECTED,native=pair['native'],source_report=pin(source_raw),preflight=checked['preflight'],supervised_preflight=checked['supervised_preflight'],paired=pin(pair_raw),native_report=pin(native_raw),source_package_lock=RUNTIME_LOCK,phases=phase_rows,units=31,products_per_side=66,compiler_linker_processes=64,original_phase_seconds=1200,original_outer_seconds=3600,original_image_bytes=16777216,original_global_patch_capacity=32768,numeric_qualification_granted=False,Torch_executed=False,original14_qualified=False,original35_qualified=False)
 guard_raw=R(source_root.parent/'report.json',pins['guard_report']);need(encode(guard)==guard_raw,'entire actual three-phase guard report regenerated')
 need(R(runtime/'basis-process.py',SUPERVISOR)==R(projection_package/'basis-process.py',SUPERVISOR),'original complete supervisor used by both levels')
 for path,row in list(ledger.items()):R(Path(path),row,row['mode'],row['physical'])
 return dict(schema='heptatorch.saved3840.complete-source-capacity-physical-readback.v1',status='PASS_FULL_SOURCE_CAPACITY_AND_PHYSICAL_INPUTS_ONLY',source=SOURCE,projected=PROJECTED,source_proof=pin(source_raw),preflight=checked['preflight'],supervised_preflight=checked['supervised_preflight'],source_package=RUNTIME_LOCK,projection_package=PROJECTION_LOCK,complete_source_phase_request=json.loads(R(roots['source_request'],pins['source_request'])),portable_binding=binding,whole_component_and_parent_inverses=True,whole_source_checks_reexecuted=True,old_admit_status_proof_reexecuted=True,old_admit_status_origin='entire_original3838_parent_admission_reexecuted_without_changes',all_original800_in_actual_partition=True,functions=3840,projected_functions=3636,units=31,external_call_sites=31609,global_call_capacity=32768,original_limits=LIMITS,original_phase_timeout_seconds=1200,original_outer_timeout_seconds=3600,source_checks=checked['source_checks'],complete_preflight_recomputation=checked,whole_focused_report=focused,whole_projection_derivation=projection_derivation,native_controller_inverse=native_inverse,whole_producer_main_receipts=executions,full_current_source_report_recomputed=True,full_current_projection_adaptation_recomputed=True,full_current_three_phase_guard_report_recomputed=True,complete_guard_report=pin(guard_raw),physical_inputs=ledger,all_inputs_unchanged=True,native_executed=False,Torch_executed=False,numerical_qualification_granted=False)
