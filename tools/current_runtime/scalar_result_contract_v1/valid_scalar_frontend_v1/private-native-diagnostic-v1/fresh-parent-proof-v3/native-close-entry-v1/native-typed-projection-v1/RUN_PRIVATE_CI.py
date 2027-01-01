#!/usr/bin/env python3
"""Fixed-input native28 typed projection, with complete original parent/source proofs and preserved failed origin."""
import argparse,ast,base64,hashlib,importlib.util,json,os,stat,sys,urllib.error,urllib.parse,urllib.request,zipfile
from pathlib import Path,PurePosixPath
BASE='tools/current_runtime/scalar_result_contract_v1/valid_scalar_frontend_v1/private-native-diagnostic-v1'
NEW=BASE+'/fresh-parent-proof-v3/native-close-entry-v1'
TYPED=NEW+'/native-typed-projection-v1'
PARENT_PROFILE='fresh-pair-proof-v3'
PAIR='tools/current_runtime/scalar_result_contract_v1/valid_scalar_frontend_v1/typemeta-scalar-pair-projection-v1/fresh-proof-recovery-v3'
PAIR_PIN={'bytes':3518209,'sha256':'3ddff4bf3f7d7243caf0c8eb4fb224a56237cd7237510407967214852abe93e0'}
PAIR_INDEX={'bytes':1746,'sha256':'95075af786b57eb94095227abfae7e06062688185c31490f03a71f0ee1931e1d'}
ZIP_PIN={'bytes':31516110,'sha256':'b8e41fecb79cf3274bb0292d606cbc9e60c3a5b7d4710a0cd6455f9e4d24a2cd'}
MODEL={'bytes':34602,'sha256':'e23bb9d8a53039d1320d3ccb12df18e40b8e2873f8f391c00b6997ea957aeac6'}
LAUNCHER={'bytes':2335,'sha256':'3258c3f5b50cfe208066e6fc4160816445c833758c3098214310870d890f8c59'}
CONTROLS={
 'ADMIT_NATIVE_TYPED_PROJECTION.py':(TYPED+'/ADMIT_NATIVE_TYPED_PROJECTION.py',13784,'ebb31ae5ba891615919e9d6e97fcab979657f449eb592e0f04eb3cc07688dab1'),
 'CHECK_ORIGINAL_SOURCE_ONLY.py':(TYPED+'/CHECK_ORIGINAL_SOURCE_ONLY.py',2802,'9e1f71263743f150c4c8820b2b29d274ce1e653c1749a7883818340f51b2a9ac'),
 'NATIVE_TYPED_UNIT.hepta':(TYPED+'/NATIVE_TYPED_UNIT.hepta',39821,'d3936dbb0d3327f66e9f1c5a7246e9e3e9e7625afa82aa303de3d6752efc4bdc'),
 'VERIFY_TYPED_PROJECTION.mjs':(TYPED+'/VERIFY_TYPED_PROJECTION.mjs',19255,'1a0c64063918c039e469ce138012dda57c98566f7544183869337435b7ba0baf'),
 'COMPLETE_NATIVE_TYPED_COMPOSITION.json':(TYPED+'/actual-source-only-v1/COMPLETE_NATIVE_TYPED_COMPOSITION.json',100938,'00e6728e87e465ea297c67bb132ca92bb721d26d55e7a7771c841dd0bb4315e2'),
 'native-typed-provenance/Hepta_generate_hia_selfhost.py':(TYPED+'/provenance/Hepta_generate_hia_selfhost.py',86483,'3c31aebb1114987142c14742cd10ee3efb6967fb25b74c7d1fdb5620947466a0'),
 'native-typed-provenance/Hepta_hia_selfhost_signed.py':(TYPED+'/provenance/Hepta_hia_selfhost_signed.py',3642,'eb3140aed200e975f613b68b9e4d386dd3a8343596439dfa747646e93c40b555'),
 'native-typed-provenance/Hepta_hia_selfhost_names.py':(TYPED+'/provenance/Hepta_hia_selfhost_names.py',45863,'09f5f8c2f2ef8220622be4daf9d921a8ca8d6264bb7e3de62e4dc5697a96efb7'),
 'native-typed-provenance/HeptaTorch_capacity_adapt.py':(TYPED+'/provenance/HeptaTorch_capacity_adapt.py',15968,'5d9d0494198bc4159d81b714f0571045333fc8ac000e33fddd69bab146a3f6f3'),
 'native-typed-provenance/HeptaTorch_owned_module_adapt.py':(TYPED+'/provenance/HeptaTorch_owned_module_adapt.py',13438,'100f30829aec80caf1b333c67e936a259ae96eb08010e4c04c80012025b0aa12'),
 'native-typed-provenance/HeptaTorch_owned_module_additions.txt':(TYPED+'/provenance/HeptaTorch_owned_module_additions.txt',5030,'2672ff04f50027c7310f9e7eb976aedbfb7db4d8d60d2d01d2b3c7e0436d4485'),
 'native-typed-provenance/HeptaTorch_stack_budget_adapt.py':(TYPED+'/provenance/HeptaTorch_stack_budget_adapt.py',19026,'34dd29a5304383d32f3626cbb058321689f3c263053c848000277ee6f7c480e4'),
 'COMMON.py':(BASE+'/COMMON.py',17951,'28aef3bba3cccb07ffc7d2159a5e7a943c2ba5819a19f9d714487176e96e28e4'),
 'CHECK_PRIVATE_DIAGNOSTIC_SOURCE.py':(BASE+'/CHECK_PRIVATE_DIAGNOSTIC_SOURCE.py',16633,'ae65ec4626036808633cbae2a8c707d0e2d93a90abd6440519a581afc877bc0f'),
 'ADMIT_FRESH_PAIR_PROOF.py':(NEW+'/ADMIT_FRESH_PAIR_PROOF.py',10878,'ebdb7d60bf701172fde797eb45a46a551b5586c016226a4a02ca6750318873fa'),
 'BUILD_PRIVATE_DIAGNOSTIC.py':(TYPED+'/BUILD_PRIVATE_DIAGNOSTIC.py',17872,'f20477dd701984d4e42ce68395cbb746b74ad51c57634f56f316f331bd8366e2'),
 'RUN_PRIVATE_NATIVE_STAGE.py':(TYPED+'/RUN_PRIVATE_NATIVE_STAGE.py',6805,'7bd872bf8b654d4e8c7557bdc5767abd331770b5f9f95bca6072a6844a674da6'),
 'READ_PRIVATE_DIAGNOSTIC_MACHINE.py':(TYPED+'/READ_PRIVATE_DIAGNOSTIC_MACHINE.py',20806,'08a06cda727f26f8cc7ce7a61aa3c0dd2e863699fa182f77f039f31941e7f877'),
 'RUN_PRIVATE_READBACK_STAGE.py':(TYPED+'/RUN_PRIVATE_READBACK_STAGE.py',6840,'9e96abf337a96dbdd067e8de64778e558e5d2b37df78822e7a7f60c4245e74c0'),
 'ADMIT_NATIVE_ENTRY_CLOSURE.py':(NEW+'/ADMIT_NATIVE_ENTRY_CLOSURE.py',5152,'77fe14bbbafc9f4cdc3eb13eed29853c0d9a7d3fa858cdd24558ff393315cfad'),
 'ADMIT_LIVE_CI_PARENT_PROOF.py':(NEW+'/ADMIT_LIVE_CI_PARENT_PROOF.py',9358,'37e197eccd1c37b1a0a61a9df0615d31aa81a0c3808af5e4681c4641b126dcfe'),
 'NATIVE_UNIT_WITH_ORIGINAL_CLOSE.hepta':(NEW+'/NATIVE_UNIT_WITH_ORIGINAL_CLOSE.hepta',39452,'617bf2ac8f2777d5493130a8ebbf37684b86826c2147eab5dbf87c280eab0e4f'),
 'COMPLETE_NATIVE_CLOSE_COMPOSITION.json':(NEW+'/COMPLETE_NATIVE_CLOSE_COMPOSITION.json',85747,'fba1b36906a8237fa4400d76eb92afbafc17a5c66e5dff7b8df55233e49265d3'),
 'original-header/MACHINE64.original.py':(NEW+'/original-header/MACHINE64.original.py',42216,'e9a64099c2e37d790046763a09cec0bf0087fc3c9cc64b19cc743d89dd239f45'),
 'original-header/COMPLETE_ORIGINAL_HEADER.py':(NEW+'/original-header/COMPLETE_ORIGINAL_HEADER.py',24974,'039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c')}
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p,w=None):
 need(not p.is_symlink()and p.is_file(),'ordinary file');a=p.stat();b=p.read_bytes();c=p.stat()
 need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(c.st_dev,c.st_ino,c.st_size,c.st_mtime_ns,c.st_ctime_ns)and len(b)==a.st_size,'complete stable file')
 if w is not None:need(pin(b)=={k:w[k]for k in('bytes','sha256')},'whole fixed input '+str(p))
 return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,'complete create-only output');return pin(b)
