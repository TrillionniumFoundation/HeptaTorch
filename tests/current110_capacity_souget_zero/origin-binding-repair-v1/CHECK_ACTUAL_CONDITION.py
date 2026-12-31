"""Execute the exact failed machine64 condition against complete original CI inputs."""
import argparse,ast,copy,hashlib,json,time,types
from pathlib import Path
BINDINGS={'checker': {'bytes': 24167, 'path': 'tests/current110_capacity_souget_zero/CHECK_FORMAL.py', 'sha256': 'e34bba95832b13a2f1a91d74704366f8de569dbb2a096ac52eeb00b0d3d1c7b2'}, 'controls': {'ci': {'bytes': 66350, 'path': 'tools/current_runtime/current110_capacity_souget_zero_ci.py', 'sha256': '7c4ef427b051988e2997f5f702af6e308d11287e7c215fd78b45cba49fe49757'}, 'entry': {'bytes': 11424, 'path': 'tools/current_runtime/current110_capacity_souget_zero.py', 'sha256': 'f183045590a8a333458824c3a8fbbb6a99fae193c61e8a6e7241001366787f96'}, 'frozen': {'bytes': 7513, 'path': 'tests/current110_capacity_souget_zero/FROZEN_INPUTS.json', 'sha256': 'f48afbd520da9cc2c71dbbb774bc743af062ec0d835052761474c9eb1f92cd1b'}, 'gate': {'bytes': 34411, 'path': 'tools/current_runtime/current110_capacity_souget_zero/CI_ADMISSION.py', 'sha256': '751f56c2de302e1cd7baaa1f5251ca6d581de35ce7e608d97789e9be6ecb4b91'}, 'machine': {'bytes': 42288, 'path': 'tools/current_runtime/current110_capacity_souget_zero_machine64.py', 'sha256': '925727bf0c231f7710b26e3354e91934ade6a6d497992d439ff65d8735574db3'}, 'original3043': {'bytes': 36577, 'path': 'tools/current_runtime/current110_capacity_souget_zero_original3043.py', 'sha256': 'c69ccd5282d1b3ff3b6ed55253c73c94cbf08508b6f2b09763f7b6044ecc0bde'}, 'supervisor': {'bytes': 21970, 'path': 'tools/current_runtime/current110_capacity_souget_zero_supervised65.py', 'sha256': 'de1762f6c1c52b0ccd2c74fa79acabe3b22f184c77130181f777be043ccdc769'}}, 'fixtures': {'ACTUAL_COMPLETE110_INPUT_BINDING.json': {'bytes': 86200, 'path': 'tests/current110_capacity_souget_zero/origin-binding-repair-v1/ACTUAL_COMPLETE110_INPUT_BINDING.json', 'sha256': '3bfdf092fe7be5d4e35933d2a9ab583d97261a0ded5085dd9bff7a2f732b3310', 'zip_member': 'native/result/COMPLETE110_INPUT_BINDING.json'}, 'ACTUAL_FAILED_MACHINE_REPORT.json': {'bytes': 2332, 'path': 'tests/current110_capacity_souget_zero/origin-binding-repair-v1/ACTUAL_FAILED_MACHINE_REPORT.json', 'sha256': 'd6adfdd1beb8a7fc779c7cac5817380956edfc02e9ee8ce0ae1aa78c499722ea', 'zip_member': 'machine/result/REPORT.json'}, 'ACTUAL_FRESH65_REPORT.json': {'bytes': 118756, 'path': 'tests/current110_capacity_souget_zero/origin-binding-repair-v1/ACTUAL_FRESH65_REPORT.json', 'sha256': 'bdda5fcce204c55644e241c2713ba96a5f9cac798033f1593908828fa9d64a6c', 'zip_member': 'native/result/REPORT.json'}, 'ACTUAL_MACHINE_REQUEST.json': {'bytes': 2061, 'path': 'tests/current110_capacity_souget_zero/origin-binding-repair-v1/ACTUAL_MACHINE_REQUEST.json', 'sha256': 'c25ec7e8688b34d1df80763cc78522cf3853bb23335732ee231218fed4915e0d', 'zip_member': 'machine/result/REQUEST.json'}, 'ACTUAL_PROFILE.json': {'bytes': 24579, 'path': 'tests/current110_capacity_souget_zero/origin-binding-repair-v1/ACTUAL_PROFILE.json', 'sha256': '6734880177b448b322d320ae67a88998bb5b6b540f39340d207a5e0388471cee', 'zip_member': 'restored/PROFILE.json'}, 'ACTUAL_SOURCE_ORIGIN_INDEX.json': {'bytes': 23305, 'origin': 'complete preserved original capacity SOURCE_INDEX, same full bytes as independent actual-source-v3-small copy', 'path': 'tests/current110_capacity_souget_zero/origin-binding-repair-v1/ACTUAL_SOURCE_ORIGIN_INDEX.json', 'sha256': '75e0894da68bb939a41187b8dec61cf6292f7266b4269613c3ba585f04e307fb'}, 'ACTUAL_SOURCE_REPORT.json': {'bytes': 35868, 'path': 'tests/current110_capacity_souget_zero/origin-binding-repair-v1/ACTUAL_SOURCE_REPORT.json', 'sha256': 'aae22904b21512d47a050a949b75160ea07ebc08742115d36daf9d670f69b09e', 'zip_member': 'source/REPORT.json'}, 'PRIOR_MACHINE.py': {'bytes': 42288, 'origin': 'published cp107 complete machine64 controller', 'path': 'tests/current110_capacity_souget_zero/origin-binding-repair-v1/PRIOR_MACHINE.py', 'sha256': 'c90c6bcbd9306996954b3cdb43eb3e5641b3f319f94cdbc9584edf93c0a16dd9'}}, 'profile': {'bytes': 24579, 'path': 'runtime/current110_capacity_souget_zero/PROFILE.json', 'sha256': '6734880177b448b322d320ae67a88998bb5b6b540f39340d207a5e0388471cee'}}
MESSAGE='fixed canonical compact8 source and original14 limits'
OLD_ORIGIN={'bytes':42712,'sha256':'b21a7167aac74c5c2f473ce99fd50464606008bbc4a0f2483db628f913086a7c'}
NEW_ORIGIN={'bytes':23305,'sha256':'75e0894da68bb939a41187b8dec61cf6292f7266b4269613c3ba585f04e307fb'}
def require(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def parse(b):
 def unique(pairs):
  value={}
  for k,v in pairs:require(k not in value,'unique original JSON fields');value[k]=v
  return value
 return json.loads(b,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def assignment(raw,name):
 rows=[x for x in ast.parse(raw).body if isinstance(x,ast.Assign)and any(isinstance(y,ast.Name)and y.id==name for y in x.targets)]
 require(len(rows)==1,'unique fixed control literal '+name);return ast.literal_eval(rows[0].value)
def extract(raw):
 tree=ast.parse(raw);calls=[x for x in ast.walk(tree)if isinstance(x,ast.Call)and isinstance(x.func,ast.Name)and x.func.id=='need'and len(x.args)==2 and isinstance(x.args[1],ast.Constant)and x.args[1].value==MESSAGE]
 require(len(calls)==1,'one whole actual condition');call=calls[0]
 require(isinstance(call.args[0],ast.BoolOp)and isinstance(call.args[0].op,ast.And)and len(call.args[0].values)==4,'all four original conjuncts')
 helper=[x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name=='need'];require(len(helper)==1,'original strict need helper')
 return call,helper[0],ast.get_source_segment(raw.decode(),call)
def execute(raw,profile,entry_expected):
 call,helper,text=extract(raw)
 env=dict(profile=profile,E=types.SimpleNamespace(EXPECTED_PROFILE=entry_expected),EXPECTED_PROFILE=assignment(raw,'EXPECTED_PROFILE'),EXPECTED_LIMITS=assignment(raw,'EXPECTED_LIMITS'))
 exec(compile(ast.fix_missing_locations(ast.Module(body=[copy.deepcopy(helper)],type_ignores=[])),'<actual-machine-need>','exec'),env)
 components=[eval(compile(ast.Expression(copy.deepcopy(x)),'<actual-machine-conjunct>','eval'),env)for x in call.args[0].values]
 try:eval(compile(ast.Expression(copy.deepcopy(call)),'<actual-whole-machine-condition>','eval'),env)
 except AssertionError as error:
  require(str(error)==MESSAGE,'exact original rejection');return dict(accepted=False,components=components,error=dict(type=type(error).__name__,text=str(error)))
 return dict(accepted=True,components=components,error=None)
def main():
 parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--repo',required=True,type=Path);parser.add_argument('--output',required=True,type=Path);args=parser.parse_args();start=time.monotonic();repo=args.repo.resolve();require(not args.output.exists(),'create-only actual regression result')
 watched={}
 def take(row):
  path=repo/row['path'];require(not any(p.is_symlink()for p in (path,*path.parents)),'ordinary complete fixture');raw=path.read_bytes();require(pin(raw)=={k:row[k]for k in ('bytes','sha256')},'entire fixed input '+row['path']);watched[row['path']]=raw;return raw
 fixtures={n:take(row)for n,row in BINDINGS['fixtures'].items()};controls={n:take(row)for n,row in BINDINGS['controls'].items()};profile_raw=take(BINDINGS['profile']);take(BINDINGS['checker'])
 require(profile_raw==fixtures['ACTUAL_PROFILE.json'],'formal profile remains exactly the actual original CI profile');profile=parse(profile_raw)
 source=parse(fixtures['ACTUAL_SOURCE_REPORT.json']);native=parse(fixtures['ACTUAL_FRESH65_REPORT.json']);binding=parse(fixtures['ACTUAL_COMPLETE110_INPUT_BINDING.json']);failed=parse(fixtures['ACTUAL_FAILED_MACHINE_REPORT.json']);index_raw=fixtures['ACTUAL_SOURCE_ORIGIN_INDEX.json'];parse(index_raw)
 require(pin(index_raw)==NEW_ORIGIN==profile['source_origin_index']==source['source_result']['source_origin_index']==native['source_origin_index']==binding['source_origin_index'],'complete actual origin identity across original index and all four full documents')
 require(source['head']=='6c96bf2c8bd20bc866a665dff8353be49973835a'and source['status']=='PASS_COMPLETE110_SOURCE_ONLY'and native['status']=='PASS_CI_FRESH_ORIGINAL65_BUILD','actual complete source and fresh65 stages already passed')
 require(source['source_result']['profile']==pin(profile_raw)=={k:binding['profile'][k]for k in ('bytes','sha256')},'complete actual profile bound by source and all110 binding')
 require({k:native['source_binding'][k]for k in ('bytes','sha256')}==pin(fixtures['ACTUAL_COMPLETE110_INPUT_BINDING.json']),'whole fresh65 binding report')
 require(source['source_result']['source']==binding['source_summary'],'entire source summaries including every module dependency agree')
 require(profile['source_counts']==native['source_counts']=={k:binding['source_summary'][k]for k in ('functions','blocks','instructions','units_planned')},'all original current source counts')
 limits=assignment(controls['machine'],'EXPECTED_LIMITS');require(len(limits)==14 and profile['original14_limits']==limits==binding['original14_limits']==source['source_result']['original14_limits']and native['all14_limits_unchanged']is True,'all14 unchanged original limits')
 actual_rows={};physical=[]
 for group,prefix,count in [('source82','source82',82),('client14','client14',14),('canonical_client14','canonical-client14',14)]:
  rows=binding['rows'][group];require(len(rows)==count,'original complete source group')
  for name,row in rows.items():
   relative=prefix+'/'+name;actual_rows[relative]={k:row[k]for k in ('bytes','sha256')};raw=(repo/'runtime/current110_capacity_souget_zero'/relative).read_bytes();require(pin(raw)==actual_rows[relative],'entire actual source fixture member');physical.append(dict(path=relative,**pin(raw)))
 require(actual_rows==profile['files']and len(physical)==110,'all110 actual CI input records equal current unchanged source')
 require(failed['status']=='FAIL_DIAGNOSTIC_MACHINE_READBACK'and failed['units_decoded']==0 and failed['error']==dict(type='AssertionError',text=MESSAGE),'preserved exact actual failure before any machine object decoded')
 require({k:failed['request'][k]for k in ('bytes','sha256')}==pin(fixtures['ACTUAL_MACHINE_REQUEST.json']),'whole failed original request retained')
 old=fixtures['PRIOR_MACHINE.py'];new=controls['machine'];old_call,old_helper,old_text=extract(old);new_call,new_helper,new_text=extract(new)
 expected_fragment='profile["source_origin_index"] == '+json.dumps(OLD_ORIGIN);replacement='profile["source_origin_index"] == '+json.dumps(NEW_ORIGIN)
 require(old.count(expected_fragment.encode())==1 and old.replace(expected_fragment.encode(),replacement.encode())==new,'entire machine64 controller differs at only the proven origin literal')
 require(ast.dump(old_helper,include_attributes=False)==ast.dump(new_helper,include_attributes=False),'original AssertionError helper unchanged')
 for i in (0,1,3):require(ast.dump(old_call.args[0].values[i],include_attributes=False)==ast.dump(new_call.args[0].values[i],include_attributes=False),'other original conjunct unchanged')
 watched_original={Path(p).name:{k:r[k]for k in ('bytes','sha256')}for p,r in failed['watched_inputs'].items()}
 require(watched_original['current110_capacity_souget_zero_machine64.py']==pin(old)and watched_original['current110_capacity_souget_zero.py']==pin(controls['entry']),'original actual failed machine and entry fully identified')
 entry_expected=assignment(controls['entry'],'EXPECTED_PROFILE');require(entry_expected==pin(profile_raw),'whole entry profile binding')
 prior_result=execute(old,copy.deepcopy(profile),copy.deepcopy(entry_expected));current_result=execute(new,copy.deepcopy(profile),copy.deepcopy(entry_expected))
 require(prior_result['components']==[True,True,False,True]and prior_result['accepted']is False,'reproduce the one actual failing conjunct')
 require(current_result['components']==[True]*4 and current_result['accepted']is True,'execute the entire unchanged strict condition with the corrected identity')
 negatives=[]
 def reject(label,group,key,value,component):
  p=copy.deepcopy(profile);e=copy.deepcopy(entry_expected)
  if group=='entry':e[key]=value
  elif group=='whole-origin':p['source_origin_index']=value
  else:p[group][key]=value
  outcome=execute(new,p,e);expect=[True]*4;expect[component]=False;require(outcome['components']==expect and outcome['accepted']is False,'strict full-condition negative '+label);negatives.append(dict(label=label,changed_component=component,outcome=outcome))
 reject('entry profile byte length','entry','bytes',entry_expected['bytes']+1,0);reject('entry profile whole digest','entry','sha256','0'*64,0)
 for key,value in profile['source_counts'].items():reject('source count '+key,'source_counts',key,value+1,1)
 reject('extra source count key','source_counts','extra',0,1)
 reject('origin byte length','source_origin_index','bytes',NEW_ORIGIN['bytes']+1,2);reject('origin whole digest','source_origin_index','sha256','0'*64,2);reject('extra origin key','source_origin_index','extra',0,2);reject('the formerly hardcoded entire origin','whole-origin',None,OLD_ORIGIN,2)
 for key,value in limits.items():reject('original14 limit '+key,'original14_limits',key,value+1,3)
 reject('extra original limit key','original14_limits','extra',0,3)
 require(len(negatives)==26,'all26 actual-condition rejection controls')
 admission=assignment(controls['gate'],'CI_CONTROLLER_PINS');require(admission==dict(cold=pin(controls['supervisor']),machine=pin(new)),'all exact controller admission pins')
 frozen=parse(controls['frozen']);require(frozen['shared_ci_admission']==dict(path=BINDINGS['controls']['gate']['path'],**pin(controls['gate'])),'exact bridge admission binding')
 require(assignment(controls['original3043'],'FROZEN_IDENTITY')==pin(controls['frozen']),'whole original3043 frozen identity')
 for name,control in [('MACHINE_PIN','machine'),('ORIGINAL3043_PIN','original3043'),('ORIGINAL3043_INPUTS_PIN','frozen')]:require(assignment(controls['ci'],name)==(len(controls[control]),pin(controls[control])['sha256']),'actual transitive strict driver pin '+name)
 require(frozen['population']==3043 and frozen['batches']==24 and frozen['children']==48 and frozen['resources']['worker_timeout_seconds']==1200 and frozen['resources']['outer_timeout_seconds']==1300,'original complete numerical population and budgets')
 for path,raw in watched.items():require((repo/path).read_bytes()==raw,'all complete regression inputs stable at final read')
 report=dict(schema='heptatorch.capacity-zero.machine-origin-repair.actual-condition.v1',status='PASS_COMPLETE_ACTUAL_CONDITION_AND_STRICT_NEGATIVES',original_run=52956927656,original_job=163960098890,original_artifact=18327700456,original_terminal='machine64 failed at the fixed source-origin predicate; original3043 matching and canonical were skipped',bindings=BINDINGS,source110=physical,old_complete_condition=old_text,new_complete_condition=new_text,old_actual_result=prior_result,new_actual_result=current_result,negative_controls=negatives,complete_machine_controller_changed_at_exactly_one_literal=True,all_transitive_pins_checked=True,all14_original_limits=limits,original3043_population=3043,original3043_batches=24,original3043_children=48,original_worker_seconds=1200,original_outer_seconds=1300,original_memory_bytes=4294967296,native_or_CI_executed=False,machine64_or_original3043_qualification=None,elapsed_seconds=time.monotonic()-start)
 args.output.parent.mkdir(parents=True,exist_ok=True)
 with args.output.open('xb')as stream:stream.write(enc(report))
 require(args.output.read_bytes()==enc(report),'whole actual regression report readback')
 print(json.dumps(dict(status=report['status'],negative_controls=len(negatives),report=pin(enc(report)),elapsed_seconds=report['elapsed_seconds']),sort_keys=True))
if __name__=='__main__':main()
