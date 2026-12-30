"""Exact minimal source/data adaptation of the original Query materializer."""
import ast,copy,hashlib,json,pathlib,types
HERE=pathlib.Path(__file__).parent;P=HERE/'prepared'
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
PREFIX=H+'/r54-matching-inspection-query-source-v1'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(r):return {k:r[k]for k in('bytes','sha256')}
def record(b):return dict(**pin(b),whole_utf8=b.decode())
def write(n,b):
 p=P/n
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'whole local output readback');return pin(b)
def module(raw,path):
 ast.parse(raw);m=types.ModuleType('_original_mat');m.__file__=str(path);exec(compile(raw,str(path),'exec'),m.__dict__);return m
def leaf_inverse(before,after):
 a,b=json.loads(before),json.loads(after);changes=[]
 def walk(x,y,path):
  if type(x)is dict and type(y)is dict and set(x)==set(y):
   for k in sorted(x):walk(x[k],y[k],path+[k])
  elif type(x)is list and type(y)is list and len(x)==len(y):
   for i,(l,r)in enumerate(zip(x,y)):walk(l,r,path+[i])
  elif x!=y:changes.append(dict(path=path,before=x,after=y))
 walk(a,b,[])
 def apply(v,steps,back=False):
  v=copy.deepcopy(v)
  for s in steps:
   p=v
   for k in s['path'][:-1]:p=p[k]
   key=s['path'][-1];x,y=(s['after'],s['before'])if back else(s['before'],s['after'])
   need(p[key]==x,'exact metadata leaf');p[key]=copy.deepcopy(y)
  return v
 need(enc(a)==before and enc(b)==after,'canonical exact complete metadata bytes')
 need(enc(apply(a,changes))==after and enc(apply(b,list(reversed(changes)),True))==before,'full metadata forward reverse')
 return dict(schema='r54.matching-inspection.query-metadata-whole-inverse.v1',before=record(before),after=record(after),changes=changes,whole_forward_inverse_equal=True)