def safe(name):
 p=PurePosixPath(name);need(str(p)==name and not p.is_absolute()and '..'not in p.parts and '\\'not in name,'safe relative member');return p
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):return None
def checked_entry(repo):
 script=repo/TYPED/'RUN_PRIVATE_CI.py';workflow=repo/'.github/workflows/scalar-private-typemeta-native-typed-once-v1.yml';trigger=repo/TYPED/'TRIGGER.json'
 bodies={name:read(path)for name,path in [('controller',script),('workflow',workflow),('trigger',trigger)]}
 T=json.loads(bodies['trigger'])
 need(T['schema']=='heptatorch.private28.native-typed-frozen-parent-one-shot.v1'and T['experiment']=='private28-native-typed-projection-after-53075299494'and T['attempt']==1,'explicit fixed first-attempt experiment')
 need(T['ci_controller']==pin(bodies['controller'])and T['workflow']==pin(bodies['workflow'])and T['controls']=={name:dict(path=p,bytes=n,sha256=s)for name,(p,n,s)in CONTROLS.items()},'whole same-head execution control closure')
 need(T['parent_source_profile']==PARENT_PROFILE and T['parent_model']==MODEL and T['parent_launcher']==LAUNCHER and T['complete_parent_proof_rows']==52829 and T['original_semantic_component_functions']==27 and T['native_entry_closure_functions']==28 and T['official_artifact']==dict(id=18366340266,run=53033591531,zip=ZIP_PIN),'exact original parent proof and native input origin')
 need(T['pair_index']==PAIR_INDEX and T['pair_archive']==PAIR_PIN and T['new_live_parent_observations_planned']==0 and T['old_local_v3_transport_recovery_claimed']is True,'whole recovered original proof, no duplicate parent execution')
 need(T['source_model_limits']==dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,address_space_bytes=268435456,nice=19)and T['native_and_reader_limits']==dict(worker_seconds=1500,outer_seconds=1800,aggregate_memory_bytes=4294967296,nice=19),'all original source and native stage limits')
 need(T['native_typed_projection']=={"original_failed_run":53075299494,"original_failed_job":164352110970,"original_artifact":18378392053,"original_artifact_zip":{"bytes":38007939,"sha256":"f455689060811c21ed09142cb4efd821ea768f14cba554bd7eff2eeb24e09528"},"original_rejected_native_source":{"bytes":39452,"sha256":"617bf2ac8f2777d5493130a8ebbf37684b86826c2147eab5dbf87c280eab0e4f"},"new_typed_native_source":{"bytes":39821,"sha256":"d3936dbb0d3327f66e9f1c5a7246e9e3e9e7625afa82aa303de3d6752efc4bdc"},"source_edits":6,"original_source_functions":27,"native_functions":28},'whole explicit typed projection and preserved original failure')
 need(T['native_application_execution']is False and T['production_registry_changes']is False and T['runtime_qualification']is False,'private experiment scope')
 return dict(bodies=bodies,binding=dict(schema='heptatorch.private28.actual-ci-entry.v1',ci_identifiers={k:os.environ.get(k)for k in('GITHUB_REPOSITORY','GITHUB_SHA','GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT','GITHUB_JOB')},controller=pin(bodies['controller']),workflow=pin(bodies['workflow']),trigger=pin(bodies['trigger']),actual_argv=list(sys.argv),only_first_attempt=True))
