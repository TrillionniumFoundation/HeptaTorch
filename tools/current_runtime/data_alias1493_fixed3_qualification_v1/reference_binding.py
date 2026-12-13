"""Admit exact actual14f32 observations using original eleven and 12567 custody readers."""
import json
from pathlib import Path
from common import HERE, require, parse, sha, load
import authority

def copied(inputs,path,packaged):
 raw=inputs.bind(HERE/packaged)
 current=inputs.bind(path,sha(raw),len(raw))
 require(current==raw,'whole separately frozen original result equals its physical source')
 return raw

def admit(inputs,meta):
 r=meta['reference'];out=Path(meta['reference_directory']);repo=Path(meta['repository'])
 original=parse(inputs.bind(HERE/'evidence/reference14f32-H.json'))
 require(original['request']==r['request']and original['job_id']==r['job_id']
         and original['request_digest']==r['request_digest'],'complete fixed original reference job')
 stdout,stderr,hproof=authority.complete(authority.project_reference(original),r['request'],
  r['job_id'],r['request_digest'],r['stdout_bytes'],r['stderr_bytes'])
 physical={}
 for row in r['files']:
  require(row['path'].startswith(str(out)+'/'),'exact reference result root')
  raw=copied(inputs,row['path'],row['packaged'])
  require(len(raw)==row['bytes']and sha(raw)==row['sha256'],'whole frozen original result pin')
  physical[str(Path(row['path']).relative_to(out))]=raw
 require(len(physical)==10,'all ten originally frozen small reference results')
 report=parse(physical['report.json']);receipt=parse(physical['reference-capsule/reference-inputs.json'])
 actual=receipt['actual_process'];request=r['request']
 require(actual['schema']=='heptatorch.pinned-reference.actual-process.v1'and actual['name']=='fixed_reference'
         and actual['argv']==[request['executable'],*request['args']]and actual['cwd']==request['cwd']
         and actual['python']['path']==request['executable']and actual['script']['path']==request['args'][2]
         and actual['flags']==dict(isolated=1,no_site=0,no_user_site=1,ignore_environment=1,dont_write_bytecode=1,optimize=0)
         and type(actual['pid'])is int and actual['pid']>0 and type(actual['ppid'])is int and actual['ppid']>0,
         'original isolated reference process, interpreter, script and full argv')
 require(all(actual['environment'].get(k)==v for k,v in request['env'].items())
         and actual['environment']['HEPTA_RUNTIME_JOB_ID']==r['job_id']
         and receipt['cpu_capability']=='AVX2','same original fixed environment and AVX2 reference')
 lines=stdout.splitlines(keepends=True)
 require(len(lines)==6 and all(line.endswith(b'\n')for line in lines)
         and parse(lines[-1])==report
         and lines[-1]==(json.dumps(report,sort_keys=True)+'\n').encode(),
         'entire reference stdout ends in exact physical report serialization')
 stages=['eleven-original-provenance-checks-passed','before-installed-wheel-capture',
         'after-installed-wheel-capture','before-final-installed-wheel-capture','after-final-installed-wheel-capture']
 progress=physical['process-progress.jsonl']
 require(progress==b''.join(lines[:5]),'complete original progress file is the same five stdout records')
 for index,line in enumerate(lines[:5]):
  row=parse(line)
  require(row['pid']==actual['pid']and row['stage']==stages[index],'same original process progress order')
  if index in(2,4):require(row['installed_members']==12567,'full installed count in both actual captures')
 source_manifest=parse(physical['source-input-manifest.json'])
 require(source_manifest==r['expected_source_manifest']and len(source_manifest)==14,
         'independently frozen six original local files plus eight fixed source dependencies')
 for name,pin in source_manifest.items():
  raw=inputs.bind(name,pin['sha256'],pin['bytes'],pin['mode'])
  snapshot=inputs.bind(out/pin['snapshot'],pin['sha256'],pin['bytes'])
  require(snapshot==raw and pin['snapshot']=='source-inputs/'+pin['sha256']+'.bin',
          'complete current source and exact original captured source bytes')
 local=Path(meta['reference_source_directory'])
 contract_raw=copied(inputs,local/'reference-contract.json','origin/reference/reference-contract.json')
 require(sha(contract_raw)==r['contract_sha256'],'unchanged original premeasurement contract')
 contract=parse(contract_raw)
 for name,pin in contract['local_inputs'].items():
  raw=copied(inputs,local/name,'origin/reference/'+name)
  require(sha(raw)==pin,'unchanged whole original reference source')
 cases=load(HERE/'origin/reference/cases.py','data_alias_fixed_original_cases')
 specs=cases.rows()
 require(len(specs)==contract['cases']==report['cases']==3
         and cases.digest(specs)==contract['cases_sha256']==report['cases_sha256'],
         'unchanged original finite three premeasurement input recipes')
 observations=physical['observations.jsonl']
 require(report['observations']==dict(bytes=len(observations),sha256=sha(observations))
         and observations.endswith(b'\n'),'whole actual observation stream')
 rows=[parse(line)for line in observations.splitlines()]
 require([row['spec']for row in rows]==specs and all(row['status']=='SUCCESS'and row['warnings']==[]for row in rows),
         'each complete actual reference input/result and exact order')
 require(report['schema']=='heptatorch.public-wide-data-alias.reference.v1'
         and report['status']=='PASS_FIXED_REFERENCE_ONLY'and report['source_contract_sha256']==r['contract_sha256']
         and report['counts']==dict(success=3,rejected=0,data_alias_calls=6,mutation_calls=12,Tensor_releases=9)
         and report['candidate_executed']is False and report['native_executed']is False
         and report['full_upstream_contract_qualified']is False,'limited original actual fixed reference counts')
 custody_raw=inputs.bind(repo/'tests/pinned_reference_custody.py',
   'fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e',52536,0o600)
 require(custody_raw==inputs.bind(HERE/'origin/pinned_reference_custody.py'),'whole unchanged original custody reader')
 custody=load(HERE/'origin/pinned_reference_custody.py','data_alias_original_reference_custody')
 provenance=parse(physical['oracle-provenance.json'])
 def read_raw(relative,expected=None):
  if relative.startswith('pytorch76/'):
   path=out/'reference-capsule'/relative.removeprefix('pytorch76/')
  elif relative=='inputs/runtime/python.bin':
   path=out/'reference-capsule/reference-inputs/python.bin'
  elif relative.startswith('inputs/repository/'):
   label=relative.removeprefix('inputs/repository/')
   aliases={'build/pytorch-install.json':'pip-install.json',
            'build/pytorch-reference-support-install.json':'numpy-pip-install.json'}
   path=out/'reference-capsule/reference-inputs'/aliases[label]if label in aliases else repo/label
  else:raise ValueError('unknown original reference raw-input role: '+relative)
  return inputs.bind(path,expected)
 core=custody.read_reference(read_raw,dict(oracle_provenance=provenance,allow_unverified_local=False),
   dict(local_observed_oracle=False,paths=dict(repository=str(repo))),actual)
 require(core['raw_reference_entities']==15 and len(core['original_checks'])==11
         and all(core['original_checks'].values())
         and report['custody']['original_eleven_checks']==core['original_checks'],
         'all fifteen original raw entities and unchanged eleven strict predicates')
 for label in('before','after'):
  pin=r['installed_'+label];raw=inputs.bind(pin['path'],pin['sha256'],pin['bytes'])
  snapshot=parse(raw)
  require(snapshot['actual_process']==actual and snapshot['distribution_root']==receipt['distribution']['root'],
          'same actual process and installation for core and full12567 snapshots')
 installed=custody.read_wheel_entities(repo,out/'reference-capsule',inputs.bind,actual)
 require(installed['installed_wheel_members_verified']==12567
         and installed['installed_wheel_bytes_verified']==751277549
         and report['custody']['installed_before_members']==report['custody']['installed_after_members']==12567,
         'unchanged complete original installed-member reader and both maps')
 proof=dict(status='PASS_FIXED3_REFERENCE_PURE_ADMISSION_ONLY',authority=hproof,
  original_report_sha256=sha(physical['report.json']),observations_sha256=sha(observations),
  reference_source_files=14,original_core_custody=core,original_installed_custody=installed,
  original_contract_sha256=r['contract_sha256'],cases=3,actual_reference_snapshots=48,
  actual_reference_fields=672,new_Torch_execution=False,new_native_execution=False,
  historical_recorded_inodes_not_forged=True,original_Half47_F6448_credit_transferred=False)
 return rows,proof
