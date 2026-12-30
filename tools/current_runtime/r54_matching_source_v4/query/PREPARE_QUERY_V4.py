"""Derive Query v4 by exact unit/path propagation from actual complete v3 controls."""
import ast,base64,copy,hashlib,json,pathlib,zlib
P=pathlib.Path(__file__).absolute().parent
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
OLD_ROOT=H+'/r54-matching-inspection-query-source-controls-v3'
NEW_ROOT=H+'/r54-matching-inspection-query-source-controls-v4'
OLD_NAME='r54-matching-inspection-source-v3'
NEW_NAME='r54-matching-inspection-source-v4'
OLD_UNIT='heptatorch-r47-c188-'+OLD_NAME+'-followupv2.service'
NEW_UNIT='heptatorch-r47-c188-'+NEW_NAME+'-followupv2.service'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in('bytes','sha256')}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode()
def write(n,b):
 p=P/'prepared'/n;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b,'immutable local output '+n)
 else:
  with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'whole local output');return dict(path=str(p),**pin(b))
def change(raw,a,z,label):
 a=a.encode()if isinstance(a,str)else a;z=z.encode()if isinstance(z,str)else z
 need(raw.count(a)==1,'one complete source preimage '+label);at=raw.index(a);after=raw.replace(a,z,1)
 need(after.count(z)==1 and after.replace(z,a,1)==raw,'entire source reverse '+label)
 return after,dict(label=label,offset=at,before=a.decode(),after=z.decode(),whole_before=pin(raw),whole_after=pin(after))
def inverse(v):
 a,b=v['before']['whole_utf8'].encode(),v['after']['whole_utf8'].encode();need(pin(a)==ident(v['before'])and pin(b)==ident(v['after']),'whole endpoints');x=a
 for e in v['edits']:
  old=e.get('before',e.get('before_utf8')).encode();new=e.get('after',e.get('after_utf8')).encode();need(pin(x)==e['whole_before']and x.count(old)==1 and x.index(old)==e['offset'],'complete edit before');x=x.replace(old,new,1);need(pin(x)==e['whole_after'],'complete edit after')
 need(x==b,'complete forward')
 for e in reversed(v['edits']):
  old=e.get('before',e.get('before_utf8')).encode();new=e.get('after',e.get('after_utf8')).encode();need(pin(x)==e['whole_after']and x.count(new)==1,'complete reverse before');x=x.replace(new,old,1);need(pin(x)==e['whole_before'],'complete reverse after')
 need(x==a,'complete inverse');return a,b
