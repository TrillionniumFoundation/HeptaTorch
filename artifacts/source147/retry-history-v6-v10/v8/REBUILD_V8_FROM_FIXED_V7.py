"""Recreate the observed v8 derivation from frozen v7 bytes after executor loss."""
import ast,copy,hashlib,json,pathlib,types
ROOT=pathlib.Path(__file__).resolve().parent
V7=pathlib.Path('/tmp/heptatorch-source147-query-lifetime-repair-v7/working')
T7=V7.parent;T8=ROOT.parent
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def once(s,a,b):
 assert s.count(a)==1,(a[:150],s.count(a));return s.replace(a,b)
def save(path,b):
 path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists():assert path.read_bytes()==b,str(path)
 else:path.write_bytes(b)
def definition(s,name):return ast.get_source_segment(s,next(n for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)and n.name==name))
def main():
 original=(V7/'prepared/MATERIALIZE_SOURCE147.v7.py').read_bytes();s=original.decode()
 checked=json.loads((V7/'actual-source/ALL13_COMPLETE_READBACK.json').read_bytes())
 assert checked['all_whole_pins_verified']and checked['complete_files']==13 and checked['actual_inner_exit_code']==0 and checked['actual_outer_exit_code']==1
 controls=[dict(path=H+'/r56-current110-source147-controls-v7/'+p.name,**pin(p.read_bytes()))for p in sorted((T7/'derived-values/stage').iterdir())if p.is_file()]
 originals=[dict(path=f['path'],bytes=f['size'],sha256=f['sha256'])for f in checked['files']]
 static=json.loads((V7/'diagnosis/CURRENT_STATIC_VERIFICATION.json').read_bytes());info=json.loads((V7/'diagnosis/H_STATIC_BEFORE.raw.json').read_bytes())
 actual=H+'/r56-current110-source147-actual-v7'
 previous=dict(controls=controls,failure=originals,actual_directory=actual,actual_members=sorted(r['path'][len(actual)+1:]for r in originals if r['path'].startswith(actual+'/')),source_job='1a2cb9418a8-13a23-3473',
  complete_static_verification=dict(path=info['path'],bytes=info['size'],sha256=info['sha256']),complete_physical_gate=static['complete_current_physical_gate'])
 assert len(controls)==27 and len(originals)==13 and len(previous['actual_members'])==11
 save(ROOT/'inputs/V7_COMPLETE_PREDECESSOR.json',enc(previous))
 codec=(ROOT/'COMPLETE_PHYSICAL_TRANSFER.body.py').read_text();ast.parse(codec)
 for role in('controls','inputs','materialization','proposal','actual'):
  a='r56-current110-source147-'+role+'-v7';b='r56-current110-source147-'+role+'-v8'
  if a in s:s=once(s,a,b)
 for n in ast.parse(s).body:
  if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='AUDIT'for t in n.targets):
   text=ast.get_source_segment(s,n)
   if '-v7' in text:s=once(s,text,text.replace('-v7','-v8'))
 s='V7_COMPLETE_PREDECESSOR='+repr(previous)+'\nCOMPLETE_PHYSICAL_TRANSFER_BODY='+repr(codec)+'\n'+s
 injection='''
  helper=stage["CURRENT_TARGET_INTEGRATION.py"].decode()
  fn=[n for n in ast.parse(helper).body if isinstance(n,ast.FunctionDef)and n.name=="finalize_static_endpoint"][-1]
  before=ast.get_source_segment(helper,fn)
  a='  physical_proof=pack(put,Path(out)/"COMPLETE_CURRENT_PHYSICAL_GATE.json.zlib",physical_value)'
  a=a[1:]
  need(before.count(a)==1,"exact original complete physical proof producer")
  after=before.replace(a,a+'\\n physical_transfer=ci147_pack_complete_physical_transfer(put,Path(out)/"COMPLETE_CURRENT_PHYSICAL_TRANSFER.json.zlib",physical_value,physical_proof["decoded"])')
  a='   complete_current_physical_gate=physical_proof,complete_current_construction=construction_proof,'
  a=a[1:]
  need(after.count(a)==1,"exact physical proof fact binding")
  after=after.replace(a,a+'\\n  complete_current_physical_transfer=physical_transfer,')
  change("CURRENT_TARGET_INTEGRATION.py",before,after+'\\n\\n'+COMPLETE_PHYSICAL_TRANSFER_BODY.rstrip())
  change("RUN_SOURCE_CURRENT.py",' static_gate=packed(S,static["complete_current_physical_gate"])',
   ' static_gate=H.ci147_read_complete_physical_transfer(S.read,static["complete_current_physical_gate"],packed(S,static["complete_current_physical_transfer"]))')
'''
 injection='\n'.join(line[1:]if line.startswith(' ')else line for line in injection.split('\n'))
 marker=' pins=ast.literal_eval(next(n.value for n in ast.parse(stage["RUN_SOURCE_CURRENT.py"]).body'
 assert marker in s;s=once(s,marker,injection+marker)
 s=once(s,'"heptatorch-r56-current110-source147-full-source-v7"','"heptatorch-r56-current110-source147-full-source-v8"')
 s=once(s,'+V6_COMPLETE_PREDECESSOR["controls"]+V6_COMPLETE_PREDECESSOR["failure"]',
  '+V6_COMPLETE_PREDECESSOR["controls"]+V6_COMPLETE_PREDECESSOR["failure"]+V7_COMPLETE_PREDECESSOR["controls"]+V7_COMPLETE_PREDECESSOR["failure"]+[V7_COMPLETE_PREDECESSOR["complete_static_verification"],V7_COMPLETE_PREDECESSOR["complete_physical_gate"]["compressed"]]')
 marker=' values["metadata/INSTALL_SPEC.json"]=enc(spec)'
 s=once(s,marker,' spec["previous_source147_v7_failure"]=copy.deepcopy(V7_COMPLETE_PREDECESSOR)\n spec["closed_directories"][H+"/r56-current110-source147-controls-v7"]=sorted(stage)\n spec["closed_directories"][V7_COMPLETE_PREDECESSOR["actual_directory"]]=V7_COMPLETE_PREDECESSOR["actual_members"]\n'+marker)
 s=once(s,'"RUN_SOURCE_CURRENT.py":["bind_inputs","bind_ai_io"],"CURRENT_TARGET_INTEGRATION.py":["ci147_canonical_metadata"]',
  '"RUN_SOURCE_CURRENT.py":["bind_inputs","verify_current_construction","bind_ai_io"],"CURRENT_TARGET_INTEGRATION.py":["finalize_static_endpoint","ci147_canonical_metadata"]')
 s=s.replace('retry_v7_complete_metadata_inverse','retry_v8_complete_metadata_inverse').replace('exact-query-context-lifetime-retry-derivation.v7','exact-complete-physical-transport-derivation.v8')
 s=once(s,'previous_source147_v6=V6_COMPLETE_PREDECESSOR,','previous_source147_v6=V6_COMPLETE_PREDECESSOR,previous_source147_v7=V7_COMPLETE_PREDECESSOR,\n   complete_physical_transfer_body=pin(COMPLETE_PHYSICAL_TRANSFER_BODY.encode()),original_packed_reader_128MiB_unchanged=True,\n   original_full_physical_proof_retained=True,transfer_preserves_independent_mutable_occurrences=True,')
 marker='\ndef verify_current_entity_observation('
 at=s.index(marker)
 extra='''
 v7=spec["previous_source147_v7_failure"];need(v7==V7_COMPLETE_PREDECESSOR,"entire exact v7 outer failure, inner success and all27 controls")
 v7raw={r["path"]:bind(r)for r in v7["failure"]};actual=v7["actual_directory"];proposal=H+"/r56-current110-source147-proposal-v7"
 inner=parse(v7raw[proposal+"/REPORT.json"]);outer=parse(v7raw[actual+"/FINAL_REPORT.json"]);inventory=parse(v7raw[actual+"/ALL_ARTIFACTS.json"])
 need(inner["status"]=="PASS_CURRENT_C8FD_FULL_PHYSICAL_SOURCE_AND_ORIGINAL_POPULATIONS"and inner["full_SOURCE_admission"]=="PASS_ORIGINAL64_14_CURRENT4470_CLIENT_OWNER_ADJOINT_ALL_QUERY","actual complete v7 inner SOURCE result retained as an independently scoped result")
 need(outer["status"]=="FAIL_ACTUAL_CURRENT_C8FD_COMPLETE_SOURCE_AND_ORIGINAL_POPULATIONS"and outer["error"]["message"]=="bounded whole packed record"and outer["full_SOURCE_admission"]is None,"actual v7 outer failure remains unqualified")
 need(inventory["count"]==len(inventory["files"])==9 and inventory["bytes"]==sum(r["bytes"]for r in inventory["files"].values()),"all original v7 outer failed receipts retained")
 for name,r in inventory["files"].items():need(r==dict(path=actual+"/"+name,**pin(v7raw[actual+"/"+name])),"whole v7 outer failed artifact")
 static=parse(bind(v7["complete_static_verification"]))
 need(inner["current_static_verification"]==v7["complete_static_verification"]and static["complete_current_physical_gate"]==v7["complete_physical_gate"]
  and v7["complete_physical_gate"]["decoded"]==dict(bytes=352607283,sha256="ea16d754824d7445bbe21fcc6325bbbd93e4f43612e1eef2b5fb63eacb049ce5"),"exact full original v7 static physical proof retained without any changed limit")
'''
 s=s[:at]+extra+s[at:];ast.parse(s)
 assert pin(s.encode())==dict(bytes=134698,sha256='3187e24220ae43e3b2e88c80e4eeb17aabb132f61fa0da4afd6cae6d1bfec6de'),pin(s.encode())
 for n in ('read','put','file_row','stable_directory','inventory','fsync_directory','publish_directory','replay_inverse','decode_bundle','preflight','retry_definitions','retry_json_changes','retry_metadata_inverse','retry_relocate','retry_stage_cli_predicate','verify_current_entity_observation','main'):
  assert definition(original.decode(),n)==definition(s,n),n
 prepared=ROOT/'prepared';prepared.mkdir(exist_ok=True)
 controller=prepared/'MATERIALIZE_SOURCE147.v8.py';save(controller,s.encode())
 q=json.loads((V7/'prepared/MATERIALIZATION_REQUEST.v7.json').read_bytes())
 q['controller']=dict(path=H+'/r56-current110-source147-v8.MATERIALIZE.py',**pin(s.encode()))
 m=types.ModuleType('_derive_v8_only');m.__file__=q['controller']['path'];exec(compile(s,m.__file__,'exec'),m.__dict__)
 values={p.relative_to(T7/'original-values').as_posix():p.read_bytes()for p in(T7/'original-values').rglob('*')if p.is_file()};assert len(values)==88
 derived,review=m.derive_source147_retry(values,q);q['retry_derivation']=pin(m.enc(review));q['spec']=pin(derived['metadata/INSTALL_SPEC.json'])
 spec,preflight=m.preflight(derived,q)
 assert len(derived)==90
 assert pin(enc(q))==dict(bytes=18947,sha256='12b5278606979963a6ffba9d61783a7488155ba420d2291aaeb5d20dea3fc8b0'),pin(enc(q))
 for name,b in derived.items():save(T8/'derived-values'/name,b)
 for name,b in values.items():save(T8/'original-values'/name,b)
 for n in ('packed','verify_core_collection','verify_query_collection'):
  assert definition((T7/'derived-values/stage/RUN_SOURCE_CURRENT.py').read_text(),n)==definition(derived['stage/RUN_SOURCE_CURRENT.py'].decode(),n),n
 assert definition((T7/'derived-values/stage/SOURCE_CURRENT.py').read_text(),'main')==definition(derived['stage/SOURCE_CURRENT.py'].decode(),'main')
 save(prepared/'DERIVATION.json',m.enc(review));save(prepared/'PREFLIGHT.json',m.enc(preflight));save(prepared/'MATERIALIZATION_REQUEST.v8.json',enc(q))
 save(prepared/'SOURCE_EXECUTION_ARGS.json',derived['metadata/SOURCE_EXECUTION_ARGS.json'])
 launch=json.loads((V7/'prepared/MATERIALIZATION_LAUNCH.json').read_bytes());request=H+'/r56-current110-source147-v8.REQUEST.json'
 launch['args']=['-I','-S','-B',q['controller']['path'],'--request',request,'--request-sha256',pin(enc(q))['sha256']]
 launch['idempotency_key']='heptatorch-r56-current110-source147-materialize-physical-transfer-retry-v8';save(prepared/'MATERIALIZATION_LAUNCH.json',enc(launch))
 inverse=dict(schema='heptatorch.source147.complete-materializer-v7-to-v8-inverse.v1',before=dict(pin(original),whole_utf8=original.decode()),after=dict(pin(s.encode()),whole_utf8=s),all_original17_materializer_helper_definitions_equal=True,all_original_preflight_predicates_equal=True,original_packed_reader_and_Core_Query_collectors_equal=True,entire_v7_SOURCE_main_equal=True,full_SOURCE_admission=None,original32_admission=None)
 save(ROOT/'MATERIALIZER_V7_TO_V8_WHOLE_INVERSE.json',enc(inverse))
 test=pathlib.Path('/tmp/heptatorch-source147-query-context-repair-v6/working/TEST_RETRY_V6.py').read_text().replace('heptatorch-source147-query-context-repair-v6','heptatorch-source147-physical-transfer-repair-v8').replace('MATERIALIZE_SOURCE147.v6','MATERIALIZE_SOURCE147.v8').replace('MATERIALIZATION_REQUEST.v6','MATERIALIZATION_REQUEST.v8').replace('checks.v6','checks.v8');save(ROOT/'TEST_RETRY_V8.py',test.encode())
 print(json.dumps(dict(status='PASS_EXACT_PRE_DISCONNECTION_V8_CONTROLLER_AND_REQUEST_PINS_RECOVERED',controller=pin(s.encode()),request=pin(enc(q)),derived_members=len(derived),fixed_inputs=len(spec['fixed_inputs']),closed_directories=len(spec['closed_directories']),stage_files=27,source_process_started=False),sort_keys=True))
if __name__=='__main__':main()
