"""Prepare an exact fresh fourteen-file transaction from the executed v4 control."""
import ast,base64,copy,hashlib,importlib.util,json,pathlib,zlib
P=pathlib.Path(__file__).absolute().parent
R=pathlib.Path('/workspace/scratch/d5c0a953b5f8/source-recovery-v4')
spec=importlib.util.spec_from_file_location('stage_v5',P/'PREPARE_SOURCE_STAGE_V5.py');M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
need,pin,enc=M.need,M.pin,M.enc
OLD=M.H+'/r54-matching-inspection-source-retry-inputs-v4';NEW=M.H+'/r54-matching-inspection-source-retry-inputs-v5'
def save(n,b):
 p=P/'preload'/n;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b,'immutable prepared '+n)
 else:
  with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'complete prepared readback');return dict(path=str(p),**pin(b))
def envelope(n,v):
 b=enc(v);packed=zlib.compress(b,9);out=dict(encoding='zlib+base64',decoded=pin(b),compressed=pin(packed),base64=base64.b64encode(packed).decode());need(zlib.decompress(base64.b64decode(out['base64'],validate=True))==b,'whole compressed inverse readback');return save(n,enc(out))
def main():
 old_raw=pathlib.Path('/workspace/scratch/d5c0a953b5f8/source-v4-preparation/source/preload/LAUNCH.json').read_bytes();need(pin(old_raw)==dict(bytes=985801,sha256='5a44833b09bb6a38d92ed6ff5d50452a7ed1e721e2462b8c72efc7adb6fbeddd'),'entire executed predecessor launch')
 old_launch=json.loads(old_raw);old_qraw=old_launch['stdin'].encode();old=json.loads(old_qraw);old_source=old_launch['args'][-1].encode();q=copy.deepcopy(old)
 q['schema']='r54.matching-inspection.source-retry-complete-preload.v5';q['directory']=NEW
 bundle=(P/'COMPLETE_SOURCE27_BUNDLE.json').read_bytes();packed=zlib.compress(bundle,9);data=base64.b64encode(packed)
 pieces=[data[i:i+131072]for i in range(0,len(data),131072)];need(len(pieces)==8,'same complete eight-part population')
 rows=[];files=[]
 for i,b in enumerate(pieces):
  name='BUNDLE.part%02d.base64'%i;row=dict(path=NEW+'/'+name,**pin(b));rows.append(row);files.append(dict(name=name,row=row,utf8=b.decode()))
 originals={v['name']:v for v in old['files']}
 for name,v in originals.items():
  if name.startswith('BUNDLE.'):continue
  v=copy.deepcopy(v);v['row']['path']=NEW+'/'+name;files.append(v)
 need(len(files)==14 and sum(v['name'].startswith('FAILED_')for v in files)==6,'six unchanged complete failure receipts plus eight bundle parts')
 q['files']=sorted(files,key=lambda v:v['name']);q['complete_bytes']=sum(len(v['utf8'].encode())for v in files);q['closed_names']=sorted(v['name']for v in files)
 q['bundle']=dict(parts=rows,base64=pin(data),compressed=pin(packed),decoded=pin(bundle))
 for key in('failed_source_original_MCP_copies','failed_source_v2_original_MCP_copies'):
  for v in q[key].values():v['path']=v['path'].replace(OLD+'/',NEW+'/')
 qraw=enc(q);need(len(qraw)<1048576,'complete original bounded stdin')
 p=M.Patch('PRELOAD_V5.py',old_source);p.assign('PRELOAD_PACKET_PIN',pin(qraw));p.assign('PRELOAD_ROOT',NEW);p.edit('r54.matching-inspection.source-retry-complete-preload.v4','r54.matching-inspection.source-retry-complete-preload.v5','exact fresh input schema');p.edit('r54.matching-inspection.exact-source-preload-materialization.v4','r54.matching-inspection.exact-source-preload-materialization.v5','exact fresh output schema')
 proof=p.proof();a,b=M.defs(old_source),M.defs(p.body);need([n for n in a if a[n]!=b[n]]==['validate_preload','materialize_preload'],'all original transaction functions unchanged except two schema literals')
 for name in('validate_preload','materialize_preload'):need(a[name].replace('preload.v4','preload.v5').replace('materialization.v4','materialization.v5')==b[name],'whole original '+name+' with one schema literal')
 new=copy.deepcopy(old_launch);new['args'][-1]=p.body.decode();new['stdin']=qraw.decode();new['idempotency_key']='r54-matching-inspection-source-complete-preload-v5'
 need({k:v for k,v in old_launch.items()if k not in('args','stdin','idempotency_key')}=={k:v for k,v in new.items()if k not in('args','stdin','idempotency_key')},'original executable/cwd/environment/all resource fields')
 need(new['args'][:-1]==old_launch['args'][:-1]and new['timeout_seconds']==35 and new['memory_max_bytes']==268435456 and new['nice']==19,'exact original isolated arguments and resource')
 before=json.loads(old_qraw);fields=sorted(k for k in set(before)|set(q)if before.get(k)!=q.get(k));need(fields==['bundle','complete_bytes','directory','failed_source_original_MCP_copies','failed_source_v2_original_MCP_copies','files','schema'],'only exact new bundle and namespace fields')
 payloads={'PRELOAD_V5.py':p.body,'REQUEST.json':qraw,'LAUNCH.json':enc(new),'CONTROLLER_WHOLE_INVERSE.json':enc(proof)}
 out={n:save(n,b)for n,b in payloads.items()}
 out['request_inverse']=envelope('REQUEST_WHOLE_INVERSE.zlib_base64.json',dict(schema='r54.matching.source-v4-v5.preload-request-whole-inverse.v1',before=dict(pin(old_qraw),whole_utf8=old_qraw.decode()),after=dict(pin(qraw),whole_utf8=qraw.decode()),changed_top_level_fields=fields,all_six_original_MCP_whole_utf8_equal=True))
 out['launch_inverse']=envelope('LAUNCH_WHOLE_INVERSE.zlib_base64.json',dict(schema='r54.matching.source-v4-v5.preload-launch-whole-inverse.v1',before=dict(pin(old_raw),whole_utf8=old_raw.decode()),after=dict(pin(enc(new)),whole_utf8=enc(new).decode()),changed_top_level_fields=['args','idempotency_key','stdin'],all_other_tool_fields_equal=True))
 handoff=dict(schema='r54.matching.source-v5.preload-preparation.v1',status='PREPARED_ONLY',directory=NEW,files={v['name']:v['row']for v in q['files']},file_count=14,complete_bytes=q['complete_bytes'],bundle=q['bundle'],request=dict(path=NEW+'-materialization/REQUEST.original.json',**pin(qraw)),report_path=NEW+'-materialization/REPORT.json',outputs=out,original_functions=len(a),unchanged_complete_functions=sorted(n for n in a if a[n]==b[n]),resource=dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456,nice=19),all_validation_before_creation=True,no_overwrite_or_delete=True,H_executed=False,full_SOURCE_admission=None)
 print(json.dumps(save('HANDOFF.prepared.json',enc(handoff)),sort_keys=True))
if __name__=='__main__':main()
