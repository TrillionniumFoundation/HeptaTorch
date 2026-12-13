"""Read original H, all fixed inputs, and unchanged eleven/12567 custody readers.

No Torch or subprocess starts here. Whole process environment receipts are
compared only in memory; this reader never prints or copies those values.
"""
from pathlib import Path
import json

def need(v,m):
 if not v:raise ValueError('exact dense detach reference: '+m)
def sdk(value):
 need(value.get('isError')is False,'original successful SDK envelope')
 text=[x['text']for x in value['content']if x['type']=='text']
 need(len(text)==1,'one complete original SDK JSON text');return json.loads(text[0])
def complete_h(capsule,expected):
 request=capsule['request'];need(request==expected['request'],'entire original typed process request')
 launch=sdk(capsule['launch_SDK']);terminal=sdk(capsule['status_SDK'])
 output=sdk(capsule['complete_output_SDK']if'complete_output_SDK'in capsule else capsule['output_SDK'])
 job=expected['job_id']
 need(launch['job']['id']==terminal['job_id']==output['job_id']==job
      and launch['job']['request_digest']==expected['request_digest']
      and launch['job']['launch_state']=='launched'and launch['job']['launch_error']is None
      and launch['reused']is False and launch['launch']['ok']is True,'same original actual launched job')
 for key in('executable','args','cwd','host','idempotency_key'):
  need(launch['job'][key]==request[key],'complete original launch field '+key)
 need(launch['job']['env_keys']==sorted(request['env']),'exact submitted environment names')
 need(terminal['state']=='succeeded'and terminal['exit_code']==0 and terminal['output_complete']is True
      and terminal['output_durable']is True and terminal['timed_out']is False
      and terminal['cancelled']is False and terminal['automatic_retry']is False,'actual terminal and full streams')
 streams={}
 for channel in('stdout','stderr'):
  row=output[channel];raw=bytes.fromhex(row['bytes_hex'])
  need(raw==row['text'].encode()and row['offset']==0 and row['next_offset']==row['size']==len(raw)
       ==expected['log_bytes'][channel]and row['eof']is True
       and terminal['log_bytes'][channel]==dict(seen=len(raw),stored=len(raw))
       and terminal['log_errors'][channel]is None and terminal['log_synced'][channel]is True
       and terminal['log_truncated'][channel]is False,'full exact actual '+channel)
  streams[channel]=raw
 need(streams['stderr']==b'','no actual error output')
 rows=[json.loads(line)for line in streams['stdout'].splitlines()]
 need(rows and all(isinstance(row,dict)for row in rows),'complete original JSON stdout records')
 return dict(job_id=job,rows=rows,request_digest=expected['request_digest'],whole_actual_H_verified=True)
def physical(capsule,inputs,pins,sha):
 result=sdk(capsule['physical_SDK'])
 need(result['encoding']=='utf-8'and result['truncated']is False
      and{f['path']for f in result['files']}==set(pins),'whole exact physical read set')
 values={}
 for f in result['files']:
  path=f['path'];pin=pins[path];raw=f['text'].encode()
  need(f['eof']is True and len(raw)==f['size']==pin['bytes']and sha(raw)==f['sha256']==pin['sha256'],
       'whole original physical bytes '+path)
  need(inputs.bind(path,pin['sha256'],pin['bytes'],pin.get('mode'))==raw,'current whole input equals captured physical bytes '+path)
  values[path]=raw
 return values

