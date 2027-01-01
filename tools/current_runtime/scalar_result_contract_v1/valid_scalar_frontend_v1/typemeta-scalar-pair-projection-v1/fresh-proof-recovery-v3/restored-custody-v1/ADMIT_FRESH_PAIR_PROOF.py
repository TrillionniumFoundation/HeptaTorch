#!/usr/bin/env python3
"""Admit the one newly captured pair proof without rewriting the old missing-proof observation."""
import ast,hashlib,io,json,stat,zipfile,zlib
from pathlib import Path
ARCHIVE={'bytes':3518209,'sha256':'3ddff4bf3f7d7243caf0c8eb4fb224a56237cd7237510407967214852abe93e0'}
MODEL={'bytes':34602,'sha256':'e23bb9d8a53039d1320d3ccb12df18e40b8e2873f8f391c00b6997ea957aeac6'}
LAUNCHER={'bytes':2335,'sha256':'3258c3f5b50cfe208066e6fc4160816445c833758c3098214310870d890f8c59'}
CAPTURE={'bytes':10162,'sha256':'25604e85136f94458bb2951e42071862ea5d04187188e0347042b1aa5cb63b71'}
EXE={'bytes':13363368,'sha256':'ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796'}
FROZEN_PROOF={'compressed':{'bytes':2468305,'sha256':'2d27283a8899c935dc74653d83edcd74b94bae0ce8d8907968bc18c9df3c2775'},'decoded':{'bytes':66411524,'sha256':'02f6947b0746e6fbb1cb2ee45dcaa9ed3eed85e42a7c33c32eca7cc0aefa9ced'},'complete_rows':52829}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def parse(raw):
 def unique(rows):
  d={}
  for k,v in rows:need(k not in d,'duplicate JSON key');d[k]=v
  return d
 return json.loads(raw,object_pairs_hook=unique)
def complete_gzip_raw(raw,want):
 need(pin(raw)==want["compressed"],"whole compressed proof identity");need(len(raw)<=33554432,"proof compressed32MiB cap")
 d=zlib.decompressobj(16+zlib.MAX_WBITS);h=hashlib.sha256();count=0;lines=0;pending=b"";kinds={};first=None;last=None
 def consume(block):
  nonlocal count,lines,pending,first,last
  count+=len(block);need(count<=268435456,"proof decoded256MiB cap");h.update(block);pending+=block
  while b"\n"in pending:
   row,pending=pending.split(b"\n",1);need(len(row)<=1048576,"bounded complete proof row");v=parse(row);need(isinstance(v,dict),"proof object")
   kind=v.get("kind");kinds[kind]=kinds.get(kind,0)+1
   if first is None:first=v
   last=v;lines+=1
  need(len(pending)<=1048576,"bounded incomplete row")
 for start in range(0,len(raw),65536):
  data=raw[start:start+65536]
  while True:
   block=d.decompress(data,65536);data=d.unconsumed_tail;consume(block)
   if not data and len(block)<65536:break
 tail=d.flush(65536);need(not tail,"all bounded proof bytes already consumed")
 need(d.eof and not d.unused_data and not d.unconsumed_tail and not pending,"single complete gzip CRC EOF and complete rows")
 need({"bytes":count,"sha256":h.hexdigest()}==want["decoded"]and lines==want["complete_rows"],"whole exact decoded proof identity/population")
 return dict(compressed=pin(raw),decoded=dict(bytes=count,sha256=h.hexdigest()),complete_rows=lines,kinds=kinds,first=first,last=last,single_stream_CRC_EOF=True)