def meta(n,a,b):return dict(schema='r54.matching.query-v3-v4.whole-metadata-inverse.v1',name=n,before=dict(pin(a),whole_utf8=a.decode()),after=dict(pin(b),whole_utf8=b.decode()),whole_original_bytes_retained=True)
def defs(b):return {n.name:ast.get_source_segment(b.decode(),n)for n in ast.parse(b).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def main():
 expected={'REQUEST.json':dict(bytes=1217,sha256='63416eff69f1547f30a610eff631af97e60a77f98589d79ddf3a4ab0ad6ed765'),'MATERIALIZE.py':dict(bytes=14130,sha256='3b244f67aec13e8bf98e572bfe7090cef937d11d4044cdc10b5ca34843f8d5eb'),'QUERY_ASSETS.json':dict(bytes=654596,sha256='6b5f07191af1c9342ff5181a8f0159b8b6343a8b31a418079d3306a1047826ca'),'QUERY_ANCILLARY.json':dict(bytes=503169,sha256='b23ca71e26bce22e2ea80bcea6c3b6b1a1652bcdfdf64f19722311d8c2eb02e2')}
 original={n:(P/'original-v3'/n).read_bytes()for n in expected}
 for n,b in original.items():need(pin(b)==expected[n],'complete actual v3 input '+n)
 preload=pathlib.Path('/workspace/scratch/d5c0a953b5f8/source-recovery-v3/originals/PRELOAD_EXECUTION_ARGS.actual_payload.json').read_bytes()
 need(pin(preload)==dict(bytes=978281,sha256='53d21c89fd0aafa4b886cf3130df1d2291c1c982ae27cd5d1bc9b0515f3aba40'),'whole actual v3 SOURCE preload')
 q=json.loads(json.loads(preload)['stdin']);parts={r['row']['path']:r['utf8'].encode()for r in q['files']};b64=b''.join(parts[r['path']]for r in q['bundle']['parts']);need(pin(b64)==q['bundle']['base64'],'whole eight part bundle');packed=base64.b64decode(b64,validate=True);need(pin(packed)==q['bundle']['compressed'],'whole compressed bundle');raw=zlib.decompress(packed);need(pin(raw)==q['bundle']['decoded'],'whole decoded bundle');bundle=json.loads(raw)
 stage=bundle['stage'];contract_raw=bundle['query_contract'].encode();contract3=json.loads(contract_raw)
 need(pin(contract_raw)==dict(bytes=89649,sha256='657d4881440b1b3176a774b9d7ed10bd05fd202806258768d025034321424064'),'complete v3 producer contract')
 asset=json.loads(original['QUERY_ASSETS.json']);extra=json.loads(original['QUERY_ANCILLARY.json']);values={}
 for r in asset['files']+extra['files']:
  b=r['utf8'].encode()if r['encoding']=='utf-8'else base64.b64decode(r['data_base64'],validate=True);need(pin(b)==ident(r),'whole original payload '+r['name']);values[r['name']]=b
 need(len(asset['files'])==22 and len(extra['files'])==5 and len(values)==27 and sum(r['bytes']for r in asset['files'])==592130,'complete actual v3 populations')
 prior=copy.deepcopy(values);prefix='query-page-cursor-v1/';direct={}
 for n,invname,count in [('PAGE_CURSOR_QUERY_INTEGRATION.py','WHOLE_INTEGRATION_INVERSE.json',28),('PAGE_CURSOR_QUERY_GROUP_TASK.py','WHOLE_TASK_INVERSE.json',12)]:
  old=values[prefix+n];need(old==stage[n].encode(),'whole v3 stage equals actual Query input');after,e=change(old,OLD_UNIT,NEW_UNIT,'only fresh SOURCE v4 unit')
  direct[n]=dict(schema='r54.matching.query-v3-v4.whole-code-inverse.v1',before=dict(pin(old),whole_utf8=old.decode()),after=dict(pin(after),whole_utf8=after.decode()),edits=[e]);inverse(direct[n])
  v=json.loads(values[invname]);need(len(v['edits'])==count and inverse(v)[1]==old,'complete actual cumulative inverse');v['edits'].append(e);v['after']=dict(pin(after),whole_utf8=after.decode());inverse(v);values[invname]=enc(v);values[prefix+n]=after
  if n=='PAGE_CURSOR_QUERY_INTEGRATION.py':need(defs(old)==defs(after),'all complete Query functions unchanged')
  else:need(old.replace(OLD_UNIT.encode(),NEW_UNIT.encode(),1)==after,'entire child only unit changes')
  write('V3_V4_'+invname,enc(direct[n]))
 need(inverse(json.loads(values['WHOLE_MODEL_INVERSE.json']))[1]==values[prefix+'inputs/PAGE_CURSOR_WHOLE_SSA_CONTROL.py'],'whole unchanged original model inverse')
 def rename(b):return b.replace(OLD_ROOT.encode(),NEW_ROOT.encode()).replace(OLD_NAME.encode(),NEW_NAME.encode())
 packet3=stage['PAGE_CURSOR_QUERY_INPUTS.json'].encode();binding3=stage['QUERY_ASSET_UNIT_BINDING.json'].encode()
 need(packet3==values['PAGE_CURSOR_QUERY_INPUTS.json']and pin(packet3)==ident(contract3['query_inputs'])and pin(binding3)==ident(contract3['query_asset_manifest']),'whole successful v3 packet and binding')
 packet=json.loads(rename(packet3));packet['page_inputs']['integration'].update(pin(values[prefix+'PAGE_CURSOR_QUERY_INTEGRATION.py']));values['PAGE_CURSOR_QUERY_INPUTS.json']=enc(packet)
 for doc in(asset,extra):
  doc['output']=NEW_ROOT
  for r in doc['files']:
   b=values[r['name']];r.update(path=NEW_ROOT+'/'+r['name'],**pin(b))
   if r['encoding']=='utf-8':r['utf8']=b.decode()
   else:r['data_base64']=base64.b64encode(b).decode()
 rowmap={NEW_ROOT+'/'+n:dict(path=NEW_ROOT+'/'+n,**pin(b))for n,b in values.items()}
 def rebind(v):
  if isinstance(v,dict):
   if {'path','bytes','sha256'}<=set(v)and v['path']in rowmap:v.update(ident(rowmap[v['path']]))
   for x in v.values():rebind(x)
  elif isinstance(v,list):
   for x in v:rebind(x)
 binding=json.loads(rename(binding3));rebind(binding);bindingraw=enc(binding);values['QUERY_ASSET_UNIT_BINDING.json']=bindingraw;rowmap[NEW_ROOT+'/QUERY_ASSET_UNIT_BINDING.json']=dict(path=NEW_ROOT+'/QUERY_ASSET_UNIT_BINDING.json',**pin(bindingraw))
 contract=json.loads(rename(contract_raw));rebind(contract);contract['all26_total_bytes']=sum(x['bytes']for x in contract['all26_control_rows'])
 need(len(contract['all26_control_rows'])==26 and contract['asset_total_bytes']==592130 and contract['endpoint_read_rows']==contract3['endpoint_read_rows']and contract['endpoint_metadata_rows']==contract3['endpoint_metadata_rows'],'complete unchanged231/11 endpoint inputs')
 need(contract['matching_source_lineage']==contract3['matching_source_lineage']and contract['current_endpoint']==contract3['current_endpoint'],'whole unchanged current110 lineage')
 mat=original['MATERIALIZE.py'];medits=[]
 for a,z,label in [('("WHOLE_INTEGRATION_INVERSE.json",28)','("WHOLE_INTEGRATION_INVERSE.json",29)','complete29 integration inverse'),('("WHOLE_TASK_INVERSE.json",12)','("WHOLE_TASK_INVERSE.json",13)','complete13 task inverse')]:mat,e=change(mat,a,z,label);medits.append(e)
 line=next(x for x in mat.splitlines(keepends=True)if b'need(packet["stage_name"]'in x);mat,e=change(mat,line,line.replace(OLD_NAME.encode(),NEW_NAME.encode()),'exact fresh source stage and unit');medits.append(e)
 oldbind=repr(pin(binding3));mat,e=change(mat,oldbind,repr(pin(bindingraw)),'entire expected new Query binding');medits.append(e)
 mi=dict(schema='r54.matching.query-materializer-v3-v4.whole-source-inverse.v1',before=dict(pin(original['MATERIALIZE.py']),whole_utf8=original['MATERIALIZE.py'].decode()),after=dict(pin(mat),whole_utf8=mat.decode()),edits=medits);inverse(mi)
 need(all(defs(original['MATERIALIZE.py'])[n]==defs(mat)[n]for n in defs(mat)if n!='main'),'every complete installer helper unchanged')
 for n,b in values.items():
  if n.endswith('.py'):ast.parse(b,n);compile(b,n,'exec')
 bootstrap=H+'/r54-matching-inspection-query-source-v4.';req=json.loads(original['REQUEST.json']);bootstrap_bytes={'MATERIALIZE.py':mat,'QUERY_ASSETS.json':enc(asset),'QUERY_ANCILLARY.json':enc(extra)}
 for key,n,suffix in [('controller','MATERIALIZE.py','MATERIALIZE.py'),('asset_bundle','QUERY_ASSETS.json','ASSETS.json'),('ancillary_bundle','QUERY_ANCILLARY.json','ANCILLARY.json')]:req[key]=dict(path=bootstrap+suffix,**pin(bootstrap_bytes[n]))
 req['output']=NEW_ROOT;request=enc(req);bootstrap_bytes['REQUEST.json']=request
 launch=dict(host='ai395',executable='/usr/bin/python3',args=['-I','-S','-B',req['controller']['path'],'--request',bootstrap+'REQUEST.json','--request-sha256',pin(request)['sha256']],cwd=H,timeout_seconds=35,memory_max_bytes=536870912,nice=19,idempotency_key='r54-matching-inspection-query-source-materialization-v4')
 need(req['resource']==dict(cpu_seconds=15,memory_max_bytes=536870912,timeout_seconds=30)and contract['resource']==dict(timeout_seconds=180,memory_max_bytes=2147483648),'unchanged original materialization and SOURCE budgets')
 for n,b in values.items():write(n,b)
 for n,b in bootstrap_bytes.items():write(n,b)
 write('PRODUCER_CONTRACT.json',enc(contract));write('LAUNCH.json',enc(launch));write('MATERIALIZER_V3_V4_WHOLE_INVERSE.json',enc(mi))
 for n,a,b in [('PAGE_CURSOR_QUERY_INPUTS.json',packet3,values['PAGE_CURSOR_QUERY_INPUTS.json']),('QUERY_ASSET_UNIT_BINDING.json',binding3,bindingraw),('PRODUCER_CONTRACT.json',contract_raw,enc(contract)),('REQUEST.json',original['REQUEST.json'],request),('QUERY_ASSETS.json',original['QUERY_ASSETS.json'],enc(asset)),('QUERY_ANCILLARY.json',original['QUERY_ANCILLARY.json'],enc(extra))]:write(n+'.V3_V4_WHOLE_INVERSE.json',enc(meta(n,a,b)))
 dest={'MATERIALIZE.py':req['controller']['path'],'QUERY_ASSETS.json':req['asset_bundle']['path'],'QUERY_ANCILLARY.json':req['ancillary_bundle']['path'],'REQUEST.json':bootstrap+'REQUEST.json'}
 delivery=dict(schema='r54.matching-inspection.query-complete-materialization-delivery.v1',create_only=True,H_created=False,launch=launch,files=[dict(name=n,path=dest[n],**pin(b),whole_utf8=b.decode())for n,b in bootstrap_bytes.items()]);write('EXACT_MATERIALIZATION_DELIVERY.json',enc(delivery))
 proof=dict(schema='r54.matching.query-v4.complete-preparation.v1',status='PREPARED_ONLY',actual_v3_inputs=expected,all27_original_payloads_verified=True,current_integration_unit_only=True,current_task_unit_only=True,all_complete_Query_functions_unchanged=True,current22_bytes=592130,complete26_bytes=contract['all26_total_bytes'],endpoint_fixed_reads=231,endpoint_metadata=11,cumulative_edits=dict(integration=29,task=13,model=3),input_preload=pin(preload),source_resource=contract['resource'],materialization_resource=req['resource'],H_executed=False,model_executed=False,full_SOURCE_admission=None)
 print(json.dumps(write('PREPARATION.json',enc(proof)),sort_keys=True))
if __name__=='__main__':main()