def bind_existing_entry(O,entry):
 for role,name in [('controller','EXECUTED_CI_CONTROLLER.py'),('workflow','EXECUTED_WORKFLOW.yml'),('trigger','EXECUTED_TRIGGER.json')]:need(read(O/name)==entry['bodies'][role],'unchanged actual entry source across stages')
 before=json.loads(read(O/'ENTRY_BINDING.json'));need(before['ci_identifiers']==entry['binding']['ci_identifiers']and all(before[k]==entry['binding'][k]for k in('controller','workflow','trigger')),'same original job/head and complete entry inputs')
def download(O,entry):
 need(not O.exists(),'fresh one-shot root');O.mkdir(parents=True)
 for role,name in [('controller','EXECUTED_CI_CONTROLLER.py'),('workflow','EXECUTED_WORKFLOW.yml'),('trigger','EXECUTED_TRIGGER.json')]:put(O/name,entry['bodies'][role])
 put(O/'ENTRY_BINDING.json',enc(entry['binding']))
 token=os.environ.get('GH_TOKEN');need(token,'authorized read-only Actions token')
 base='https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/actions/artifacts/18366340266'
 headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'HeptaTorch-private27-fixed-native-inputs'}
 with urllib.request.urlopen(urllib.request.Request(base,headers=headers),timeout=60)as q:meta=q.read(1048577)
 need(len(meta)<=1048576,'bounded metadata');m=json.loads(meta)
 need(m['id']==18366340266 and m.get('expired')is False and m['workflow_run']['id']==53033591531,'exact complete original artifact')
 put(O/'OFFICIAL_METADATA.json',meta)
 try:q=urllib.request.build_opener(NoRedirect).open(urllib.request.Request(base+'/zip',headers=headers),timeout=60)
 except urllib.error.HTTPError as e:
  need(e.code in(301,302,303,307,308),'actual official download redirect');url=e.headers['Location'];u=urllib.parse.urlsplit(url)
  need(u.scheme=='https'and u.hostname and(u.hostname.endswith('.blob.core.windows.net')or u.hostname.endswith('.githubusercontent.com')),'official HTTPS artifact storage')
  q=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':headers['User-Agent']}),timeout=60)
 with q:raw=q.read(ZIP_PIN['bytes']+1)
 need(pin(raw)==ZIP_PIN,'entire fixed official ZIP');put(O/'ORIGINAL_NATIVE.zip',raw)
 put(O/'DOWNLOAD.json',enc(dict(status='PASS_FIXED_ORIGINAL_NATIVE_DOWNLOAD',artifact_id=18366340266,original_run=53033591531,zip=ZIP_PIN,metadata=pin(meta),signed_url_retained=False)))
