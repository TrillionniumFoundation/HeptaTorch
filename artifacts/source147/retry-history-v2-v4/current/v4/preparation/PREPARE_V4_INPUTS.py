"""Prepare fresh v4 roots while preserving the original complete unit binding."""
import ast,hashlib,json,pathlib,shutil
ROOT=pathlib.Path(__file__).resolve().parent
V3=pathlib.Path('/workspace/heptatorch-source147-profile-repair-v3')
T3=pathlib.Path('/tmp/heptatorch-source147-profile-repair-v3')
T4=pathlib.Path('/tmp/heptatorch-source147-profile-repair-v4')
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode()
def once(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
def main():
 (ROOT/'inputs').mkdir(parents=True,exist_ok=True);T4.mkdir(exist_ok=True)
 shutil.copytree(V3/'inputs',ROOT/'inputs',dirs_exist_ok=True)
 if not(T4/'original-values').exists():shutil.copytree(T3/'original-values',T4/'original-values')
 controls=[dict(path=H+'/r56-current110-source147-controls-v3/'+p.name,**pin(p.read_bytes()))for p in sorted((T3/'derived-values/stage').iterdir())if p.is_file()]
 actual=H+'/r56-current110-source147-actual-v3'
 failure=[dict(path=actual+'/'+name,**pin((V3/'actual-source'/name).read_bytes()))for name in ['ALL_ARTIFACTS.json','FINAL_REPORT.json','HANDOFF.json']]
 previous=dict(controls=controls,failure=failure,actual_directory=actual,actual_members=['ALL_ARTIFACTS.json','FINAL_REPORT.json','HANDOFF.json'],source_job='1a2cb23137e-13a23-27de')
 assert len(controls)==27 and len(failure)==3
 (ROOT/'inputs/V3_COMPLETE_PREDECESSOR.json').write_bytes(enc(previous))
 s=(V3/'DERIVE_RETRY_ADDITION.py').read_text()
 s='V3_COMPLETE_PREDECESSOR='+repr(previous)+'\n'+s
 s=once(s,'"-followupv3.service"','"-followupv2.service"')
 s=once(s,' assignment("RUN_SOURCE_CURRENT.py","UNIT",RETRY_UNIT)\n','')
 s=once(s,' assignment("CURRENT_SOURCE_SUPPORT.py","UNIT",RETRY_UNIT)\n','')
 s=once(s,'"heptatorch-r56-current110-source147-full-source-v3"','"heptatorch-r56-current110-source147-full-source-v4"')
 s=once(s,'+V2_COMPLETE_PREDECESSOR["controls"]+V2_COMPLETE_PREDECESSOR["failure"]','+V2_COMPLETE_PREDECESSOR["controls"]+V2_COMPLETE_PREDECESSOR["failure"]+V3_COMPLETE_PREDECESSOR["controls"]+V3_COMPLETE_PREDECESSOR["failure"]')
 s=once(s,' values["metadata/INSTALL_SPEC.json"]=enc(spec)',' spec["previous_source147_v3_failure"]=copy.deepcopy(V3_COMPLETE_PREDECESSOR)\n spec["closed_directories"][H+"/r56-current110-source147-controls-v3"]=sorted(stage)\n spec["closed_directories"][V3_COMPLETE_PREDECESSOR["actual_directory"]]=V3_COMPLETE_PREDECESSOR["actual_members"]\n values["metadata/INSTALL_SPEC.json"]=enc(spec)')
 s=s.replace('retry_v3_complete_metadata_inverse','retry_v4_complete_metadata_inverse').replace('exact-profile-retry-derivation.v3','exact-profile-retry-derivation.v4')
 s=once(s,'previous_source147_v2=V2_COMPLETE_PREDECESSOR,','previous_source147_v2=V2_COMPLETE_PREDECESSOR,previous_source147_v3=V3_COMPLETE_PREDECESSOR,\n  original_Core_Query_22asset_and_supervisor_unit_binding_preserved=True,dead_v2_unit_released_separately_with_complete_original_receipts=True,')
 s+='''
 v3=spec["previous_source147_v3_failure"];need(v3==V3_COMPLETE_PREDECESSOR,"entire exact original v3 failure and all27 controls")
 v3raw={r["path"]:bind(r)for r in v3["failure"]};actual=v3["actual_directory"]
 report=parse(v3raw[actual+"/FINAL_REPORT.json"]);handoff=parse(v3raw[actual+"/HANDOFF.json"]);inventory=parse(v3raw[actual+"/ALL_ARTIFACTS.json"])
 need(report["status"]==handoff["status"]==expected and report["error"]["type"]=="AssertionError" and report["error"]["message"]=="whole current five-group binding and physical runtime","genuine v3 prelaunch unit-binding failure retained")
 need(report["full_SOURCE_admission"]is None and report["HIA_interpreter_executed"]is False and report["model_replayed"]is False and report["native_executed"]is False,"no v3 SOURCE execution or inherited qualification")
 need(inventory["count"]==1 and inventory["files"]=={"FINAL_REPORT.json":dict(path=actual+"/FINAL_REPORT.json",**pin(v3raw[actual+"/FINAL_REPORT.json"]))} and inventory["bytes"]==len(v3raw[actual+"/FINAL_REPORT.json"]),"complete v3 single failed artifact population")
 need(handoff["report"]==inventory["files"]["FINAL_REPORT.json"],"whole actual v3 report handoff")
'''
 ast.parse(s);(ROOT/'DERIVE_RETRY_ADDITION.py').write_text(s)
 p=(V3/'PREPARE_RETRY_V3.py').read_text().replace('heptatorch-source147-profile-repair-v3','heptatorch-source147-profile-repair-v4').replace('MATERIALIZE_SOURCE147.v3','MATERIALIZE_SOURCE147.v4').replace('MATERIALIZATION_REQUEST.v3','MATERIALIZATION_REQUEST.v4').replace('source147-v3.','source147-v4.').replace("'-v3\"'","'-v4\"'").replace('materialize-profile-retry-v3','materialize-profile-retry-v4').replace('inverse.v3','inverse.v4').replace('delta.v3','delta.v4').replace('delivery.v3','delivery.v4')
 ast.parse(p);(ROOT/'PREPARE_RETRY_V4.py').write_text(p)
 t=(V3/'TEST_RETRY_V3.py').read_text().replace('heptatorch-source147-profile-repair-v3','heptatorch-source147-profile-repair-v4').replace('MATERIALIZE_SOURCE147.v3','MATERIALIZE_SOURCE147.v4').replace('MATERIALIZATION_REQUEST.v3','MATERIALIZATION_REQUEST.v4').replace('checks.v3','checks.v4');(ROOT/'TEST_RETRY_V4.py').write_text(t)
 t=(V3/'TEST_PROFILE_V3.py').read_text().replace('heptatorch-source147-profile-repair-v3/derived-values','heptatorch-source147-profile-repair-v4/derived-values').replace('MATERIALIZE_SOURCE147.v3','MATERIALIZE_SOURCE147.v4').replace('==2043','==2073').replace('==31','==33').replace('pure-checks.v3','pure-checks.v4')
 t=once(t,"        else:raise AssertionError(p)","        elif '/r56-current110-source147-actual-v3/'in p:local=pathlib.Path('/workspace/heptatorch-source147-profile-repair-v3/actual-source')/p.split('/r56-current110-source147-actual-v3/')[1]\n        else:raise AssertionError(p)")
 (ROOT/'TEST_PROFILE_V4.py').write_text(t)
 print(json.dumps(dict(v3_controls=27,v3_failed_originals=3,helper=pin(s.encode()),unit='original followupv2 binding preserved')))
if __name__=='__main__':main()
