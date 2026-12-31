import base64,hashlib,json,os,resource,subprocess,time,zlib
from pathlib import Path
ROOT=Path("/tmp/heptatorch-root-owner-journal-word-copy-v11")
SOURCE=Path("/workspace/heptatorch-root-integer-classification-v2/canonical110/source82/tools/current_runtime/source")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def child_limits():
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2<<30,2<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));os.nice(19)
prior_path=Path('/workspace/heptatorch-root-owner-journal-bulk-io-recovered-v1/restored/actual-model/COMPLETE_PROOF.json.zlib')
prior_packed=prior_path.read_bytes();need(pin(prior_packed)=={'bytes':29435,'sha256':'f4584dff53f550cb9522d1bafc91603ab7d5e3a444053ae3cbebdc1576384e98'},'complete previous actual model proof')
prior_envelope={'compressed':pin(prior_packed),'decoded':{'bytes':1633975,'sha256':'04bc4449aba37af1e2781d07f63e7194606f7ffefd9d11daed867557f5b5addc'},'data_base64':base64.b64encode(prior_packed).decode()}
with (ROOT/'PRIOR_PROOF_ENVELOPE.json').open('xb')as f:f.write(enc(prior_envelope))
inputs=[ROOT/'CHECK_QUERY_JOURNAL_WORD_COPY.py',ROOT/'VERIFY_QUERY_JOURNAL_WRITESET.py',ROOT/'owners.after.hepta',ROOT/'owners.before.hepta',SOURCE/'runtime.hepta',SOURCE/'units/owners.hepta',ROOT/'PRIOR_PROOF_ENVELOPE.json']
before={str(p):p.read_bytes()for p in inputs}
command=['python3','-I','-S','-B',str(inputs[0]),'--runtime',str(SOURCE/'runtime.hepta'),'--old-owner',str(SOURCE/'units/owners.hepta'),'--new-owner',str(ROOT/'owners.after.hepta'),'--output',str(ROOT/'actual-model')]
start=time.monotonic()
try:
 p=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120,preexec_fn=child_limits)
 code=p.returncode;out=p.stdout;err=p.stderr;timed_out=False
except subprocess.TimeoutExpired as ex:
 code=None;out=ex.stdout or b'';err=ex.stderr or b'';timed_out=True
elapsed=time.monotonic()-start
(ROOT/'model.stdout.log').write_bytes(out);(ROOT/'model.stderr.log').write_bytes(err)
process={'command':command,'exit_code':code,'timed_out':timed_out,'elapsed_seconds':elapsed,'stdout':pin(out),'stderr':pin(err),'limits':{'CPU_seconds':90,'wall_seconds':120,'address_space_bytes':2<<30,'nice':19},'inputs':{n:pin(b)for n,b in before.items()},'native_execution':False}
(ROOT/'MODEL_PROCESS.json').write_bytes(enc(process))
need(code==0 and not timed_out and not err,'actual complete model process')
def unpack(packed,want):
 d=zlib.decompressobj();raw=d.decompress(packed)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail,'single exact zlib');need(want is None or pin(raw)==want,'decoded whole proof');return raw
env=json.loads(before[str(ROOT/'PRIOR_PROOF_ENVELOPE.json')]);packed=base64.b64decode(env['data_base64'],validate=True);need(pin(packed)==env['compressed'],'whole original packed proof')
prior=json.loads(unpack(packed,env['decoded']))
actual_raw=unpack((ROOT/'actual-model/COMPLETE_PROOF.json.zlib').read_bytes(),None);actual=json.loads(actual_raw)
need(prior.keys()==actual.keys(),'entire proof schema')
need(prior['inputs']['runtime']==actual['inputs']['runtime'] and prior['inputs']['old']==actual['inputs']['old'],'entire original inputs')
need(actual['inputs']['new']==pin(before[str(ROOT/'owners.after.hepta')]),'whole candidate input')
for key in ('schema','header_cases','truncated_prefixes','mutants','modeled_word_primitives','explicit_query_root_cuts','native_qualification'):need(actual[key]==prior[key],'unchanged entire original proof field '+key)
for key in prior['maximum']:
 if key!='interpreted_steps':need(actual['maximum'][key]==prior['maximum'][key],'unchanged maximum '+key)
# The existing VM treats getw/putw as primitive cuts. Record both step counts; no native cost is inferred.
need(len(prior['entry_cases'])==len(actual['entry_cases'])==52,'all original48 plus4')
deltas=[]
for old,new in zip(prior['entry_cases'],actual['entry_cases']):
 need(old.keys()==new.keys(),'complete entry fields')
 for key in old:
  if key!='candidate_calls':need(old[key]==new[key],'original full entry field '+key)
 if 'candidate_calls'in old:
  a=old['candidate_calls'];b=new['candidate_calls'];n=a.count('owner_inspect_journal_transfer')
  need(n==b.count('owner_inspect_journal_transfer'),'same complete transaction transfers')
  need([x for x in a if x not in ('getw','putw','object_address')]==[x for x in b if x not in ('getw','putw','object_address')],'all original nondescriptor-word call order')
  need(a.count('getw')-b.count('getw')==3*n and a.count('putw')-b.count('putw')==3*n and b.count('object_address')-a.count('object_address')==3*n,'exact three live descriptor word copies per original entry fixture')
  deltas.append({'action':old['action'],'error':old['error'],'family':old['family'],'view':old['view'],'transfers':n,'removed_getw':3*n,'removed_putw':3*n,'added_object_address':3*n})
oldpins=prior['complete_executed_body_pins'];newpins=actual['complete_executed_body_pins']
need(oldpins.keys()==newpins.keys(),'same complete executed body population')
for name in oldpins:
 if name!='owner_inspect_journal_transfer':need(oldpins[name]==newpins[name],'every other whole executed body unchanged '+name)
need(all(Path(n).read_bytes()==b for n,b in before.items()),'all complete final inputs')
report={'schema':'heptatorch.owner-journal.word-copy.actual-original-model-review.v1','status':'PASS_ALL_ORIGINAL_MODELS_AND_COMPLETE_RESULT_RELATION','process':process,'actual_report':json.loads((ROOT/'actual-model/REPORT.json').read_bytes()),'original_complete_proof':env['decoded'],'new_complete_proof':pin(actual_raw),'all_original52_entry_buffer_and_result_fields_equal':True,'exact_call_deltas':deltas,'maximum_steps_before':prior['maximum']['interpreted_steps'],'maximum_steps_after':actual['maximum']['interpreted_steps'],'all_other_complete_executed_body_pins_equal':True,'native_execution':False,'original3043_qualification':None}
(ROOT/'ROOT_MODEL_REPORT.json').write_bytes(enc(report));print(json.dumps({'status':report['status'],'model_elapsed':report['actual_report']['elapsed_seconds'],'maximum_steps_before':report['maximum_steps_before'],'maximum_steps_after':report['maximum_steps_after'],'whole_new_proof':pin(actual_raw)},sort_keys=True))
