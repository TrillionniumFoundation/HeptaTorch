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
 for r in io['current_inputs']:add(r)
 need(io['current_input_count']==347 and io['current_input_bytes']==157859213 and len(io['current_inputs'])==347,'complete new finite current SOURCE declarations')
 q['fixed_inputs']=sorted(by_path.values(),key=lambda v:v['path']);q['fixed_input_count']=len(q['fixed_inputs']);q['fixed_input_bytes']=sum(v['bytes']for v in q['fixed_inputs']);q['cache_paths']=sorted(keep)
 q['closed_directories'][QUERY]=copy.deepcopy(oldq['closed_directories'][oldq['query_root']]);q['closed_directories'][PRELOAD]=pre['closed_names'];q['closed_directories'][PRELOAD+'-materialization']=['REPORT.json','REQUEST.original.json'];q['closed_directories'][OLD_STAGE]=sorted(oldbundle['stage'])
 need(all(e in q['fixed_inputs']for e in oldq['fixed_inputs'])and all(q['closed_directories'][p]==v for p,v in oldq['closed_directories'].items()),'all original440 inputs and10 closed directories retained unchanged')
 q['ready']=True
 return source,oldraw,oldq,q,files,bundle,values