def main():
 old=(HERE/'inputs/ORIGINAL_materializer.py').read_bytes();current=old;edits=[]
 c=json.loads((P/'PRODUCER_CONTRACT.json').read_bytes());invT=json.loads((P/'MATCHING_TASK_WHOLE_INVERSE.json').read_bytes())
 def edit(a,b,label):
  nonlocal current
  if type(a)is str:a=a.encode()
  if type(b)is str:b=b.encode()
  need(current.count(a)==1 and a!=b,'unique materializer edit '+label)
  at=current.index(a);prev=pin(current);current=current[:at]+b+current[at+len(a):]
  edits.append(dict(label=label,offset=at,before=a.decode(),after=b.decode(),whole_before=prev,whole_after=pin(current)))
 edit('sum(f["bytes"]for f in asset["files"])==575611','sum(f["bytes"]for f in asset["files"])=='+str(c['asset_total_bytes']),'exact current22 asset byte total')
 edit('("WHOLE_INTEGRATION_INVERSE.json",18)','("WHOLE_INTEGRATION_INVERSE.json",24)','all24 cumulative integration edits')
 edit('("WHOLE_TASK_INVERSE.json",6)','("WHOLE_TASK_INVERSE.json",10)','all10 cumulative task edits')
 edit('packet["stage_name"]=="r54-c8fd-source-v5"and packet["unit"]==I.K["unit"]=="heptatorch-r47-c188-r54-c8fd-source-v5-followupv2.service"',
  'packet["stage_name"]=='+repr(c['stage_name'])+'and packet["unit"]==I.K["unit"]=='+repr(c['unit']),'new exact stage and original followupv2 rule')
 old_gate=' need(old_tail==values[prefix+"PAGE_CURSOR_QUERY_GROUP_TASK.py"][values[prefix+"PAGE_CURSOR_QUERY_GROUP_TASK.py"].index(b"class QueryGroupTask:"):],"entire actual fork/wait4/collection class unchanged except unit")'
 before,after=(invT['edits'][-1][k].encode()for k in('before','after'))
 replacement=(' old_map_guard='+repr(before)+'\n new_map_guard='+repr(after)+'\n'
  +' need(old_tail.count(old_map_guard)==1,"one original collection map guard")\n'
  +' old_tail=old_tail.replace(old_map_guard,new_map_guard,1)\n'
  +' need(old_tail==values[prefix+"PAGE_CURSOR_QUERY_GROUP_TASK.py"][values[prefix+"PAGE_CURSOR_QUERY_GROUP_TASK.py"].index(b"class QueryGroupTask:"):],"entire fork/wait4/collection class unchanged except exact unit and map guard")\n'
  +' need(T.MATCHING_SOURCE_LINEAGE==I.MATCHING_SOURCE_LINEAGE,"whole producer/collector matching lineage identity")')
 edit(old_gate,replacement,'preserve complete fork/wait/collection class with only explicit map relation')
 edit('asset_count=22,complete_decoded_bytes=575611','asset_count=22,complete_decoded_bytes='+str(c['asset_total_bytes']),'exact actual binding22 byte total')
 expected=pin((P/'QUERY_ASSET_UNIT_BINDING.json').read_bytes())
 edit(' manifest_row=put(out/"QUERY_ASSET_BINDING.json",enc(manifest))',
  ' need(pin(enc(manifest))=='+repr(expected)+',"entire expected current Query binding")\n manifest_row=put(out/"QUERY_ASSET_UNIT_BINDING.json",enc(manifest))',
  'write only the fully matched new binding at its explicit contract path')
 M=module(current,H+'/r54-matching-inspection-query-source-v1.MATERIALIZE.py')
 direct=dict(schema='r54.matching-inspection.query-materializer-whole-inverse.v1',before=record(old),after=record(current),edits=edits)
 M.full_inverse(direct)
 prior=json.loads((HERE/'inputs/ORIGINAL_materializer_inverse.json').read_bytes());M.full_inverse(prior)
 need(prior['after']['whole_utf8'].encode()==old,'whole previous materializer endpoint')
 cumulative=copy.deepcopy(prior);cumulative['after']=record(current);cumulative['edits'].extend(edits);M.full_inverse(cumulative)
 for n in ('WHOLE_INTEGRATION_INVERSE.json','WHOLE_TASK_INVERSE.json','WHOLE_MODEL_INVERSE.json'):M.full_inverse(json.loads((P/n).read_bytes()))
 need(len(edits)==7,'exact7 materializer adaptations')
 write('MATERIALIZE.py',current);write('MATERIALIZER_DIRECT_INVERSE.json',enc(direct));write('MATERIALIZER_WHOLE_INVERSE.json',enc(cumulative))
 old_request=(HERE/'inputs/ORIGINAL_request.json').read_bytes();q=json.loads(old_request)
 q['output']=c['query_root']
 for key,name,filename in [('controller','MATERIALIZE.py','MATERIALIZE.py'),('asset_bundle','ASSETS.json','QUERY_ASSETS.json'),('ancillary_bundle','ANCILLARY.json','QUERY_ANCILLARY.json')]:
  q[key]=dict(path=PREFIX+'.'+name,**pin((P/filename).read_bytes()))
 qr=enc(q);write('REQUEST.json',qr);write('REQUEST_WHOLE_METADATA_INVERSE.json',enc(leaf_inverse(old_request,qr)))
 old_launch=(HERE/'inputs/ORIGINAL_launch.json').read_bytes();l=json.loads(old_launch)
 l['args'][3]=q['controller']['path'];l['args'][5]=PREFIX+'.REQUEST.json';l['args'][7]=pin(qr)['sha256']
 l['idempotency_key']='r54-matching-inspection-query-source-materialization-v1'
 lr=enc(l);write('LAUNCH.json',lr);write('LAUNCH_WHOLE_METADATA_INVERSE.json',enc(leaf_inverse(old_launch,lr)))
 for label,old_path,new_path in [('PACKET',BASE/'original-stage/PAGE_CURSOR_QUERY_INPUTS.json',P/'PAGE_CURSOR_QUERY_INPUTS.json'),
  ('BINDING',BASE/'original-stage/QUERY_ASSET_UNIT_BINDING.json',P/'QUERY_ASSET_UNIT_BINDING.json')]:
  write(label+'_WHOLE_METADATA_INVERSE.json',enc(leaf_inverse(old_path.read_bytes(),new_path.read_bytes())))
 write('MATERIALIZER_STATIC_CHECK.json',enc(dict(status='PASS_PURE_MATERIALIZER_INVERSES_AND_CLASS_RELATION',
  original=pin(old),current=pin(current),direct_edits=7,cumulative_edits=len(cumulative['edits']),
  complete_three_control_inverses_unique_replay=True,original_helpers_unchanged=True,
  resource=q['resource'],outer_timeout=l['timeout_seconds'],outer_memory=l['memory_max_bytes'],
  materializer_executed=False,H_process_started=False,SOURCE_executed=False,model_executed=False,native_executed=False)))
 print(json.dumps(dict(controller=pin(current),request=pin(qr),launch=pin(lr),inverse_steps=len(cumulative['edits']),H_executed=False),sort_keys=True))
BASE=pathlib.Path('/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1/integration')
if __name__=='__main__':main()
