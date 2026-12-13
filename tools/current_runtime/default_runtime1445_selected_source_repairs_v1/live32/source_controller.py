#!/usr/bin/env python3
"""Prepare live32 against its exact cold producer; execute no Tensor or Torch."""
from pathlib import Path
import ast,hashlib,json,stat,sys,types
B=Path('/home/qq/heptatorch-work/20261210-96be4b2d')
P=B/'default-runtime1445-integration-v1/complete206-prepared-generator-identity-v2/candidate'
OLD=B/'default-runtime1445-integration-v1/actual-original35-complete16365-after-F64-12426-v1/native/live32'
BUILD=B/'rankn152-singleton-copy1445-draft-v1/native-build-v1'
WORK=B/'default-runtime1445-live32-producer-owner-repair-v1'
Q=WORK/'source-v1';OUT=WORK/'source-admission-v1'
SOURCE='a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08'
IMAGE='d346f0159c5be0b326bbc4a8ef9143f21caf40df87a2e2a22adc022f6271a78c'
BUILD_SHA='1e162e9670cac5e1fd228959e5483ae89d49f693f432892602bdc7d2b8b28f78'
OLD_BUILDER='9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d'
BUILDER='6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead'
OLD_OWNERS='867a27b3a86634ea6a873909eb8bc16d5d8027c98c7cb9340376fba51312ec86'
OWNERS='eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e'
OUTER_OLD='b35782944e2e6109a1d6ff16eb05ee2ae22b27c114f727a5cb1cc7b1738cdabc'
OUTER_NEW='926a4e5fff14d89ef1d27c819255335cd5f9bf3b8d0553d385c0ef71c7a57a93'
READER='5167d530c3cdc69b2a49401801dd85f959fc4ebebf32c4cb156bd345f7064a0b'
PROCESS='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
FAILED='b130e8500dcc91a386dfb9924434cd462a6048fd3c948c8f15e1cd841e32b6e8'
WATCH={}
def need(value,message):
 if not value:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def encode(value):return(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def read(path,pin=None,size=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,'regular single-link original')
 raw=path.read_bytes();b=path.lstat();fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(fields(a)==fields(b)and len(raw)==a.st_size and(pin is None or sha(raw)==pin)and(size is None or len(raw)==size),'complete stable original '+str(path))
 value=(raw,stat.S_IMODE(a.st_mode));need(str(path)not in WATCH or WATCH[str(path)]==value,'unchanged original bytes/mode');WATCH[str(path)]=value;return raw
def put(path,raw):
 with path.open('xb')as f:f.write(raw)
 path.chmod(0o600);need(path.read_bytes()==raw and stat.S_IMODE(path.stat().st_mode)==0o600,'complete create-only output')
 return dict(path=str(path),bytes=len(raw),sha256=sha(raw),mode=0o600)
def definitions(raw):
 lines=raw.splitlines(keepends=True)
 return {n.name:b''.join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
def change_two(before):
 out=before;edits=[]
 for label,old,new in [('actual cold producer',OLD_BUILDER,BUILDER),('actual compiled owners',OLD_OWNERS,OWNERS)]:
  a,b=old.encode(),new.encode();need(out.count(a)==1 and out.count(b)==0,'unique complete identity replacement '+label)
  out=out.replace(a,b,1);edits.append(dict(label=label,before=old,after=new,count=1))
 inverse=out
 for row in reversed(edits):
  a,b=row['before'].encode(),row['after'].encode();need(inverse.count(b)==1,'unique complete identity inverse');inverse=inverse.replace(b,a,1)
 need(inverse==before,'whole original outer inverse');a,b=definitions(before),definitions(out)
 need(a.keys()==b.keys()and [n for n in a if a[n]!=b[n]]==['inventory_edits'],'only inventory_edits body changed')
 return out,edits
def load(path,raw,name):
 module=types.ModuleType(name);module.__file__=str(path);exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__);return module
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),'isolated Python3.12')
 config_raw=sys.stdin.buffer.read();config=json.loads(config_raw)
 need(config['schema']=='heptatorch.default1445.live32-producer-owner-source-config.v1'and config['source_directory']==str(Q)and config['output_directory']==str(OUT),'exact new SOURCE namespace')
 need(not WORK.exists(),'fresh independent preparation')
 before=read(P/'tests/current_runtime_live32.py',OUTER_OLD,18271);reader=read(P/'tests/current_runtime_live32_readback.py',READER,13106)
 after,edits=change_two(before);need(sha(after)==OUTER_NEW,'fixed full successor source')
 expected={'current_runtime_live32.py':after,'current_runtime_live32_readback.py':reader}
 need(set(config['files'])==set(expected),'exact two complete production files')
 for name,raw in expected.items():
  row=config['files'][name];need(row['text'].encode()==raw and row['bytes']==len(raw)and row['sha256']==sha(raw),'exact inline file '+name)
 seen=set()
 for row in config['original_inputs']:
  need(row['path']not in seen,'unique whole original input');seen.add(row['path']);read(row['path'],row['sha256'],row['bytes'])
 cold=json.loads(read(BUILD/'build.json',BUILD_SHA,45960))
 need(cold['source_sha256']==SOURCE and cold['native_sha256']==IMAGE and len(cold['units'])==28 and len(cold['processes'])==29,'same actual28 object cold')
 producer_path=B/'HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2/build_portable.py';producer=read(producer_path,BUILDER,18770)
 rows=[(p,r)for p,r in cold['inputs'].items()if r['sha256']==BUILDER]
 need(len(rows)==1 and rows[0][0]==str(producer_path)and rows[0][1]['bytes']==len(producer),'exact actually executed cold producer')
 support=[n for n in ast.parse(producer).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='SUPPORT'for t in n.targets)]
 need(len(support)==1 and ast.literal_eval(support[0].value)['owners']==OWNERS,'original portable SUPPORT unchanged')
 rows=[(p,r)for p,r in cold['inputs'].items()if p.endswith('/owners.hepta')]
 need(len(rows)==1 and rows[0][1]['sha256']==OWNERS,'exact cold owner source');read(rows[0][0],OWNERS,19708)
 units=[r for r in cold['units']if r['name']=='owners'];need(len(units)==1 and units[0]['source_sha256']==OWNERS,'actual compiled owner unit')
 failure=json.loads(read(OLD/'original/report.json',FAILED,8123))
 need(failure['status']=='FAIL'and failure['native_executed']is False and failure['Torch_executed']is False and len(failure['case_plan'])==32,'original pre-native failure and32 cases retained')
 process_path=P/'tests/current_runtime_process.py';process=load(process_path,read(process_path,PROCESS,9586),'exact_live32_original_source_supervisor')
 WORK.mkdir();Q.mkdir();OUT.mkdir();put(OUT/'source-config.json',config_raw)
 for name,raw in expected.items():put(Q/name,raw)
 put(OUT/'whole-outer-inverse.json',encode(dict(before_sha256=sha(before),after_sha256=sha(after),before_text=before.decode(),after_text=after.decode(),edits=edits,whole_inverse_exact=True)))
 execution=OUT/'preparation-execution';execution.mkdir()
 argv=[sys.executable,'-I','-S','-B',str(Q/'current_runtime_live32.py'),'--repository',str(P),'--source-package',str(OLD/'source'),'--build-directory',str(BUILD),'--expected-build-sha256',BUILD_SHA,'--output',str(OUT/'prepared'),'--prepare-only']
 receipt=process.execute(argv,execution,300,cwd=P,mirror_stderr=True)
 need(receipt['exit_code']==0 and receipt['stdout_EOF']and receipt['stderr_EOF']and not receipt.get('timed_out',False)and not receipt['forced_cleanup']and receipt['running_descendants_after_cleanup']==[],'complete actual SOURCE preparation')
 prepared=OUT/'prepared';outer_raw=read(prepared/'report.json');outer=json.loads(outer_raw)
 inner_raw=read(prepared/'original/report.json');inner=json.loads(inner_raw)
 need(outer['status']==inner['status']=='PREPARED_NOT_RUN'and outer['expected_cases']==32 and inner['case_plan']==failure['case_plan']and outer['native_executed']is False and outer['Torch_executed']is False and inner['native_executed']is False and inner['Torch_executed']is False,'original32 and complete original build SOURCE without numerical execution')
 child=outer['execution']
 need(child['timeout_seconds']==180 and child['exit_code']==0 and child['stdout_EOF']and child['stderr_EOF']and not child.get('timed_out',False)and not child['forced_cleanup'],'original inner180 SOURCE budget and full EOF')
 need(outer['all_inputs_unchanged']and not outer['changed_inputs'],'complete original outer custody')
 for relative,pin,size in [('adaptation/executed-run.py','b43dfa3d746fe6bf752bf7801d95898db72a78ffa7c61ff4e903019e22fdb589',32153),('adaptation/executed-readback.py','3ce1d82f9bbc0c0bc11a309bd337dd08d3b6179d3989b77d1e91cd75faafa5ba',15049),('original/executed-admission.py','03f3a12daffbb3957e130ed7b0cbcfa7baf6275c0d1b800c30da726538a02478',9299)]:
  read(prepared/relative,pin,size)
 for path,(raw,mode)in list(WATCH.items()):need(read(path,sha(raw),len(raw))==raw and WATCH[path][1]==mode,'final whole byte/mode recheck')
 inventory={p:dict(bytes=len(raw),sha256=sha(raw),mode=mode)for p,(raw,mode)in WATCH.items()}
 inventory_record=put(OUT/'input-inventory.json',encode(inventory))
 result=dict(schema='heptatorch.default1445.live32-producer-owner-source-result.v1',status='PASS_SOURCE_PREPARATION_ONLY',source_sha256=SOURCE,native_sha256=IMAGE,actual_cold_build_sha256=BUILD_SHA,actual_producer_sha256=BUILDER,actual_owners_sha256=OWNERS,original_failed_inner_sha256=FAILED,production_source_sha256=OUTER_NEW,readback_source_sha256=READER,complete_two_literal_outer_inverse=True,original_32_case_plan_unchanged=True,original_numerical_timeout_seconds=1800,original_prepare_timeout_seconds=180,actual_original_admission_completed=True,native_executed=False,Torch_executed=False,compiler_executed=False,numerical_qualification_granted=False,original35_12790_restarted=False,prepared_report=dict(path=str(prepared/'report.json'),bytes=len(outer_raw),sha256=sha(outer_raw)),original_preparation_report=dict(path=str(prepared/'original/report.json'),bytes=len(inner_raw),sha256=sha(inner_raw)),execution=receipt,input_inventory=inventory_record,all_inputs_unchanged=True)
 put(OUT/'report.json',encode(result));print(json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':main()