def prepare(repo,O):
 P=O/'prepared';need(not P.exists(),'fresh complete private preparation');P.mkdir()
 source=P/'source';source.mkdir();rows=[]
 for name,(relative,n,sha)in CONTROLS.items():
  body=read(repo/relative,dict(bytes=n,sha256=sha));put(source/name,body);rows.append(dict(name=name,source=relative,**pin(body)))
 spec=importlib.util.spec_from_file_location('frozen_private_prepare_common',source/'COMMON.py');C=importlib.util.module_from_spec(spec);exec(compile(read(source/'COMMON.py'),str(source/'COMMON.py'),'exec'),C.__dict__)
 need(len(C.PINS)==22 and len(C.LIMITS)==14,'whole original private population and limits')
 for name,want in C.PINS.items():
  safe(name);body=read(repo/BASE/name,want);need(hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()==want['git_blob_sha'],'entire original Git source body')
  put(source/name,body);rows.append(dict(name=name,source=BASE+'/'+name,**pin(body)))
 for p in sorted(source.rglob('*.py')):ast.parse(read(p),filename=str(p))
 idxraw=read(repo/PAIR/'TRANSPORT_INDEX.json',PAIR_INDEX);idx=json.loads(idxraw);need(idx['archive']==PAIR_PIN and len(idx['parts'])==7 and idx['complete_readback_equal']is True,'whole original7part transport index')
 parent=P/'parent';parent.mkdir();transport=P/'parent-transport';transport.mkdir();put(transport/'TRANSPORT_INDEX.json',idxraw);parts=[];offset=0
 for i,row in enumerate(idx['parts']):
  need(row['name']=='part-%03d.json'%i,'exact ordered part role');part_raw=read(repo/PAIR/'transport'/row['name'],row)
  need(hashlib.sha1(b'blob '+str(len(part_raw)).encode()+b'\0'+part_raw).hexdigest()==row['git_blob_sha'],'complete immutable part Git identity')
  put(transport/'transport'/row['name'],part_raw)
  item=json.loads(part_raw);body=base64.b64decode(item['data_base64'],validate=True)
  need(base64.b64encode(body).decode()==item['data_base64']and item['index']==i and item['offset']==offset and item['next_offset']==offset+len(body)and item['complete_archive']==PAIR_PIN and pin(body)==item['part'],'every canonical contiguous complete proof part')
  parts.append(body);offset+=len(body)
 pair=b''.join(parts);need(pin(pair)==PAIR_PIN,'whole new complete proof capsule');put(parent/'complete.zip',pair);del parts,pair
 F=C.module(read(source/'ADMIT_FRESH_PAIR_PROOF.py'),source/'ADMIT_FRESH_PAIR_PROOF.py','new_complete_parent_proof_preflight')
 parent_admission=F.admit(C,parent);put(P/'PARENT_PROOF_ADMISSION.json',enc(parent_admission))
 required={
 'native/result/cold/toolchain/stack-module-compiler':dict(bytes=729088,sha256='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'),
 'native/result/cold/toolchain/stack-linker-session':dict(bytes=450560,sha256='9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322'),
 'native/result/CONTROLLER.py':dict(bytes=21976,sha256='71fc879188f00fe4d264267285930b425a03f1dd03f7dd2cf9f29fe35ffe30d1'),
 'toolchain/build/sources/parent-linker.hepta':dict(bytes=307129,sha256='cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c'),
 'toolchain/build/sources/candidate-linker.hepta':dict(bytes=309879,sha256='0e90decbccf6cdb4497b585a2aa465e93cc6a94cf4a8d21219d5c5d2ce583cf0'),
 'toolchain/build/sources/page_stack_source.py':dict(bytes=7824,sha256='d523e6247aabd41b1ff2855df0bcd137abbaee685a979f62f4bbf507bfc38e4c')}
 read(O/'ORIGINAL_NATIVE.zip',ZIP_PIN);official=P/'official';official.mkdir();census=[];seen=set();used=set();total=0
 with zipfile.ZipFile(O/'ORIGINAL_NATIVE.zip')as z:
  infos=z.infolist();need(len(infos)==543,'all543 original archive members')
  for e in infos:
   safe(e.filename);need(e.filename not in seen and not e.is_dir()and not(e.flag_bits&1)and not stat.S_ISLNK(e.external_attr>>16),'ordinary unique unencrypted member');seen.add(e.filename)
   total+=e.file_size;need(total<=2147483648,'full transport decoded2GiB bound')
   h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(e.file_size).encode()+b'\0');n=0;keep=[]
   with z.open(e)as f:
    while True:
     block=f.read(65536)
     if not block:break
     h.update(block);g.update(block);n+=len(block)
     if e.filename in required:keep.append(block)
   need(n==e.file_size,'full original member CRC EOF');row=dict(path=e.filename,bytes=n,sha256=h.hexdigest(),git_blob_sha=g.hexdigest(),CRC32=e.CRC,whole_EOF=True);census.append(row)
   if e.filename in required:
    b=b''.join(keep);need(pin(b)==required[e.filename],'exact fixed required native input');put(official/e.filename,b);used.add(e.filename)
 need(used==set(required),'all6 complete fixed native/header inputs')
 put(P/'OFFICIAL_COMPLETE_MEMBER_CENSUS.json',enc(dict(files=census,members=543,decoded_bytes=total,complete_zip=ZIP_PIN,whole_CRC_SHA_Git_EOF=True,unextracted_members_remain_in_complete_original_zip=True)))
 put(O/'PREPARATION_REPORT.json',enc(dict(status='PASS_COMPLETE_PRIVATE28_INPUT_PREPARATION',source_files=rows,original14_limits=C.LIMITS,parent_source_profile=PARENT_PROFILE,parent_model=MODEL,parent_launcher=LAUNCHER,parent_archive=PAIR_PIN,parent_admission=pin(enc(parent_admission)),complete_frozen_parent_proof_admitted=True,parent_model_executed=False,prior_local_v3_transport_recovery_claimed=True,semantic_component_functions=27,native_entry_closure_functions=28,official_zip=ZIP_PIN,official_members=543,required_full_native_inputs=required,whole_original23_bodies_must_still_pass_actual_model=True,source_model_executed=False,native_tool_executed=False,runtime_qualified=False)))
