"""Bind the fresh SOURCE27 installer to complete actual predecessor evidence."""
import ast,base64,copy,hashlib,importlib.util,json,pathlib,zlib
W=pathlib.Path(__file__).absolute().parent
P=pathlib.Path('/workspace/scratch/d5c0a953b5f8/source-v4-preparation/source')
R=pathlib.Path('/workspace/scratch/d5c0a953b5f8/source-recovery-v3')
Q=P.parent/'query/prepared'
s=importlib.util.spec_from_file_location('source_stage_v4',P/'PREPARE_SOURCE_STAGE_V4.py');M=importlib.util.module_from_spec(s);s.loader.exec_module(M)
need,pin,enc,ident=M.need,M.pin,M.enc,M.ident
OLD_STAGE=M.OLD_STAGE;STAGE=M.STAGE;QUERY=M.QUERY
PRELOAD=M.H+'/r54-matching-inspection-source-retry-inputs-v4'
AUDIT=M.H+'/r54-matching-inspection-source-materialization-v4'
RAW_GIT={'START.raw.json':'98eccb22bf345391216fe0cd90b7ca3cbb3b784f','STATUS.raw.json':'61a3ffe8cce42f29baf55a03e8aa2f340b8ad0e2','STREAMS.raw.json':'7acc30b2609eccd32b727e6661b434142f847f3f'}
def save(n,b):
 p=W/'prepared'/n;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b,'immutable installer output '+n)
 else:
  with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'complete installer artifact readback');return dict(path=str(p),**pin(b))
def compressed_inverse(n,v):
 b=enc(v);z=zlib.compress(b,9);obj=dict(encoding='zlib+base64',decoded=pin(b),compressed=pin(z),base64=base64.b64encode(z).decode());need(zlib.decompress(base64.b64decode(obj['base64'],validate=True))==b,'whole inverse compressed readback');return save(n,enc(obj))
def old_authorities():
 source=(R/'prepared-v2/MATERIALIZE_SOURCE27.recovered_v3.py').read_bytes();need(pin(source)==dict(bytes=74497,sha256='89b014db8301590ac2a3d59b3048f71fddb006b47dcad74b14cbed22b70d8e5f'),'whole actually successful v3 installer')
 raw=(R/'prepared-v2/SOURCE_INSTALL_REQUEST.json').read_bytes();need(pin(raw)==dict(bytes=295397,sha256='29b21c3e544cf1647eec6e700168d855c343a24188cfffd42f2de4e862f648ef'),'whole actually successful v3 request')
 launch=json.loads((R/'originals/PRELOAD_EXECUTION_ARGS.actual_payload.json').read_bytes());pre=json.loads(launch['stdin']);z=base64.b64decode(''.join(e['utf8']for e in pre['files']if e['name'].startswith('BUNDLE.')),validate=True);need(pin(z)==pre['bundle']['compressed'],'whole old bundle compressed');b=zlib.decompress(z);need(pin(b)==pre['bundle']['decoded'],'whole old bundle decoded')
 return source,raw,json.loads(raw),json.loads(b)