def producer_manifest(family,contract,source_inventory,manifest):
 need(family['kind']in('half','f64'),'fixed reference producer family')
 repository=Path(family['reference_H']['request']['cwd'])
 package=Path(family['reference_contract']).parent
 original='original-half47-controls.py'if family['kind']=='half'else'original-f6448-controls.py'
 local={'cases.py','complete-source-derivation.json','reference.py',original}
 need(set(contract['local_inputs'])==local,'exact four original producer-local inputs')
 common=(
  'compatibility/pytorch-oracle-lock.json',
  'tests/pinned_reference_custody.py',
  'tests/pytorch_oracle.py',
  'tools/current_runtime/empty_saved_view_lifetime/fixtures.py',
  'tools/current_runtime/empty_saved_view_lifetime/qualify.py',
  'tools/current_runtime/empty_saved_view_lifetime/witness_replay.py',
  'tools/current_runtime/nan_to_num_f32_qualification/common.py',
  'tools/current_runtime/parameterized_elu_layout_f32/qualify.py')
 expected={str(package/name)for name in local|{'reference-contract.json'}}
 expected.update(str(repository/name)for name in common)
 need(len(expected)==13 and set(manifest)==expected,
      'exact five local and eight common actual producer source paths')
 for path in expected:
  row=manifest[path]
  need(isinstance(row,dict)and set(row)=={'bytes','mode','sha256','snapshot'},
       'whole original producer manifest row schema '+path)
  need(path in source_inventory and
       {name:row[name]for name in('bytes','mode','sha256')}==source_inventory[path],
       'each producer source has the identical original SOURCE-admission identity '+path)
  need(row['snapshot']=='source-inputs/'+row['sha256']+'.bin',
       'each original producer source has its exact whole snapshot role '+path)
 return tuple(sorted(expected))

def admit(root,family,inputs,support):
 source_capsule=json.loads(support.pinned(inputs,root/family['source_capsule']['name'],family['source_capsule']))
 reference_capsule=json.loads(support.pinned(inputs,root/family['reference_capsule']['name'],family['reference_capsule']))
 source_h=complete_h(source_capsule,family['source_H']);reference_h=complete_h(reference_capsule,family['reference_H'])
 source_files=physical(source_capsule,inputs,family['source_physical'],support.sha)
 reference_files=physical(reference_capsule,inputs,family['reference_physical'],support.sha)
 source_report=json.loads(source_files[family['source_report']])
 source_inventory=json.loads(source_files[family['source_inventory']])
 controls=json.loads(source_files[source_report['controls']['path']])
 report=json.loads(reference_files[family['reference_report']]);observations=reference_files[family['observations']]
 c=json.loads(source_files[family['reference_contract']]);n=family['cases']
 need(source_h['rows'][-1]==source_report and reference_h['rows'][-1]==report,'physical reports equal actual whole stdout records')
 need(source_report['status']=='PASS_SOURCE_ONLY'and source_report['source_identity_refusals']==12
      and len(controls)==len({x['label']for x in controls})==12
      and all(x['refusal_type']=='ValueError'for x in controls)and source_report['all_inputs_unchanged']is True
      and source_report['cases']==n and source_report['snapshot_fields_count']==14
      and source_report['native_executed']is source_report['Torch_executed']is False,
      'whole actual source controls without promoted numerical qualification')
 for path,pin in source_inventory.items():support.pinned(inputs,path,pin)
 need(len(source_inventory)==16,'all sixteen original source-admission inputs')
 need(report['status']=='PASS_FIXED_REFERENCE_ONLY'and report['cases']==c['cases']==n
      and report['cases_sha256']==c['cases_sha256']==source_report['cases_sha256']
      and report['source_contract_sha256']==source_report['source_contract_sha256']==support.sha(source_files[family['reference_contract']])
      and report['counts']==dict(success=n,rejected=0,detach_calls=n,mutation_calls=2*n)
      and report['observations']==dict(bytes=len(observations),sha256=support.sha(observations))
      and report['candidate_executed']is report['native_executed']is False
      and report['full_upstream_contract_qualified']is False,'same exact independent fixed-reference corpus and whole observations')
 checks=report['custody']['original_eleven_checks']
 need(len(checks)==11 and all(v is True for v in checks.values())
      and report['custody']['installed_before_members']==report['custody']['installed_after_members']==12567,
      'actual complete original fixed reference census')
 q=Path(family['reference_contract']).parent
 cases=support.module(inputs.bind(q/'cases.py',c['local_inputs']['cases.py']),q/'cases.py','dense_exact_cases_'+family['kind'])
 rows=[json.loads(line)for line in observations.splitlines()]
 need([row['spec']for row in rows]==cases.rows()and len(rows)==n and cases.digest(cases.rows())==c['cases_sha256'],
      'every complete independently fixed recipe')
 reference_root=Path(family['reference_report']).parent
 manifest=json.loads(support.pinned(inputs,reference_root/'source-input-manifest.json',family['reference_source_inventory']))
 producer_manifest(family,c,source_inventory,manifest)
 for path,pin in manifest.items():
  need(pin['snapshot']=='source-inputs/'+pin['sha256']+'.bin','exact source snapshot role')
  raw=inputs.bind(path,pin['sha256'],pin['bytes'],pin['mode'])
  need(inputs.bind(reference_root/pin['snapshot'],pin['sha256'],pin['bytes'])==raw,'whole actual source snapshot and original source agree')
 core,installed=raw_custody(family,reference_root,reference_h,checks,inputs,support)
 proof=dict(kind=family['kind'],cases=n,source_job=source_h['job_id'],reference_job=reference_h['job_id'],
  source_contract_sha256=report['source_contract_sha256'],observations=report['observations'],raw_original_custody=core,
  installed_custody=installed,whole_actual_H_verified=True,fresh_reference_process_not_old21_pool=True,
  original_suite_qualification_transferred=False,candidate_executed_by_this_reader=False,Torch_executed_by_this_reader=False)
 return rows,proof