def private_common(root):
 want=dict(bytes=CONTROLS['COMMON.py'][1],sha256=CONTROLS['COMMON.py'][2]);raw=read(root/'COMMON.py',want)
 spec=importlib.util.spec_from_file_location('fixed_selected_parent_CI_common',root/'COMMON.py');C=importlib.util.module_from_spec(spec);exec(compile(raw,str(root/'COMMON.py'),'exec'),C.__dict__);return C
def request(repo,O,which):
 P=O/'prepared';root=P/'source';need(json.loads(read(O/'PREPARATION_REPORT.json'))['status']=='PASS_COMPLETE_PRIVATE28_INPUT_PREPARATION','complete preparation first')
 python=Path(sys.executable).resolve(strict=True);C=private_common(root);parent=P/'parent'
 if which=='model':
  frozen_path=root/'ADMIT_FRESH_PAIR_PROOF.py';want=dict(bytes=CONTROLS['ADMIT_FRESH_PAIR_PROOF.py'][1],sha256=CONTROLS['ADMIT_FRESH_PAIR_PROOF.py'][2]);F=C.module(read(frozen_path,want),frozen_path,'fixed_complete_frozen_parent_admission')
  parent_admission=F.admit(C,parent);need(read(P/'PARENT_PROOF_ADMISSION.json')==enc(parent_admission),'complete original fixed parent admission unchanged');put(O/'PARENT_PROOF_ADMISSION.json',enc(parent_admission))
  args=[str(python),'-I','-S','-B',str(root/'CHECK_PRIVATE_DIAGNOSTIC_SOURCE.py'),'--root',str(root),'--output',str(O/'source-model')];capture=O/'source-process';cwd=root;request_path=O/'MODEL_REQUEST.json'
 else:
  need(which=='preflight','explicit native preflight mode')
  args=[str(python),'-I','-S','-B',str(root/'BUILD_PRIVATE_DIAGNOSTIC.py'),'--root',str(root),'--parent-actual',str(parent),'--parent-proof-profile',PARENT_PROFILE,'--diagnostic-model',str(O/'source-model'),'--diagnostic-process',str(O/'source-process'),'--compiler',str(P/'official/native/result/cold/toolchain/stack-module-compiler'),'--linker',str(P/'official/native/result/cold/toolchain/stack-linker-session'),'--output',str(O/'native-preflight')];capture=O/'native-preflight-process';cwd=root;request_path=O/'PREFLIGHT_REQUEST.json'
  need(json.loads(read(O/'source-model/REPORT.json'))['status']=='PASS_PRIVATE_DIAGNOSTIC_SOURCE_MODELS_ONLY','actual complete private source model first')
 put(request_path,enc(dict(argv=args,cwd=str(cwd),capture=str(capture),environment={'PATH':'/usr/bin:/bin','LC_ALL':'C'},cpu_seconds=90,address_space_bytes=268435456,outer_seconds=150)))
