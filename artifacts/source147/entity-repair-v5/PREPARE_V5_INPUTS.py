"""Derive fresh v5 controls with the actual complete current entity observation."""
import ast,hashlib,json,pathlib,shutil
ROOT=pathlib.Path(__file__).resolve().parent
V4=pathlib.Path('/workspace/heptatorch-source147-profile-repair-v4')
T4=pathlib.Path('/tmp/heptatorch-source147-profile-repair-v4')
T5=pathlib.Path('/tmp/heptatorch-source147-entity-repair-v5')
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def once(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
def main():
 (ROOT/'inputs').mkdir(exist_ok=True);T5.mkdir(exist_ok=True)
 shutil.copytree(V4/'inputs',ROOT/'inputs',dirs_exist_ok=True)
 if not(T5/'original-values').exists():shutil.copytree(T4/'original-values',T5/'original-values')
 controls=[dict(path=H+'/r56-current110-source147-controls-v4/'+p.name,**pin(p.read_bytes()))for p in sorted((T4/'derived-values/stage').iterdir())if p.is_file()]
 review=json.loads((V4/'actual-source/ALL13_COMPLETE_READBACK.json').read_bytes());assert review['all_whole_pins_verified']and review['complete_files']==13
 failure=[dict(path=r['path'],bytes=r['size'],sha256=r['sha256'])for r in review['files']]
 for name in ['ORIGINAL_MODEL_POSTCHECK_RECEIPT.json','original-model-postcheck.stderr.log']:
  failure.append(dict(path=H+'/r56-current110-source147-proposal-v4/'+name,**pin((V4/'proposal-source'/name).read_bytes())))
 actual=H+'/r56-current110-source147-actual-v4';members=sorted(r['path'][len(actual)+1:]for r in failure if r['path'].startswith(actual+'/'))
 previous=dict(controls=controls,failure=failure,actual_directory=actual,actual_members=members,source_job='1a2cb34457d-13a23-294b');assert len(controls)==27 and len(failure)==15 and len(members)==11
 (ROOT/'inputs/V4_COMPLETE_PREDECESSOR.json').write_bytes(enc(previous))
 O=ROOT/'actual-entity-observation';printed=json.loads(json.loads((O/'H_STREAMS_01.raw.json').read_bytes())['stdout']['text'])
 config=json.loads((O/'MODEL_ENTITY_BINDING.json').read_bytes())
 documents={k:printed[v]for k,v in [('configuration','configuration'),('custody','custody'),('inverse','whole_inverse'),('report','report'),('compressed','compressed')]}
 D=json.loads((V4/'actual-entity-diagnosis/REPORT.json').read_bytes());documents['diagnosis']=dict(path=H+'/r56-current110-source147-entity-diagnosis-v1/REPORT.json',**pin((V4/'actual-entity-diagnosis/REPORT.json').read_bytes()))
 R=json.loads((O/'REPORT.json').read_bytes());documents['controller']=R['controller']
 for key in ['original_creator','original_creator_request','original_creator_result']:documents[key]=R[key]
 observation=dict(documents=documents,actual_job='1a2cb49dc4b-13a23-2b8a',output=H+'/r56-current110-source147-current-entity-observation-v1',members=sorted(['MODEL300_CURRENT_ENTITY_CUSTODY.json','MODEL_ENTITY_BINDING.json','COMPLETE_ENTITY_REBINDING_INVERSE.json','REPORT.json','REPORT.json.zlib']),original1046=1046,original300=300,original276=276)
 (ROOT/'inputs/CURRENT_ENTITY_OBSERVATION.json').write_bytes(enc(observation));(ROOT/'inputs/CURRENT_ENTITY_CONFIGURATION.json').write_bytes(enc(config))
 s=(V4/'DERIVE_RETRY_ADDITION.py').read_text();s='V4_COMPLETE_PREDECESSOR='+repr(previous)+'\nCURRENT_ENTITY_OBSERVATION='+repr(observation)+'\nCURRENT_ENTITY_CONFIGURATION='+repr(config)+'\n'+s
 s=once(s,' meta("IO_BINDINGS.json",io)',' meta("MODEL_ENTITY_BINDING.json",CURRENT_ENTITY_CONFIGURATION)\n need(pin(stage["MODEL_ENTITY_BINDING.json"])==ident(CURRENT_ENTITY_OBSERVATION["documents"]["configuration"]),"entire actual current configuration bytes")\n io["model_relocation"]["configuration"]=dict(path=STAGE+"/MODEL_ENTITY_BINDING.json",**pin(stage["MODEL_ENTITY_BINDING.json"]))\n meta("IO_BINDINGS.json",io)')
 a='  v=parse(values["proofs/"+proofname]);need(v["after"]["whole_utf8"].encode()==old["stage/"+name],"complete predecessor metadata endpoint")'
 b='  if name=="MODEL_ENTITY_BINDING.json":\n   need("proofs/"+proofname not in values and pin(old["stage/"+name])==dict(bytes=1605,sha256="bc721710f02edd45c0eb732f214f581e79ab0b7af9ae801e46f7ad2ba90bcde1"),"exact untouched original entity configuration")\n   v=dict(schema="heptatorch.current-entity-configuration-complete-inverse.v1",before=dict(pin(old["stage/"+name]),whole_utf8=old["stage/"+name].decode()),after=dict(pin(old["stage/"+name]),whole_utf8=old["stage/"+name].decode()))\n  else:v=parse(values["proofs/"+proofname])\n  need(v["after"]["whole_utf8"].encode()==old["stage/"+name],"complete predecessor metadata endpoint")'
 s=once(s,a,b)
 s=once(s,'"heptatorch-r56-current110-source147-full-source-v4"','"heptatorch-r56-current110-source147-full-source-v5"')
 s=once(s,'+V3_COMPLETE_PREDECESSOR["controls"]+V3_COMPLETE_PREDECESSOR["failure"]','+V3_COMPLETE_PREDECESSOR["controls"]+V3_COMPLETE_PREDECESSOR["failure"]+V4_COMPLETE_PREDECESSOR["controls"]+V4_COMPLETE_PREDECESSOR["failure"]+list(CURRENT_ENTITY_OBSERVATION["documents"].values())')
 s=once(s,' values["metadata/INSTALL_SPEC.json"]=enc(spec)',' spec["previous_source147_v4_failure"]=copy.deepcopy(V4_COMPLETE_PREDECESSOR)\n spec["closed_directories"][H+"/r56-current110-source147-controls-v4"]=sorted(stage)\n spec["closed_directories"][V4_COMPLETE_PREDECESSOR["actual_directory"]]=V4_COMPLETE_PREDECESSOR["actual_members"]\n spec["current_entity_observation"]=copy.deepcopy(CURRENT_ENTITY_OBSERVATION)\n spec["closed_directories"][CURRENT_ENTITY_OBSERVATION["output"]]=CURRENT_ENTITY_OBSERVATION["members"]\n values["metadata/INSTALL_SPEC.json"]=enc(spec)')
 s=s.replace('retry_v4_complete_metadata_inverse','retry_v5_complete_metadata_inverse').replace('exact-profile-retry-derivation.v4','exact-entity-retry-derivation.v5')
 s=once(s,'previous_source147_v3=V3_COMPLETE_PREDECESSOR,','previous_source147_v3=V3_COMPLETE_PREDECESSOR,previous_source147_v4=V4_COMPLETE_PREDECESSOR,current_entity_observation=CURRENT_ENTITY_OBSERVATION,\n  entity_configuration_changed_fields=["copy_custody"],all_original300_276_and_nine_fields_preserved=True,observed_historical_copy_event=False,historical_entity_change_cause=None,')
 s+='''
 v4=spec["previous_source147_v4_failure"];need(v4==V4_COMPLETE_PREDECESSOR,"entire exact original v4 failure and all27 controls")
 v4raw={r["path"]:bind(r)for r in v4["failure"]};actual=v4["actual_directory"];proposal=H+"/r56-current110-source147-proposal-v4"
 report=parse(v4raw[proposal+"/REPORT.json"]);inventory=parse(v4raw[actual+"/ALL_ARTIFACTS.json"])
 need(report["status"]=="FAIL_CURRENT_C8FD_FULL_PHYSICAL_SOURCE_AND_ORIGINAL_POPULATIONS"and report["error"]["message"]=="complete original result verification with explicit source/destination entity relation"and report["full_SOURCE_admission"]is None,"actual complete v4 first error preserved")
 need(inventory["count"]==len(inventory["files"])==9 and inventory["bytes"]==sum(r["bytes"]for r in inventory["files"].values()),"all original v4 failed receipts retained")
 for name,r in inventory["files"].items():need(r==dict(path=actual+"/"+name,**pin(v4raw[actual+"/"+name])),"whole v4 failed artifact")
 child=parse(v4raw[proposal+"/ORIGINAL_MODEL_POSTCHECK_RECEIPT.json"]);stderr=v4raw[proposal+"/original-model-postcheck.stderr.log"]
 need(child["exit_code"]==1 and child["stderr"]==dict(path=proposal+"/original-model-postcheck.stderr.log",**pin(stderr))and b"original destination entity before every delegated full read"in stderr,"exact actual unchanged original postcheck entity failure")
'''
 s+='\n'+(ROOT/'VERIFY_CURRENT_ENTITY_ADDITION.py').read_text();ast.parse(s);(ROOT/'DERIVE_RETRY_ADDITION.py').write_text(s)
 p=(V4/'PREPARE_RETRY_V4.py').read_text().replace('heptatorch-source147-profile-repair-v4','heptatorch-source147-entity-repair-v5').replace('MATERIALIZE_SOURCE147.v4','MATERIALIZE_SOURCE147.v5').replace('MATERIALIZATION_REQUEST.v4','MATERIALIZATION_REQUEST.v5').replace('source147-v4.','source147-v5.').replace("'-v4\"'","'-v5\"'").replace('materialize-profile-retry-v4','materialize-entity-retry-v5').replace('inverse.v4','inverse.v5').replace('delta.v4','delta.v5').replace('delivery.v4','delivery.v5')
 p=once(p,"'  verify_previous_source147_failure(bind,spec)\\n  query=parse(bind(spec[\"query_materialization_report\"]))'","'  verify_previous_source147_failure(bind,spec)\\n  verify_current_entity_observation(bind,spec,inputs)\\n  query=parse(bind(spec[\"query_materialization_report\"]))'")
 ast.parse(p);(ROOT/'PREPARE_RETRY_V5.py').write_text(p)
 t=(V4/'TEST_RETRY_V4.py').read_text().replace('heptatorch-source147-profile-repair-v4','heptatorch-source147-entity-repair-v5').replace('MATERIALIZE_SOURCE147.v4','MATERIALIZE_SOURCE147.v5').replace('MATERIALIZATION_REQUEST.v4','MATERIALIZATION_REQUEST.v5').replace('checks.v4','checks.v5');(ROOT/'TEST_RETRY_V5.py').write_text(t)
 print(json.dumps(dict(v4_controls=27,v4_failed_originals=15,current_observation_inputs=len(documents),current_configuration=pin(enc(config)),helper=pin(s.encode()),unit='original followupv2 binding preserved'),sort_keys=True))
if __name__=='__main__':main()
