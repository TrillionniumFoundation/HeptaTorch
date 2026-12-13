"""Bind a future actual successful SOURCE job before any fixed3 native child."""
import json
from pathlib import Path
from common import HERE, require, parse, sha
import authority

def exact_source_request(request,contract,inputs):
 require(set(request)=={'host','executable','args','cwd','env','idempotency_key','timeout_seconds',
                        'cpu_quota_percent','memory_max_bytes','stdin'},'exact typed SOURCE request fields')
 resources=contract['SOURCE_request']
 require(request['host']=='ai395'and request['executable']==contract['python']
         and request['cwd']==contract['repository']and request['env']=={}
         and request['idempotency_key']==resources['idempotency_key']
         and request['timeout_seconds']==600==resources['timeout_seconds']
         and request['cpu_quota_percent']==100==resources['cpu_quota_percent']
         and request['memory_max_bytes']==4*(1<<30)==resources['memory_max_bytes'],
         'exact frozen SOURCE process and original resources')
 code=inputs.bind(HERE/'install_source.py').decode()
 require(type(request['stdin'])is str and request['args']==['-I','-S','-B','-c',code,sha(request['stdin'].encode())],
         'complete inline installer and entire exact standard-input configuration')
 cfg=parse(request['stdin'])
 require(set(cfg)=={'schema','package','output','source_contract_sha256','source_manifest_sha256','payload'}
         and cfg['schema']=='heptatorch.data-alias1493.fixed3-source-install-config.v1'
         and cfg['package']==str(HERE)and cfg['output']==contract['source_output']
         and cfg['source_contract_sha256']==sha(inputs.bind(HERE/'source-contract.json'))
         and cfg['source_manifest_sha256']==sha(inputs.bind(HERE/'source-manifest.json')),
         'exact standalone installer scope and complete immutable package')
 pin=cfg['payload']
 require(set(pin)=={'path','bytes','sha256','mode'}and pin['path']==contract['payload_path']
         and pin['mode']==0o600 and type(pin['bytes'])is int and pin['bytes']>0,
         'one original complete materialized payload')
 raw=inputs.bind(pin['path'],pin['sha256'],pin['bytes'],pin['mode']);payload=parse(raw)
 require(set(payload)=={'schema','package','source_contract_sha256','files'}
         and payload['schema']=='heptatorch.data-alias1493.fixed3-source-payload.v1'
         and payload['package']==str(HERE)and payload['source_contract_sha256']==cfg['source_contract_sha256'],
         'whole original frozen materialization envelope')
 manifest=parse(inputs.bind(HERE/'source-manifest.json'))
 require(set(payload['files'])==set(manifest['files'])|{'source-manifest.json'},'exact payload covers every package file')
 for name,row in payload['files'].items():
  require(inputs.bind(HERE/name,row['sha256'],row['bytes'],row['mode'])==row['text'].encode(),
          'all whole current package files equal original materialization')
 return cfg

def admit(inputs,contract,intent_path,intent_sha,authority_path,authority_sha):
 require(str(Path(intent_path))==contract['source_intent_path']
         and str(Path(authority_path))==contract['source_authority_path'],'two exact external evidence paths')
 for value in(intent_sha,authority_sha):
  require(type(value)is str and len(value)==64 and set(value)<=set('0123456789abcdef'),
          'actual pinned SOURCE intent and authority required; draft cannot run')
 intent=parse(inputs.bind(intent_path,intent_sha,mode=0o600))
 raw=inputs.bind(authority_path,authority_sha,mode=0o600);record=parse(raw)
 request=intent['request'];cfg=exact_source_request(request,contract,inputs)
 require(record['request']==request,'whole original SOURCE request, no changed field')
 terminal=parse(record['terminal_raw']);launch=parse(record['launch_raw'])
 require(type(terminal['log_bytes']['stdout']['stored'])is int and terminal['log_bytes']['stdout']['stored']>0,
         'one complete actual SOURCE stdout')
 stdout,_,H=authority.complete(record,request,record['job_id'],launch['job']['request_digest'],
                              terminal['log_bytes']['stdout']['stored'],0)
 out=Path(contract['source_output'])
 report_raw=inputs.bind(out/'report.json');report=parse(report_raw)
 require(stdout==(json.dumps(report,sort_keys=True,allow_nan=False)+'\n').encode(),
         'entire actual SOURCE stdout equals its full physical report')
 require(report['schema']=='heptatorch.data-alias1493.fixed3-source-result.v1'
         and report['status']=='PASS_FIXED3_SOURCE_AND_PURE_PREREQUISITES_ONLY'and report['stage']=='complete'
         and report['source_contract_sha256']==cfg['source_contract_sha256']
         and report['source_sha256']==contract['source_sha256']and report['native_sha256']==contract['native_sha256']
         and report['functions']==1493 and report['fixed_reference_cases']==3
         and report['data_alias_calls_to_qualify']==6 and report['fills_to_qualify']==12
         and report['releases_to_qualify']==9 and report['reference_snapshots']==48
         and report['reference_fields']==672 and report['source_positives']==2 and report['source_refusals']==12
         and report['all_inputs_unchanged']is True and report['materialization']==cfg['payload'],
         'complete own SOURCE, fixed three denominator and original gates')
 for name in ('Tensor_executed','Torch_executed','compiler_executed','old_numerical_qualification_transferred'):
  require(report[name]is False,'SOURCE cannot confer product execution '+name)
 expected={'package-proof.json','build-binding.json','reference-binding.json','source-controls.json','complete-inputs.json'}
 require(set(report['outputs'])==expected,'all five complete original SOURCE results')
 documents={}
 for name,pin in report['outputs'].items():
  require(set(pin)=={'path','bytes','sha256','mode'}and pin['path']==str(out/name),
          'whole original SOURCE result path')
  documents[name]=parse(inputs.bind(pin['path'],pin['sha256'],pin['bytes'],pin['mode']))
 census=documents['complete-inputs.json']
 require(type(census)is dict and len(census)==report['complete_input_count']and len(census)>=12567,
         'all original SOURCE inputs, including full installed-member census')
 for path,pin in census.items():
  require(set(pin)=={'bytes','sha256','mode','identity'}and type(pin['identity'])is list and len(pin['identity'])==6
          and all(type(value)is int for value in pin['identity'])
          and Path(path).is_absolute()and str(Path(path))==path and '..'not in Path(path).parts,
          'whole original input identity record')
  inputs.bind(path,pin['sha256'],pin['bytes'],pin['mode'])
 controls=documents['source-controls.json']
 require(controls['status']=='PASS_TWO_ACTUAL_POSITIVES_TWELVE_SOURCE_REFUSALS_ONLY'
         and controls['positive_count']==len(controls['positives'])==2
         and controls['refusal_count']==len(controls['refusals'])==12
         and len({r['label']for r in controls['refusals']})==12
         and all(r['refused']is True and r['type']in('ValueError','AssertionError')for r in controls['refusals']),
         'actual normal controls, not generic-exception or native success')
 return dict(status='PASS_BOUND_ACTUAL_FIXED3_SOURCE_AUTHORITY',authority_sha256=sha(raw),
  exact_intent_sha256=intent_sha,actual=H,physical_report_sha256=sha(report_raw),
  complete_source_input_count=len(census),current_source_bytes_and_modes_rechecked=True,
  recorded_source_inodes_not_replaced_with_current_values=True,source_is_not_native_credit=True),documents