def core_attempt(oldq,oldbundle):
 values={};root=P/'actual-v3';proposal=oldq['proposal_output'];actual=oldq['actual_output'];receipt_root=actual+'/receipts/'+oldq['stage_name']
 def add(path,b):
  need(path not in values or values[path]==b,'one whole local evidence identity');values[path]=b;return dict(path=path,**pin(b))
 controls={n:add(OLD_STAGE+'/'+n,t.encode())for n,t in oldbundle['stage'].items()};need(all(ident(e)==oldq['output_pins'][n]for n,e in controls.items()),'all27 failed controls exactly equal actual v3 installed files')
 mapping={'report':('proposal_REPORT.json',proposal+'/REPORT.json'),'handoff':('proposal_HANDOFF.json',proposal+'/HANDOFF.json'),'outer_report':('FINAL_REPORT.json',actual+'/FINAL_REPORT.json'),'outer_handoff':('HANDOFF.json',actual+'/HANDOFF.json'),'receipt':('RECEIPT.json',receipt_root+'/RECEIPT.json'),'stdout':('stdout.log',receipt_root+'/stdout.log')}
 files={role:add(path,(root/n).read_bytes())for role,(n,path)in mapping.items()};files['stderr']=add(receipt_root+'/stderr.log',b'')
 raw={}
 for role,n in [('start_raw','START.raw.json'),('status_raw','STATUS.raw.json'),('streams_raw','STREAMS.raw.json')]:
  b=(root/n).read_bytes();g=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();need(g==RAW_GIT[n],'complete original raw Git custody');raw[role]=dict(pin(b),git_blob_sha1=g,whole_utf8=b.decode())
 childroot=R/'core-graph-repair-v1/actual_core_failure';child={role:add(proposal+'/core-group-child/'+n,(childroot/n).read_bytes())for role,n in [('actual','ACTUAL.json'),('wait4','WAIT4.json'),('stdout','stdout.log'),('stderr','stderr.log')]}
 v=dict(job_id='1a2c6bf5d6c-49c7-2192d',stage=OLD_STAGE,stage_name=oldq['stage_name'],unit=oldq['unit'],proposal_output=proposal,actual_output=actual,outer_args=oldq['outer_args'],controls=controls,files=files,core_child=child,raw_MCP=raw,raw_MCP_copies_are_verbatim=True)
 return v,values