def capture(repo,O):
 need(O.is_dir(),'existing actual run root')
 rows=[]
 for p in sorted(O.rglob('*')):
  need(not p.is_symlink(),'ordinary full output tree')
  if not p.is_file():need(p.is_dir(),'no special output object');continue
  b=read(p);rows.append(dict(path=p.relative_to(O).as_posix(),**pin(b),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),whole_EOF=True))
 phases={}
 for name,path,status in [('preparation','PREPARATION_REPORT.json','PASS_COMPLETE_PRIVATE28_INPUT_PREPARATION'),('fixed-parent-proof','PARENT_PROOF_ADMISSION.json','PASS_COMPLETE_FRESH_PARENT_PROOF_CUSTODY'),('source-model','source-model/REPORT.json','PASS_PRIVATE_DIAGNOSTIC_SOURCE_MODELS_ONLY'),('preflight','native-preflight/REPORT.json','PASS_PREFLIGHT_NATIVE_NOT_EXECUTED'),('native-stage','native-stage/REPORT.json','PASS_PRIVATE_NATIVE_STAGE_ONLY'),('readback-stage','readback-stage/REPORT.json','PASS_PRIVATE_READBACK_STAGE_ONLY')]:
  p=O/path
  if not p.exists():phases[name]=dict(status='MISSING_NOT_EXECUTED_OR_INCOMPLETE',expected=status)
  else:
   body=read(p)
   try:r=json.loads(body);need(isinstance(r,dict),'phase report object');phases[name]=dict(status=r.get('status'),expected=status,complete_report=pin(body),passed=r.get('status')==status)
   except (AssertionError,ValueError,TypeError)as e:phases[name]=dict(status='MALFORMED_ACTUAL_PHASE_REPORT',expected=status,complete_report=pin(body),passed=False,error=dict(type=type(e).__name__,message=str(e)))
 result=dict(schema='heptatorch.private28.complete-once-ci-capture.v1',status='PASS_PRIVATE28_ALL_ACTUAL_STAGES'if all(r.get('passed')is True for r in phases.values())else'CAPTURED_FAILED_OR_INCOMPLETE_PRIVATE28_RUN',phases=phases,files=rows,file_count=len(rows),total_bytes=sum(r['bytes']for r in rows),capture_self_excluded=True,all_actual_inputs_reports_proofs_tools_and_products_retained=True,parent_source_profile=PARENT_PROFILE,original_semantic_component_functions=27,native_entry_closure_functions=28,historical_local_v3_transport_recovery_claimed=True,parent_model_reexecuted=False,original_source_limits=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,address_space_bytes=268435456,nice=19),original_native_and_reader_limits=dict(worker_seconds=1500,outer_seconds=1800,aggregate_memory_bytes=4294967296,nice=19),native_application_executed=False,runtime_qualified=False,complete64_or_fresh65_qualification=False,production_registry_changed=False)
 put(O/'COMPLETE_CAPTURE.json',enc(result));print(json.dumps({k:v for k,v in result.items()if k!='files'},sort_keys=True),flush=True)
 return 0 if result['status']=='PASS_PRIVATE28_ALL_ACTUAL_STAGES'else 1
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--mode',choices=('download','prepare','model-request','preflight-request','capture'),required=True);ap.add_argument('--repo',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();repo=a.repo.resolve();O=a.output.resolve()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'isolated assertion-enabled CI control')
 need(os.environ.get('GITHUB_REPOSITORY')=='TrillionniumFoundation/HeptaTorch'and os.environ.get('GITHUB_RUN_ATTEMPT')=='1'and re_full_sha(os.environ.get('GITHUB_SHA','')),'exact original repository and first-attempt head')
 entry=checked_entry(repo)
 if a.mode=='download':download(O,entry)
 else:
  bind_existing_entry(O,entry)
  if a.mode=='prepare':prepare(repo,O)
  elif a.mode.endswith('-request'):request(repo,O,a.mode.split('-')[0])
  else:return capture(repo,O)
 return 0
def re_full_sha(value):return len(value)==40 and all(c in'0123456789abcdef'for c in value)
if __name__=='__main__':raise SystemExit(main())