def admit(C,root):
 raw=C.read(root/'complete.zip',ARCHIVE);members={};total=0
 with zipfile.ZipFile(io.BytesIO(raw))as z:
  infos=z.infolist();need(len(infos)==33,'all33 complete original capsule members')
  for e in infos:
   p=Path(e.filename);need(e.filename not in members and str(p)==e.filename and not p.is_absolute()and '..'not in p.parts and '\\'not in e.filename,'unique safe complete member name')
   need(not e.is_dir()and not(e.flag_bits&1)and not stat.S_ISLNK(e.external_attr>>16),'ordinary unencrypted capsule member')
   total+=e.file_size;need(total<=67108864,'complete capture decoded64MiB cap')
   b=z.read(e);need(len(b)==e.file_size,'entire member CRC and EOF');members[e.filename]=b
 need(total==3513367,'complete captured member-byte population')
 census=parse(members['ARCHIVE_MEMBER_CENSUS.json']);rows=census['files'];need(len(rows)==32 and census['file_count']==32 and set(members)=={r['path']for r in rows}|{'ARCHIVE_MEMBER_CENSUS.json'},'exact complete captured census closure')
 for row in rows:
  b=members[row['path']];need(pin(b)=={k:row[k]for k in('bytes','sha256')}and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_blob_sha']and row['whole_EOF']is True,'whole original member identities')
  need(len(row['nine_fields'])==9 and row['nine_fields'][6]==len(b),'original captured physical fields, not a new filesystem identity')
 def get(name,want=None):
  b=members[name]
  if want is not None:need(pin(b)=={k:want[k]for k in('bytes','sha256')},'fixed complete role '+name)
  return b
 model_controller=get('source/CHECK_COMPLETE_SOURCE_MODEL_V2.py',MODEL);get('source/RUN_ISOLATED_DIAGNOSTIC.py',LAUNCHER);get('observation/EXECUTED_CAPTURE.py',CAPTURE)
 pins=[n for n in ast.parse(model_controller).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='PINS'for t in n.targets)]
 need(len(pins)==1,'one whole original parent input table');parent_pins=ast.literal_eval(pins[0].value)
 need(parent_pins=={n:C.PINS['parent-component/'+n]for n in parent_pins},'same original parent definitions as private27 component')
 for name,want in parent_pins.items():get('source/'+name,want)
 get('source/TYPEMETA_SCALAR_PAIR_PROJECTION.hepta',C.PINS['PARENT_COMPONENT.hepta'])
 W='/tmp/heptatorch-typemeta-scalar-pair-model-recovery-v3';D='/workspace/heptatorch-precision-pair-recovery-v3'
 expected=dict(argv=['/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3','-I','-S','-B',W+'/CHECK_COMPLETE_SOURCE_MODEL_V2.py','--root',W,'--output',D+'/actual-model'],cwd=W,capture=D+'/actual-process',environment={'PATH':'/usr/bin:/bin','LC_ALL':'C'},cpu_seconds=90,address_space_bytes=268435456,outer_seconds=150)
 request_raw=get('observation/REQUEST.json');request=parse(request_raw);need(request==expected,'exact fresh original-budget historical request')
 augmented_raw=get('observation/actual-process/REQUEST.json');augmented=parse(augmented_raw)
 need(set(augmented)==set(expected)|{'executable_realpath','executable','launcher'}and {k:augmented[k]for k in expected}==expected,'full actual augmented request')
 need(augmented['executable']==EXE and Path(augmented['executable_realpath']).is_absolute()and augmented['launcher']==LAUNCHER,'actual same original Python and launcher')
 stdout=get('observation/actual-process/stdout.bin');need(get('observation/actual-process/stderr.bin')==b'','entire actual stderr empty')
 report_raw=get('observation/actual-model/REPORT.json');report=parse(report_raw);need(parse(stdout)==report,'whole original stdout and final report join')
 need(report["status"]=="PASS_ISOLATED_TYPEMETA_SCALAR_PAIR_SOURCE_MODELS_ONLY","actual complete original model status")
 need(report["actual_executed_controller"]==dict(bytes=34602,sha256="e23bb9d8a53039d1320d3ccb12df18e40b8e2873f8f391c00b6997ea957aeac6"),"actual parent execution source")
 for k,v in {"CPU_seconds":90,"alarm_seconds":120,"outer_seconds":150,"address_space_bytes":268435456,"nice":19}.items():need(report[k]==v,"original actual source-model resources "+k)
 for k,v in {"abstract_regions":16524,"original_promotion_rows":2304,"complete_state_backed_rows":11664,"buffer_boundary_rows":31,"additional_projection_boundary_rows":4374,"actual_semantic_mutants_rejected":9}.items():need(report[k]==v,"whole original population "+k)
 for name,key in [("ORIGINAL_SOURCE_ADMISSION.json","original_source_admission"),("COMPLETE_DIRECT_SOURCE_RELATIONS.json","complete_direct_source_relations"),("COMPLETE_ACTUAL_MUTANTS.json","complete_mutants")]:get("observation/actual-model/"+name,report[key])
 complete=complete_gzip_raw(get("observation/actual-model/COMPLETE_PROOF.jsonl.gz"),report["complete_proof"])
 for kind,n in {"whole_pair_region":16524,"complete48_promotion_source_join":2304,"complete_state_backed_source_case":11664,"complete_buffer_boundary":31,"additional_projection_boundary_only":4374,"complete_actual_semantic_mutant":9}.items():need(complete["kinds"].get(kind)==n,"every original complete proof row family "+kind)
 need(complete["first"]["kind"]=="complete_input_and_scope"and complete["last"]["kind"]=="complete_scope_and_counts","full original certificate boundaries")
 need(report['complete_proof']==FROZEN_PROOF,'whole newly captured full proof identity')
 terminal_raw=get('observation/actual-process/TERMINAL.json');terminal=parse(terminal_raw)
 need(type(terminal['pid'])is int and terminal['pid']>0 and terminal['exit_code']==0 and 0<terminal['elapsed_seconds']<=150 and not terminal['timed_out'],'new actual original bounded process')
 need(all(terminal[k]is True for k in('stdout_EOF','stderr_EOF','process_reaped','process_group_gone')),'new actual pipe EOF and process cleanup')
 need(terminal['stdout']==pin(stdout)and terminal['stderr']==pin(b'')and terminal['executable_before']==terminal['executable_after']==EXE and terminal['aggregate_resource_admission']is False,'exact actual original streams, executable and diagnostic scope')
 need(terminal['elapsed_seconds']==15.774675175000084,'fixed new observation distinct from old16.924second observation')
 for key in('actual_Cpp_executed','Torch_executed','HIA_native_executed','production_registry_changed','production_Owner_layout_changed','whole_Cpp_frontend_qualified','runtime_qualified','aggregate_resource_admission'):need(report[key]is False,'original finite-source observation scope '+key)
 capture=parse(get('observation/NEW_OBSERVATION_REPORT.json'))
 need(capture['status']=='PASS_COMPLETE_NEW_PAIR_MODEL_AND_PROOF'and capture['original_launcher_exit']==0 and capture['launcher_error']is None and capture['verification_error']is None,'whole durable capture positive result')
 need(capture['terminal']==terminal and capture['executed_model']==MODEL and capture['new_observation']is True and capture['prior_incomplete_observation_unchanged']is True,'same new process, no promotion of old missing proof')
 need({k:capture['complete_proof'][k]for k in FROZEN_PROOF}==FROZEN_PROOF and capture['complete_proof']['all_rows_parsed']is True and capture['complete_proof']['gzip_EOF_and_CRC_verified']is True,'full capture proof joins independent complete decode')
 pre=parse(get('observation/PREFLIGHT.json'))
 need(pre['status']=='PASS'and pre['old_directory_absent']is True and pre['no_visible_old_model_process']is True and pre['new_observation']is True and pre['old_complete_proof_still_missing']is True and pre['request']==pin(request_raw),'separate actual new-observation preflight')
 need(C.read(root/'complete.zip',ARCHIVE)==raw,'complete fresh capsule unchanged')
 return dict(schema='heptatorch.private-diagnostic.fresh-pair-proof-custody.v1',status='PASS_COMPLETE_FRESH_PARENT_PROOF_CUSTODY',profile='fresh-pair-proof-v3',archive=ARCHIVE,complete_members=33,complete_member_bytes=total,report=pin(report_raw),stdout=pin(stdout),request=pin(request_raw),augmented_request=pin(augmented_raw),terminal=terminal,terminal_file=pin(terminal_raw),complete_proof=complete,original_parent_model=MODEL,original_parent_input_pins=parent_pins,old_missing_proof_observation_unchanged=True,model_only=True,native_qualification=False,aggregate_resource_admission=False,prior_parent_model_reexecuted_by_this_reader=False)