def build():
 source,oldraw,oldq,oldbundle=old_authorities();q=copy.deepcopy(oldq)
 bundle_raw=(P/'COMPLETE_SOURCE27_BUNDLE.json').read_bytes();bundle=json.loads(bundle_raw);files={n:t.encode()for n,t in bundle['stage'].items()};contract=json.loads(bundle['query_contract'])
 pre_raw=(P/'preload/REQUEST.json').read_bytes();pre=json.loads(pre_raw);q['bundle_parts']=pre['bundle']['parts']
 for k in('base64','compressed','decoded'):q['bundle_'+k]=pre['bundle'][k]
 need(pin(bundle_raw)==q['bundle_decoded'],'same complete prepared and preloaded control bundle')
 q.update(stage=STAGE,staging=STAGE+'.staging',audit=AUDIT,stage_name=M.NAME,unit=M.UNIT,actual_output=M.ACTUAL,proposal_output=M.PROPOSAL,query_root=QUERY,output_pins={n:pin(b)for n,b in files.items()},proof_pins={n:pin(t.encode())for n,t in bundle['proofs'].items()},query_contract=pin(bundle['query_contract'].encode()))
 need(q['query_contract']==pin((Q/'PRODUCER_CONTRACT.json').read_bytes()),'whole independently prepared Query contract')
 query_raw=(P.parent/'query/actual/MATERIALIZATION_REPORT.json').read_bytes();need(pin(query_raw)==dict(bytes=42718,sha256='04a82eb234583a9f012f1e8139317ffc6b36c6c2d62d211a99b24ed4571021fe'),'whole actual Query v4 report');qr=json.loads(query_raw)
 q['query_written']=qr['written_files'];q['query_binding']=qr['asset_binding'];q['actual_reports']['query_report']=dict(path=QUERY+'/MATERIALIZATION_REPORT.json',**pin(query_raw));need(pin((Q/'QUERY_ASSET_UNIT_BINDING.json').read_bytes())==ident(q['query_binding']),'actual Query binding equals whole frozen prepared bytes')
 q['outer_args']=copy.deepcopy(oldq['outer_args']);q['outer_args']['args']=[x.replace(OLD_STAGE,STAGE)for x in q['outer_args']['args']];q['outer_args']['cwd']=STAGE;q['outer_args']['idempotency_key']=q['outer_args']['idempotency_key'].replace(M.OLD_NAME,M.NAME)
 q['outer_launch']=dict(path=AUDIT+'/SOURCE_EXECUTION_ARGS.json',**pin(enc(q['outer_args'])))
 prior_report=json.loads((R/'actual-recovery/REPORT.json').read_bytes());q['previous_install_request']=prior_report['output_rows']['SOURCE_INSTALL_REQUEST.json'];need(ident(q['previous_install_request'])==pin(oldraw),'whole actual v3 installed request authority')
 attempt,values=core_attempt(oldq,oldbundle);q['core_attempt']=attempt;values[q['previous_install_request']['path']]=oldraw
 values[q['actual_reports']['query_report']['path']]=query_raw
 for pathrow in list(q['query_written'].values())+[q['query_binding']]+contract['all26_control_rows']:
  path=pathrow['path'];name=str(pathlib.PurePosixPath(path).relative_to(QUERY));b=(Q/name).read_bytes();need(pin(b)==ident(pathrow),'every complete actual Query v4 payload');values[path]=b
 for v in pre['files']:values[v['row']['path']]=v['utf8'].encode()
 report=(W/'ACTUAL_PRELOAD_REPORT.json').read_bytes();need(pin(report)==dict(bytes=11445,sha256='d7191fe192c351548f0c2eaa1ce98140ebbf855ece9fb9a8e34ac323f21e5dca'),'whole actual v4 preload report');values[PRELOAD+'-materialization/REPORT.json']=report
 q['actual_preload']=dict(directory=PRELOAD,files={v['name']:v['row']for v in pre['files']},request=dict(path=PRELOAD+'-materialization/REQUEST.original.json',**pin(pre_raw)),report=dict(path=PRELOAD+'-materialization/REPORT.json',**pin(report)))
 values[q['actual_preload']['request']['path']]=pre_raw
 by_path={r['path']:copy.deepcopy(r)for r in oldq['fixed_inputs']};keep=set(oldq['cache_paths'])
 def add(r,cache=False):
  need(r['path']not in by_path or by_path[r['path']]==r,'one exact whole fixed-input identity');by_path[r['path']]=r
  if cache:keep.add(r['path'])
 for path,b in values.items():add(dict(path=path,**pin(b)),True)
 io=json.loads(files['IO_BINDINGS.json'])
 old_io=json.loads(oldbundle['stage']['IO_BINDINGS.json']);old_io_rows={r['path']:r for r in old_io['current_inputs']};changed_io=[r for r in io['current_inputs']if old_io_rows.get(r['path'])!=r]
 need(len(changed_io)==28 and sum(old_io_rows.get(r['path'])==r for r in io['current_inputs'])==319,'all319 old current declarations unchanged and exactly28 new Query file rows')
 for r in changed_io:
  need(r['path']in values and pin(values[r['path']])==ident(r),'new Query declarations are complete actual payload inputs');add(r)
 need(io['current_input_count']==347 and io['current_input_bytes']==157859213 and len(io['current_inputs'])==347,'complete new finite current SOURCE declarations')
 q['fixed_inputs']=sorted(by_path.values(),key=lambda v:v['path']);q['fixed_input_count']=len(q['fixed_inputs']);q['fixed_input_bytes']=sum(v['bytes']for v in q['fixed_inputs']);q['cache_paths']=sorted(keep)
 q['closed_directories'][QUERY]=copy.deepcopy(oldq['closed_directories'][oldq['query_root']]);q['closed_directories'][PRELOAD]=pre['closed_names'];q['closed_directories'][PRELOAD+'-materialization']=['REPORT.json','REQUEST.original.json'];q['closed_directories'][OLD_STAGE]=sorted(oldbundle['stage'])
 need(all(e in q['fixed_inputs']for e in oldq['fixed_inputs'])and all(q['closed_directories'][p]==v for p,v in oldq['closed_directories'].items()),'all original440 inputs and10 closed directories retained unchanged')
 q['ready']=True
 return source,oldraw,oldq,q,files,bundle,values
