"""Apply independently source-proved invocation capacity; retain six allocation holds."""
import argparse,base64,gzip,hashlib,importlib.abc,itertools,json,pathlib,stat,struct,subprocess,sys
if not __debug__:raise RuntimeError('assertion-enabled source capacity and classification required')
import capacity_proof as p
from source_emitter import need,identity
MODEL=pathlib.Path(__file__).resolve().parent/'model'
sys.path.insert(0,str(MODEL))
import entry_exclusion as e
import resource_prefix as r
PRIOR={
 'primary':dict(bytes=1107004,sha256='04e64633e204d06d023f27c53f54ac3ce3b01e609bbcb0eab2586dd58c5a6c91'),
 'H':dict(bytes=1107883,sha256='3a8ad3cfa78d6a5963b21da4afb131183d4d151b17fb02586d34477125cf005f')}
DOMAIN=dict(bytes=34017,sha256='7ab0218030fef880dbdd9875301e1e573cfcae2706b4f76c4f3b5722ae5ec0dd')
DOMAIN_MANIFEST=dict(bytes=27260,sha256='1151b7682f276cb59e9b0280bdd31cebeb2d769dcfecc85458a4483a65fdae6f')
def stable(path):
 path=pathlib.Path(path).absolute();need(path.resolve(strict=True)==path,'physical file without symlinks');before=path.lstat();need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,'regular single-link input');raw=path.read_bytes();after=path.lstat();keys=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink');physical={k:getattr(before,k) for k in keys};need(physical=={k:getattr(after,k) for k in keys},'complete input unchanged during read');return raw,physical
def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sdk_json(path,reads):
 raw,physical=stable(path);sdk=json.loads(raw);need(sdk.get('isError') is not True,'successful complete SDK required');blocks=[c['text'] for c in sdk['content'] if c['type']=='text'];need(len(blocks)==1,'one complete text result');reads.append(dict(path=str(path),identity=identity(raw),physical=physical));return json.loads(blocks[0])