def raw_custody(family,reference_root,reference_h,checks,inputs,support):
 request=family['reference_H']['request'];repository=Path(request['cwd'])
 helper_path=repository/'tests/pinned_reference_custody.py'
 raw=inputs.bind(helper_path,'fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e')
 custody=support.module(raw,helper_path,'dense_unchanged_custody_'+family['kind'])
 capsule=reference_root/'reference-capsule'
 receipt=json.loads(support.pinned(inputs,capsule/'reference-inputs.json',family['raw_receipt']));actual=receipt['actual_process']
 progress=reference_h['rows'][:-1]
 need([row['stage']for row in progress]==['eleven-original-provenance-checks-passed','before-installed-wheel-capture',
      'after-installed-wheel-capture','before-final-installed-wheel-capture','after-final-installed-wheel-capture']
      and all(row['pid']==actual['pid']for row in progress),'actual H progress and captured process have the same PID')
 need(actual['schema']=='heptatorch.pinned-reference.actual-process.v1'and actual['name']=='fixed_reference'
      and actual['argv']==[request['executable']]+request['args']and actual['cwd']==request['cwd']
      and type(actual['ppid'])is int and actual['ppid']>0
      and actual['flags']==dict(isolated=1,no_site=0,no_user_site=1,ignore_environment=1,dont_write_bytecode=1,optimize=0)
      and actual['python_runtime']['implementation']=='cpython'and actual['python_runtime']['version']==[3,12]
      and all(actual['environment'][name]==value for name,value in request['env'].items()),
      'complete submitted argv, strict isolated Python and five declared environment values')
 script=request['args'][2];q=Path(family['reference_contract']).parent
 c=json.loads(inputs.bind(q/'reference-contract.json',family['source_physical'][str(q/'reference-contract.json')]['sha256']))
 need(actual['script']['path']==script and actual['script']['sha256']==c['local_inputs']['reference.py'],
      'same actual producer script')
 support.pinned(inputs,script,actual['script']);support.pinned(inputs,actual['python']['path'],actual['python'])
 provenance=json.loads(support.pinned(inputs,reference_root/'oracle-provenance.json',family['raw_provenance']))
 def raw_read(relative,expected=None):
  if relative.startswith('pytorch76/'):path=capsule/relative.removeprefix('pytorch76/')
  elif relative=='inputs/runtime/python.bin':path=capsule/'reference-inputs/python.bin'
  elif relative.startswith('inputs/repository/'):
   label=relative.removeprefix('inputs/repository/')
   aliases={'build/pytorch-install.json':'pip-install.json','build/pytorch-reference-support-install.json':'numpy-pip-install.json'}
   path=capsule/'reference-inputs'/aliases[label]if label in aliases else repository/label
  else:raise ValueError('unknown unchanged original custody role '+relative)
  return inputs.bind(path,expected)
 core=custody.read_reference(raw_read,dict(oracle_provenance=provenance,allow_unverified_local=False),
  dict(local_observed_oracle=False,paths=dict(repository=str(repository))),actual)
 installed=custody.read_wheel_entities(repository,capsule,inputs.bind,actual)
 before=json.loads(inputs.bind(capsule/'installed-before.json'))
 need(receipt['distribution']['root']==before['distribution_root']and core['original_checks']==checks
      and installed['installed_wheel_members_verified']==12567,
      'raw eleven checks and every installed entity belong to the same actual process')
 return core,installed