def main():
 source,oldraw,oldq,q,files,bundle,values=build()
 qraw=enc(q);packet=enc(dict(request=q));need(len(packet)<1048576,'complete fixed installation packet below original one MiB')
 p=M.Patch('MATERIALIZE_SOURCE27.v4.py',source)
 core=(P/'CORE_FAILURE_VALIDATOR_V4.py.txt').read_bytes();ast.parse(core)
 before=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef)and n.name=='install_validate_actual_preload');oldpre=ast.get_source_segment(source.decode(),before).encode()+b'\n'
 newpre=oldpre.replace(b'def install_validate_actual_preload(',b'def install_validate_current_preload(').replace(b'955587',str(sum(e['bytes']for e in q['actual_preload']['files'].values())).encode()).replace(b'complete-preload.v3',b'complete-preload.v4')
 need(oldpre.count(b'955587')==3 and oldpre.count(b'complete-preload.v3')==1,'all complete original preload literal sites')
 p.edit(b'def derive_install(read_row,packet):\n',core+b'\n\n'+newpre+b'\n\ndef derive_install(read_row,packet):\n','add separate complete v3 failure and current v4 preload validators')
 oldcall="actual=install_validate_actual(q,files,cached);prior_failure=install_validate_prior_failure(q,cached);latest_failure=install_validate_latest_failure(q,cached);actual_preload=install_validate_actual_preload(q,cached)"
 newcall="actual=install_validate_actual(q,files,cached);prior_failure=install_validate_prior_failure(q,cached);latest_failure=install_validate_latest_failure(q,cached);previous_q=parse(cached[q['previous_install_request']['path']]);previous_preload=install_validate_actual_preload(previous_q,cached);actual_preload=install_validate_current_preload(q,cached);core_failure=install_validate_core_failure(q,cached)"
 p.edit(oldcall,newcall,'retain original v1/v2 and v3 preload gates; bind fresh v4 preload and actual v3 Core failure')
 p.edit('157858124','157859213','exact complete current347 input bytes after v4 Query cumulative inverse propagation',2)
 p.edit('latest_failure=latest_failure,actual_preload=actual_preload,whole_input_rows=reads','latest_failure=latest_failure,previous_preload=previous_preload,actual_preload=actual_preload,core_failure=core_failure,whole_input_rows=reads','retain full original and added actual predecessor results')
 p.assign('INSTALL_SPEC_PIN',pin(qraw));p.assign('INSTALL_PACKET_PIN',pin(packet));proof=p.proof()
 a,b=M.defs(source),M.defs(p.body);need([n for n in a if a[n]!=b[n]]==['derive_install']and set(b)-set(a)=={'install_validate_core_failure','install_validate_current_preload'},'all original transaction/reader/writer/closure/failure functions unchanged except explicit derive wiring')
 cumulative=json.loads((R/'prepared-v2/CUMULATIVE_ORIGINAL_WHOLE_SOURCE_INVERSE.json').read_bytes());need(cumulative['after']['whole_utf8'].encode()==source,'complete prior34-step original installer endpoint');base=len(cumulative['edits'])
 for i,e in enumerate(proof['edits'],1):e=copy.deepcopy(e);e['ordinal']=base+i;cumulative['edits'].append(e)
 cumulative['after']=dict(pin(p.body),whole_utf8=p.body.decode());M.verify_inverse(cumulative)
 oldlaunchraw=(R/'prepared-v2/SOURCE_INSTALL_EXECUTION_ARGS.json').read_bytes();oldlaunch=json.loads(oldlaunchraw);launch=copy.deepcopy(oldlaunch)
 need(oldlaunch['args'][-1].encode()==source and oldlaunch['stdin'].encode()==enc(dict(request=oldq)),'whole original successful install launch/controller/stdin')
 launch['args'][-1]=p.body.decode();launch['stdin']=packet.decode();launch['idempotency_key']='r54-matching-inspection-source-complete-install-v4'
 need({k:v for k,v in launch.items()if k not in('args','stdin','idempotency_key')}=={k:v for k,v in oldlaunch.items()if k not in('args','stdin','idempotency_key')},'exact original install tool resources/environment/executable retained')
 artifacts={'MATERIALIZE_SOURCE27.v4.py':p.body,'SOURCE_INSTALL_REQUEST.json':qraw,'SOURCE_INSTALL_PACKET.json':packet,'SOURCE_INSTALL_EXECUTION_ARGS.json':enc(launch),'SOURCE_EXECUTION_ARGS.json':enc(q['outer_args']),'SOURCE_INSTALL_WHOLE_SOURCE_INVERSE.json':enc(proof),'CUMULATIVE_ORIGINAL_WHOLE_SOURCE_INVERSE.json':enc(cumulative),'CURRENT_PRELOAD_VALIDATOR.py.txt':newpre}
 out={n:save(n,v)for n,v in artifacts.items()}
 out['request_inverse']=compressed_inverse('SOURCE_INSTALL_REQUEST_WHOLE_INVERSE.zlib_base64.json',dict(schema='r54.matching.source-v3-v4.complete-install-request-inverse.v1',before=dict(pin(oldraw),whole_utf8=oldraw.decode()),after=dict(pin(qraw),whole_utf8=qraw.decode()),changed_top_level_fields=sorted(k for k in set(oldq)|set(q)if oldq.get(k)!=q.get(k)),all_original440_fixed_inputs_retained=True,all_original10_closed_directories_retained=True))
 out['launch_inverse']=compressed_inverse('SOURCE_INSTALL_LAUNCH_WHOLE_INVERSE.zlib_base64.json',dict(schema='r54.matching.source-v3-v4.complete-install-launch-inverse.v1',before=dict(pin(oldlaunchraw),whole_utf8=oldlaunchraw.decode()),after=dict(pin(enc(launch)),whole_utf8=enc(launch).decode()),changed_top_level_fields=['args','idempotency_key','stdin'],original_resources_unchanged=True))
 save('SOURCE_OUTER_WHOLE_INVERSE.json',enc(dict(schema='r54.matching.source-v3-v4.complete-outer-inverse.v1',before=dict(pin(enc(oldq['outer_args'])),whole_utf8=enc(oldq['outer_args']).decode()),after=dict(pin(enc(q['outer_args'])),whole_utf8=enc(q['outer_args']).decode()),changed_top_level_fields=['args','cwd','idempotency_key'],original_resources_unchanged=True)))
 summary=dict(schema='r54.matching.source-v4.installer-preparation.v1',status='READY_FOR_ROOT_REVIEW_NOT_EXECUTED',fixed_input_count=q['fixed_input_count'],fixed_input_bytes=q['fixed_input_bytes'],pure_read_count=q['fixed_input_count']+8,expected_actual_read_count=q['fixed_input_count']*2+8,closed_directories=q['closed_directories'],complete_outputs=27,complete_inverses=21,AST=16,original_install_functions=len(a),unchanged_complete_functions=sorted(n for n in a if a[n]==b[n]),new_functions=sorted(set(b)-set(a)),direct_inverse_steps=len(proof['edits']),cumulative_original_inverse_steps=len(cumulative['edits']),actual_Query_report=q['actual_reports']['query_report'],actual_preload=q['actual_preload'],core_failure=pin((P/'actual-v3/proposal_REPORT.json').read_bytes()),resource=q['resource'],SOURCE_resource=q['SOURCE_resource'],outer_resource=q['outer_resource'],outputs=out,local_full_fixed_input_derive_executed=False,original_local_filesystem_result_inherited=False,H_executed=False,SOURCE_executed=False,full_SOURCE_admission=None)
 print(json.dumps(save('HANDOFF.prepared.json',enc(summary)),sort_keys=True))
if __name__=='__main__':main()
