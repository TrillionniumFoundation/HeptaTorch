#!/usr/bin/env python3
"""Freeze one distinct lawful nonleaf-view seed plan and unchanged reference limits."""
import ast,copy,hashlib,json,os,time,resource,signal
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
D=B/'precision/f32-nonleaf-seed-cast-v1'
O=B/'precision/f32-leaf-seed-cast-v1'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'exclusive full output');f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'full readback')
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
 start=time.process_time();wall=time.monotonic()
 oldraw=(O/'PLAN_LEAF_SEED12.v1.json').read_bytes();need(pin(oldraw)=={'bytes':30718,'sha256':'439a97ad629aa107a442ef55fedfca743e19572f8eaaf621f48cfecaef8c273e','git_blob_sha':'bdade4f3c340dcc6e1aa780cb3205412fca9b896'},'whole frozen original literal inputs')
 old=json.loads(oldraw);new=copy.deepcopy(old)
 new['schema']='heptatorch.f32-rankn-nonleaf-seed-cast.plan12.v1'
 new['new_scope']='F32 rank5..64 as_strided views of a differentiable F32 leaf base; explicit same-shape F32/F64 seeds; two backward accumulations, optional retained view gradient, and gradient clearing'
 edits=[]
 for c in new['cases']:
  oldcase=copy.deepcopy(c);c['construction']='as_strided_of_leaf';c['operation']='nonleaf_view_backward'
  c['label']='nonleaf view: '+c['label'].replace('leaf','view')
  c['retain_view_grad']=c['case'] in(2,4,6,7,10,11)
  c['backward_retain']=[0,0]if c['case']==0 else[1,0]
  allowed={'construction','operation','label','retain_view_grad','backward_retain'}
  need({k:v for k,v in c.items()if k not in allowed}=={k:v for k,v in oldcase.items()if k not in allowed},'all original literal geometry and bytes unchanged')
  for prefix,width in(('',4),('seed_',4 if c['seed_dtype']==0 else 8)):
   data=bytes.fromhex(c[prefix+'storage_hex']);need(pin(data)==c[prefix+'storage_pin'],'complete exact storage bytes')
   need(data==b''.join(int(w).to_bytes(width,'little')for w in c[prefix+'storage_words']),'exact uint64 numeric words')
  count=1
  for n in c['shape']:count*=n
  need(count<=4096 and 5<=len(c['shape'])<=64,'original finite view domain')
  need(c['stages']==['initial','backward_first','backward_second','gradient_cleared'],'exact4-stage contract')
  edits.append({'case':c['case'],'before':oldcase,'after':c,'only_changed_keys':sorted(k for k in set(oldcase)|set(c)if oldcase.get(k)!=c.get(k))})
 plan=enc(new);put(D/'PLAN_NONLEAF_SEED12.v1.json',plan)
 put(D/'PLAN_COMPLETE_RELATION.json',enc({'schema':'heptatorch.nonleaf-seed.plan-complete-inverse.v1','before':old,'after':new,'cases':edits,'literal_storage_geometry_bit_patterns_unchanged':True,'original_execution_repeated':False}))
 for name,want in [('SUM_COMMON.py',(5118,'262d9fe64d3b5815987c9bd599d1363f89cee555f3e144d19dcf1aabd403e74c')),('PROC_EXIT_PIPE_SUPERVISOR.v3.py',(15445,'26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0'))]:
  raw=(O/name).read_bytes();need((len(raw),pin(raw)['sha256'])==want,'whole original resource/protocol helper');put(D/name,raw)
 for name in('CHECK_REFERENCE_NONLEAF_SEED12.v1.py','RUN_REFERENCE_NONLEAF_SEED12_ONCE.v1.py','SUM_COMMON.py','PROC_EXIT_PIPE_SUPERVISOR.v3.py'):ast.parse((D/name).read_bytes())
 for name,expected in [('WORKER_COMPLETE_RELATION.json','CHECK_REFERENCE_NONLEAF_SEED12.v1.py'),('OUTER_COMPLETE_RELATION.json','RUN_REFERENCE_NONLEAF_SEED12_ONCE.v1.py')]:
  relation=json.loads((D/name).read_bytes());current=relation['before']
  for e in relation['edits']:
   need(current.count(e['before'])==e.get('count',1),'whole forward edit');current=current.replace(e['before'],e['after'])
  need(current==relation['after']and current.encode()==(D/expected).read_bytes(),'exact whole executable control')
  for e in reversed(relation['edits']):
   need(current.count(e['after'])==e.get('count',1),'whole reverse edit');current=current.replace(e['after'],e['before'])
  need(current==relation['before'],'whole original inverse')
 site=B/'owner/fixed-torch215-persistent-v1/site';mp=site.parent/'LOCALIZED_SITE_MANIFEST.json'
 mr=mp.read_bytes();need(pin(mr)=={'bytes':5873188,'sha256':'ec4ab13a3ea05ad885f7889316166e633b16e35b1e267c0caffcd05db7faa0f8','git_blob_sha':'22e005625a652090e1580edda6cd1ff47bb098d1'},'original shared site manifest whole')
 def row(p):return {'path':str(p),'content':pin(p.read_bytes())}
 controlnames=['SUM_COMMON.py','PROC_EXIT_PIPE_SUPERVISOR.v3.py','RUN_REFERENCE_NONLEAF_SEED12_ONCE.v1.py','PLAN_NONLEAF_SEED12.v1.json']
 q={'schema':'heptatorch.f32-rankn-nonleaf-seed-cast.reference-request.v1','kind':'reference','cohort':{'cases':12,'stages':48},
  'limits':{'AS_bytes':2147483648,'CPU_seconds':90,'aggregate_cgroup_enforced':False,'alarm_seconds':120,'nice':19,'outer_seconds':150},
  'control_inputs':[row(D/n)for n in controlnames]+[row(mp)],'worker':row(D/'CHECK_REFERENCE_NONLEAF_SEED12.v1.py'),'plan':row(D/'PLAN_NONLEAF_SEED12.v1.json'),'site':str(site),'site_manifest':row(mp),
  'output':str(D/'reference12-v1/result'),'persistent_report':str(D/'original-reports/reference12-v1/REPORT.json'),'worker_report_path':str(D/'reference12-v1/result/REPORT.json'),
  'expected_worker_status':'PASS_COMPLETE_FIXED_TORCH_NONLEAF_SEED12','ordinary_public_API_only':True,'no_old_identity_replayed':True}
 qr=enc(q);put(D/'REQUEST_REFERENCE12.v1.json',qr)
 need((O/'PLAN_LEAF_SEED12.v1.json').read_bytes()==oldraw and mp.read_bytes()==mr,'original whole inputs unchanged')
 report={'status':'PASS_NEW_PLAN_CONTROLS_REFERENCE_REQUEST_ONLY','no_Torch_or_native_execution':True,'plan':pin(plan),'request':pin(qr),'files':[{**row(p)}for p in sorted(D.iterdir())if p.is_file()],'CPU_seconds':time.process_time()-start,'wall_seconds':time.monotonic()-wall}
 put(D/'PREPARATION_REPORT.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()
