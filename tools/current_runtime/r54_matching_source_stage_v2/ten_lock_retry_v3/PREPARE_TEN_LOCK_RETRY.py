"""Bind the ten actual immutable zero-byte H transport locks without exclusions."""
import ast,base64,copy,hashlib,json,os,zlib
from pathlib import Path
HERE=Path(__file__).parent;OLD=HERE/'install';OUT=HERE/'install-locks-v3'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p):return Path(p).read_bytes()
def write(n,b):
 p=OUT/n;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(read(p)==b,'immutable output '+n)
 else:
  with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,'whole prepared readback');return dict(path=str(p),**pin(b))
def whole_inverse(before,after,steps,schema):return dict(schema=schema,before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()),edits=steps)
def main():
 raw=read(HERE/'inputs/ACTUAL_DIRECTORY_DIAGNOSTIC.json');need(pin(raw)==dict(bytes=16575,sha256='122db81b823883dc95004ab1e327b2355eb480fadc45ed6914248b509ed927e7'),'complete original actual inventory')
 diagnostic=json.loads(raw);old_packet=read(OLD/'SOURCE_INSTALL_PACKET.json');packet=json.loads(old_packet);before_q=read(OLD/'SOURCE_INSTALL_REQUEST.json');oldq=packet['request'];need(enc(oldq)==before_q,'original whole request')
 before_code=read(OLD/'MATERIALIZE_SOURCE27_RETRY.v2.py');need(pin(before_code)==dict(bytes=63214,sha256='ef50fcf1890503a6a86a26679b82b0d9a0991d18b97a95b96252c8d6d84751f2'),'exact actual failed controller')
 old_launch_raw=read(OLD/'SOURCE_INSTALL_EXECUTION_ARGS.json');old_launch=json.loads(old_launch_raw)
 need(old_launch['args'][-1].encode()==before_code and old_launch['stdin'].encode()==old_packet,'whole original failed launch')
 failure={n:json.loads(read(HERE/'inputs'/('INSTALL_FAILED_'+n+'.raw.json')))for n in('START','STATUS','STREAMS')}
 job='1a2c6528865-49c7-20260';s=failure['STATUS'];need(failure['START']['job']['id']==s['job_id']==failure['STREAMS']['job_id']==job,'one genuine original failed installation')
 need(failure['START']['job']['args']==old_launch['args']and failure['START']['job']['idempotency_key']==old_launch['idempotency_key'],'original exact executed source and key')
 need(s['state']=='failed'and s['exit_code']==1 and s['timed_out']is False and all(s[k]is True for k in('output_complete','output_durable','terminal_publication_confirmed')),'genuine complete no-timeout failure')
 for n,size in [('stdout',0),('stderr',711)]:
  v=failure['STREAMS'][n];b=bytes.fromhex(v['bytes_hex']);need(v['eof']is True and v['offset']==0 and v['next_offset']==v['size']==len(b)==size and b==v['text'].encode(),'complete original failure streams')
 need(failure['STREAMS']['stderr']['text'].endswith('ValueError: closed entire110 source membership\n'),'exact actual closure failure')
 need(diagnostic['status']=='PASS_COMPLETE_READONLY_DIRECTORY_DIAGNOSIS'and diagnostic['files_modified']is False and diagnostic['outputs_absent']=={k:True for k in('actual_output','audit','proposal_output','stage','staging')},'actual read-only diagnosis and every output absent')
 dirs=diagnostic['directories'];need(len(dirs)==6 and {d['root']for d in dirs}==set(oldq['closed_directories']),'all six complete original directories')
 mismatched=[]
 for d in dirs:
  expected=oldq['closed_directories'][d['root']];need(d['expected_count']==len(expected)and d['actual_count']==len(d['members'])and len(set(d['members']))==len(d['members']),'whole actual inventory counters')
  need(d['missing']==sorted(set(expected)-set(d['members']))==[]and sorted(e['name']for e in d['extra'])==sorted(set(d['members'])-set(expected)),'exact complete set difference without missing input')
  if d['extra']:mismatched.append(d)
  else:need(d['members']==expected,'all five other directories unchanged')
 need(len(mismatched)==1,'exactly one changed input inventory');d=mismatched[0];root=d['root']
 need(root.endswith('/r54-matching-inspection-source-retry-inputs-v2')and d['actual_count']==21 and d['expected_count']==11 and len(d['extra'])==10,'exact actual ten lock artifacts')
 locks=[]
 for e in d['extra']:
  need(e['name'].startswith('.hepta-lock-')and len(e['name'])==36 and e['bytes']==0 and e['sha256']==pin(b'')['sha256']and e['version']['st_size']==0,'one exact whole-empty lock from actual diagnostic')
  locks.append(dict(path=root+'/'+e['name'],bytes=0,sha256=e['sha256']))
 q=copy.deepcopy(oldq);q['closed_directories'][root]=d['members'];q['fixed_inputs']=sorted(oldq['fixed_inputs']+locks,key=lambda x:x['path']);q['fixed_input_count']=362
 need(len({e['path']for e in q['fixed_inputs']})==362 and sum(e['bytes']for e in q['fixed_inputs'])==q['fixed_input_bytes']==77278922,'all352 originals plus ten complete zero-byte inputs')
 changed=sorted(k for k in set(q)|set(oldq)if q.get(k)!=oldq.get(k));need(changed==['closed_directories','fixed_input_count','fixed_inputs'],'only exact inventory and fixed whole input declarations change')
 qraw=enc(q);new_packet=enc(dict(request=q));new_code=before_code;steps=[]
 for name,value in [('INSTALL_SPEC_PIN',pin(qraw)),('INSTALL_PACKET_PIN',pin(new_packet))]:
  a=next(l for l in new_code.decode().splitlines()if l.startswith(name+'=')).encode();b=(name+'='+repr(value)).encode();at=new_code.index(a);p=pin(new_code);new_code=new_code[:at]+b+new_code[at+len(a):];steps.append(dict(ordinal=len(steps)+1,offset=at,before_utf8=a.decode(),after_utf8=b.decode(),input=p,output=pin(new_code)))
 def defs(b):return{n.name:b''.join(b.splitlines(keepends=True)[n.lineno-1:n.end_lineno])for n in ast.parse(b).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 need(defs(new_code)==defs(before_code),'every full production function and class byte-identical')
 ast.parse(new_code);compile(new_code,'<SOURCE27-exact-ten-lock-retry>','exec')
 inv=whole_inverse(before_code,new_code,steps,'r54.source27.ten-lock-two-literal-whole-source-inverse.v3')
 cumulative=json.loads(read(OLD/'CUMULATIVE_ORIGINAL_WHOLE_SOURCE_INVERSE.json'));need(cumulative['after']['whole_utf8'].encode()==before_code,'whole cumulative predecessor')
 cumulative['after']=inv['after'];cumulative['edits']+= [{**e,'ordinal':25+i+1}for i,e in enumerate(steps)];cumulative['schema']='r54.source27.ten-lock-cumulative-whole-source-inverse.v3';need(len(cumulative['edits'])==27,'complete27 cumulative steps')
 launch=copy.deepcopy(old_launch);launch['args'][-1]=new_code.decode();launch['stdin']=new_packet.decode();launch['idempotency_key']='r54-matching-inspection-source27-retry-v3-exact-ten-locks';launch_raw=enc(launch)
 need({k:v for k,v in launch.items()if k not in('args','stdin','idempotency_key')}=={k:v for k,v in old_launch.items()if k not in('args','stdin','idempotency_key')},'every original H resource and execution field unchanged')
 for n,b in [('MATERIALIZE_SOURCE27_RETRY.v3.py',new_code),('SOURCE_INSTALL_REQUEST.json',qraw),('SOURCE_INSTALL_PACKET.json',new_packet),('SOURCE_INSTALL_EXECUTION_ARGS.json',launch_raw),('SOURCE_EXECUTION_ARGS.json',read(OLD/'SOURCE_EXECUTION_ARGS.json')),('SOURCE_INSTALL_WHOLE_SOURCE_INVERSE.json',enc(inv)),('CUMULATIVE_ORIGINAL_WHOLE_SOURCE_INVERSE.json',enc(cumulative)),('EXACT_TEN_LOCK_ROWS.json',enc(locks)),('EMPTY_LOCK_INPUT.bin',b'')]:write(n,b)
 mi=dict(schema='r54.source27.ten-lock-request-whole-inverse.v3',before=dict(**pin(before_q),whole_utf8=before_q.decode()),after=dict(**pin(qraw),whole_utf8=qraw.decode()),changed_top_level_fields=changed,all_original352_rows_preserved=True,all_original27_controls_preserved=True,all_original_resources_preserved=True)
 write('SOURCE_INSTALL_REQUEST_WHOLE_METADATA_INVERSE.json',enc(mi))
 li=enc(dict(schema='r54.source27.ten-lock-launch-whole-inverse.v3',before=dict(**pin(old_launch_raw),whole_utf8=old_launch_raw.decode()),after=dict(**pin(launch_raw),whole_utf8=launch_raw.decode()),changed_fields=['args','stdin','idempotency_key']));z=zlib.compress(li,9);write('SOURCE_INSTALL_LAUNCH_WHOLE_INVERSE.zlib_base64.json',enc(dict(decoded=pin(li),compressed=pin(z),data_base64=base64.b64encode(z).decode())))
 local=json.loads(read(OLD/'SOURCE_INSTALL_LOCAL_INPUT_MAP.json'));local.update({e['path']:str(OUT/'EMPTY_LOCK_INPUT.bin')for e in locks});write('SOURCE_INSTALL_LOCAL_INPUT_MAP.json',enc(local))
 proof=dict(schema='r54.source27.exact-actual-lock-inventory-repair.v3',status='PREPARED_SAME_SOURCE27_AND_RESOURCES_NO_H_EXECUTION',original_failed_job=job,original_failed_controller=pin(before_code),actual_diagnostic=dict(git_blob_sha='57456ebf1c828f8b72f0270348a64a12fef0ff38',**pin(raw)),actual_diagnostic_original_utf8=raw.decode(),actual_failure_original_Git={'START':'94156bffb69a11c5e1a8bce7b0a0f755837bdedc','STATUS':'aa54d41fe97679ab7cc41f0d871f3cc48a2119b2','STREAMS':'5073880bad279ce103c6245d7e473d532e7ba8e1'},whole_added_lock_rows=locks,original352_inputs_preserved=True,closed_inventory_before=oldq['closed_directories'][root],closed_inventory_after=q['closed_directories'][root],other_five_directories_unchanged=True,original27_stage_pins=q['output_pins'],original_resource=q['resource'],original_SOURCE_resource=q['SOURCE_resource'],original_outer_resource=q['outer_resource'],fixed_inputs=362,fixed_input_bytes=77278922,derivation_reads=370,runtime_reads=732,original_function_class_bodies_unchanged=sorted(defs(new_code)),no_glob_exclusion=True,no_delete_or_overwrite=True,source_outer_unchanged=pin(read(OLD/'SOURCE_EXECUTION_ARGS.json')),H_executed=False,SOURCE_executed=False,model_executed=False,native_executed=False,full_SOURCE_admission=None)
 write('INVENTORY_REPAIR_PROOF.json',enc(proof))
 print(json.dumps(dict(controller=pin(new_code),packet=pin(new_packet),launch=pin(launch_raw),fixed_inputs=362,input_bytes=77278922,derivation_reads=370,runtime_reads=732,direct_inverse_steps=2,cumulative_inverse_steps=27),sort_keys=True))
if __name__=='__main__':main()