def main(argv=None):
 a=argparse.ArgumentParser();a.add_argument('--config',type=pathlib.Path,required=True);a.add_argument('--output',type=pathlib.Path,required=True);args=a.parse_args(argv);args.output.mkdir(parents=True,exist_ok=False)
 config_raw,config_physical=stable(args.config);config=json.loads(config_raw);blocked=[]
 def forbid(*a,**k):blocked.append('subprocess');raise RuntimeError('no native or oracle process may run in source capacity analysis')
 subprocess.Popen=forbid;subprocess.run=forbid;subprocess.call=forbid;subprocess.check_call=forbid;subprocess.check_output=forbid
 class NoTorch(importlib.abc.MetaPathFinder):
  def find_spec(self,fullname,path=None,target=None):
   if fullname=='torch' or fullname.startswith('torch.'):blocked.append(fullname);raise RuntimeError('Torch import is forbidden')
 sys.meta_path.insert(0,NoTorch());reads=[]
 def read(path,pin=None):
  raw,physical=stable(path)
  if pin is not None:need(identity(raw)=={k:pin[k] for k in ('bytes','sha256')},'complete independently pinned file: '+str(path))
  reads.append(dict(path=str(pathlib.Path(path).absolute()),identity=identity(raw),physical=physical));return raw
 inputs={k:read(v,p.PINS[k]) for k,v in config['proof_inputs'].items()};need(set(inputs)=={'entropy','owners_source','build','owners_object','native_prefix','native_owner_text'},'all six capacity proof inputs')
 binding=config['native_binding']
 if binding['kind']=='full-original-image-read':
  native=read(binding['path'],p.PINS['whole_native']);need(native[:4096]==inputs['native_prefix'] and native[13324560:13351618]==inputs['native_owner_text'],'both ranges directly equal the complete original image');native_binding=dict(kind=binding['kind'],whole_image=p.PINS['whole_native'],complete_original_image_read_in_this_process=True)
 elif binding['kind']=='H-file-info-and-immutable-range-SDKs':
  info=sdk_json(binding['file_info_SDK'],reads);need(dict(bytes=info['size'],sha256=info['sha256'])==p.PINS['whole_native'],'H full original image digest')
  for key,off,size in (('native_prefix',0,4096),('native_owner_text',13324560,27058)):
   chunk=sdk_json(binding[key+'_SDK'],reads);raw=base64.b64decode(chunk['data_base64'],validate=True);need(chunk['path']==info['path'] and chunk['version']==info['version'] and chunk['size']==info['size'] and chunk['offset']==off and chunk['next_offset']==off+size and chunk['eof'] is False and raw==inputs[key] and hashlib.sha256(raw).hexdigest()==chunk['chunk_sha256'],'same whole-image immutable version and complete range bytes')
  native_binding=dict(kind=binding['kind'],whole_image=p.PINS['whole_native'],immutable_version=info['version'],complete_original_image_read_in_this_process=False,whole_image_hash_provider='Original H file_info complete SHA256; each complete byte range is independently checked here.')
 else:raise ValueError('unsupported native range binding')
 proof=p.prove(**inputs);controls=p.negative_controls(inputs);capacity=proof['derived_invocation_capacity'];need(capacity==1048576,'source-proved invocation capacity')
 prior= json.loads(read(config['prior_conditions'],PRIOR[config['prior_kind']]));need(prior['source_cases']==6 and prior['conditional_worlds']==72 and prior['all_six_strict_boolean_classifications_rejected'] is True,'complete prior conditional report')
 for row in prior['model_sources']:read(MODEL/row['path'],row)
 manifest=json.loads(read(config['input_domain_manifest'],DOMAIN_MANIFEST));root=pathlib.Path(config['input_domain']).absolute();members={row['path']:row for row in manifest['members']};need(len(members)==35 and set(members)=={str(x.relative_to(root)) for x in root.rglob('*') if x.is_file()},'complete original 35-member input domain')
 domain_bytes={name:read(root/name,row) for name,row in members.items()};need(identity(domain_bytes['input-domain.json'])==DOMAIN,'complete original six-input domain');domain=json.loads(domain_bytes['input-domain.json']);need(len(domain['records'])==6,'all original held inputs')
 c=e.Classifier(config['source_dir'],config['source_manifest']);need(c.source_summary['source_manifest_sha256']==prior['source']['source_manifest_sha256'],'unchanged complete source population');results=[]
 for row in domain['records']:
  data={key:domain_bytes[row[key]['path']] for key in ('request_blob','owner_blob','original_request','original_owner_gzip','original_owner_control','original_frame_transport')};body=data['request_blob'];owner=data['owner_blob'];framed=data['original_request']
  need(framed[:8]==b'HTOWNR01' and struct.unpack_from('<Q',framed,8)[0]==len(body) and framed[16:]==body,'original complete request framing');need(gzip.decompress(data['original_owner_gzip'])==owner and len(data['original_owner_control'])==264 and struct.unpack_from('<Q',data['original_owner_control'],40)[0]==len(owner),'entire original Owner-before bytes')
  transport=json.loads(data['original_frame_transport']);need(transport['index']==row['frame'] and transport['request_sha256']==identity(framed)['sha256'] and transport['owner_before']['length']==len(owner),'original request/Owner framing only')
  need(row['output_capacity'] is None and row['response_used_for_expected_classification'] is False,'original missing capacity field preserved')
  matches=[x for x in prior['records'] if (x['pid'],x['frame'])==(row['pid'],row['frame'])];need(len(matches)==1,'exact prior held population member');old=matches[0];need(old['request']==identity(body) and old['owner_before']==identity(owner),'unchanged original body and Owner')
  default=c.analyze(body,owner,None);need(default==old['default_analysis_unchanged'],'entire old default analysis unchanged')
  actual=c.analyze(body,owner,capacity);need(actual['status']=='HOLD_ENTRY_OR_ALLOCATION_PATH' and actual['reached_entry'] is None and actual['allocation_success_assumed'] is False,'allocation uncertainty remains an actual hold')
  rejected=False
  try:c.classify(body,owner,capacity)
  except e.Hold:rejected=True
  need(rejected,'strict original Boolean classifier must still refuse')
  worlds=[]
  for flags in itertools.product((False,True),repeat=2):
   world=r.evaluate(c,body,owner,r.CapacityInterval(capacity,capacity),flags);need(world['hypothetical_reached_core_entry']==all(flags) and world['actual_reached_entry'] is None and world['opaque_callee_count']==0,'complete resource-only conditional execution')
   need(world['allocation_conditions'][0]['amount']==5056,'same scratch allocation')
   if flags[0]:need(world['allocation_conditions'][1]['amount']==(305808 if not owner else 699024),'same first trial allocation')
   worlds.append(world)
  results.append(dict(pid=row['pid'],frame=row['frame'],case=row['case'],request=identity(body),owner_before=identity(owner),original_recorded_output_capacity=None,source_proved_invocation_capacity=capacity,original_default_analysis=default,capacity_bound_analysis=actual,capacity_uncertainties_removed=sorted(set(default['uncertainties'])-set(actual['uncertainties'])),strict_classifier_rejected=True,allocation_worlds=worlds,actual_reached_entry=None,historical_allocation_outcomes_supplied=False))
 for row in reads:
  raw,physical=stable(row['path']);need(identity(raw)==row['identity'] and physical==row['physical'],'all complete proof inputs unchanged after evaluation')
 need(stable(args.config)==(config_raw,config_physical) and not blocked and not any(n=='torch' or n.startswith('torch.') for n in sys.modules),'no execution or input mutation')
 result=dict(schema='heptatorch.generator131.fixed-source-capacity-six-allocation-holds.v1',status='PASS_FIXED_SOURCE_CAPACITY_SIX_ALLOCATION_HOLDS_RETAINED',capacity_proof=proof,native_range_binding=native_binding,source=c.source_summary,complete_input_reads=reads,prior_conditions=PRIOR[config['prior_kind']],input_domain=DOMAIN,complete_input_domain_members=35,source_cases=6,resource_only_conditional_worlds=24,records=results,negative_controls=controls,derived_invocation_capacity=capacity,original_capacity_fields_rewritten=False,historical_reached_entry_changed=False,historical_allocation_outcomes_supplied=False,observer_response_or_owner_after_used_for_expected_results=False,blocked_execution_attempts=blocked,no_native_application_or_Torch_executed=True,classification_pending=True,general_classifier_complete=False,whole35_qualified=False,full_pytorch_rewrite_complete=False)
 save(args.output/'report.json',result);summary={k:result[k] for k in ('status','source_cases','resource_only_conditional_worlds','derived_invocation_capacity','classification_pending','whole35_qualified','full_pytorch_rewrite_complete')};summary.update(report=identity((args.output/'report.json').read_bytes()),negative_controls=len(controls),removed_uncertain_branches=sum(len(x['capacity_uncertainties_removed']) for x in results));save(args.output/'summary.json',summary);print(json.dumps(summary,sort_keys=True),flush=True)
if __name__=='__main__':main()
