"""Run the two added validators on whole original receipts and stage bytes."""
import copy,hashlib,json,os,types
from pathlib import Path
R=Path(__file__).parent;O=R/'originals';P=R/'prepared-v2'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def mod(n,b):
 m=types.ModuleType(n);exec(compile(b,'<'+n+'>','exec'),m.__dict__);return m
M=mod('_recovered_installer',(P/'MATERIALIZE_SOURCE27.recovered_v3.py').read_bytes());q=json.loads((P/'SOURCE_INSTALL_REQUEST.json').read_bytes())
preload=json.loads(json.loads((O/'PRELOAD_EXECUTION_ARGS.actual_payload.json').read_bytes())['stdin'])
table={e['row']['path']:e['utf8'].encode()for e in preload['files']}
for n,e in q['latest_attempt']['controls'].items():table[e['path']]=(R/'original-stage-v2'/n).read_bytes()
for role,n in [('report','LATEST_REPORT.json'),('handoff','LATEST_HANDOFF.json')]:table[q['latest_attempt']['files'][role]['path']]=(O/n).read_bytes()
for role,n in [('actual','ACTUAL.json'),('wait4','WAIT4.json'),('stdout','stdout.log'),('stderr','stderr.log')]:table[q['latest_attempt']['query_child'][role]['path']]=(O/('QUERY_CHILD_'+n)).read_bytes()
table[q['actual_preload']['report']['path']]=(O/'ACTUAL_PRELOAD_V3_REPORT.json').read_bytes()
table[q['actual_preload']['request']['path']]=json.loads((O/'PRELOAD_EXECUTION_ARGS.actual_payload.json').read_bytes())['stdin'].encode()
by_path={e['path']:e for e in q['fixed_inputs']}
need(len(table)==49 and all(pin(b)=={k:by_path[p][k]for k in('bytes','sha256')}for p,b in table.items()),'all49 actual immutable input bytes')
guard=Path('/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1/ORIGINAL_NO_EFFECTS.py').read_bytes()
need(pin(guard)==dict(bytes=2346,sha256='54d6a17ddb6eb8eecb42214a22210879580892cd471206210059ac0ecd998ca9'),'complete original guard')
G=mod('_NoEffects',guard)
with G.NoEffects()as g:
 latest=M.install_validate_latest_failure(q,table);pre=M.install_validate_actual_preload(q,table)
need(not g.events and not g.stdout.getvalue()and not g.stderr.getvalue(),'two true original validators without effects')
negative=[]
def reject(name,role,change,fn):
 t=dict(table);d=json.loads(t[role['path']]);change(d);t[role['path']]=enc(d)
 with G.NoEffects()as g:
  try:fn(q,t)
  except (ValueError,AssertionError,TypeError,KeyError)as e:message=str(e)
  else:raise AssertionError('accepted '+name)
 need(not g.events and not g.stdout.getvalue()and not g.stderr.getvalue(),'semantic rejection without effects')
 negative.append(dict(name=name,rejected=True,error=message))
lf=q['latest_attempt']['files'];child=q['latest_attempt']['query_child'];preload=q['actual_preload']
for name,r,c in[
 ('latest_false_PASS',lf['report'],lambda d:d.__setitem__('status','PASS')),
 ('latest_missing_physical_phase',lf['report'],lambda d:d['phases'].pop(6)),
 ('latest_false_qualification',lf['report'],lambda d:d.__setitem__('full_SOURCE_admission','PASS')),
 ('latest_rounded_integer',lf['start_raw'],lambda d:d['job'].__setitem__('request_fingerprint',8106866740047389000)),
 ('latest_timeout',lf['status_raw'],lambda d:d.__setitem__('timed_out',True)),
 ('latest_partial_stream',lf['streams_raw'],lambda d:d['stdout'].__setitem__('eof',False)),
 ('latest_child_other_error',child['actual'],lambda d:d['error'].__setitem__('message','other')),
 ('latest_child_OOM',child['wait4'],lambda d:d['memory_at_collection']['events'].__setitem__('oom',1)),
]:reject(name,r,c,M.install_validate_latest_failure)
for name,r,c in[
 ('preload_false_PASS',preload['report'],lambda d:d.__setitem__('status','FAIL')),
 ('preload_missing_member',preload['report'],lambda d:d['closed_names'].pop()),
 ('preload_changed_budget',preload['report'],lambda d:d['materialization_resource'].__setitem__('cpu_seconds',16)),
 ('preload_altered_raw_input',preload['request'],lambda d:d['files'][-1].__setitem__('utf8',d['files'][-1]['utf8']+'\n')),
]:reject(name,r,c,M.install_validate_actual_preload)
need(len(negative)==12,'all twelve new refusal controls')
result=enc(dict(status='PASS_WHOLE49_INPUTS_BOTH_VALIDATORS_AND12_REFUSALS',candidate=pin((P/'MATERIALIZE_SOURCE27.recovered_v3.py').read_bytes()),whole_inputs=[by_path[p]for p in sorted(table)],latest_failure=latest,actual_preload=pre,negative_controls=negative,full440_derivation_executed=False,H_executed=False,SOURCE_executed=False,production_install_executed=False,full_SOURCE_admission=None))
p=P/'LOCAL_REAL_VALIDATORS_CHECK.json'
with p.open('xb')as f:f.write(result);f.flush();os.fsync(f.fileno())
need(p.read_bytes()==result,'whole final local result');print(json.dumps(dict(path=str(p),**pin(result),positive_validators=2,negative_controls=12),sort_keys=True))
