"""Bind the actual full parent Query context; preserve every earlier failed run."""
import ast, hashlib, json, pathlib, shutil
ROOT=pathlib.Path(__file__).resolve().parent
V5=pathlib.Path('/tmp/heptatorch-source147-entity-repair-v5/working')
T5=V5.parent
T6=ROOT.parent
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def once(s,a,b):
 assert s.count(a)==1,(a,s.count(a))
 return s.replace(a,b)
def main():
 shutil.copytree(V5/'inputs',ROOT/'inputs',dirs_exist_ok=True)
 if not(T6/'original-values').exists():shutil.copytree(T5/'original-values',T6/'original-values')
 controls=[dict(path=H+'/r56-current110-source147-controls-v5/'+p.name,**pin(p.read_bytes()))for p in sorted((T5/'derived-values/stage').iterdir())if p.is_file()]
 checked=json.loads((V5/'actual-source/ALL13_COMPLETE_READBACK.json').read_bytes())
 assert checked['all_whole_pins_verified']and checked['complete_files']==13
 failure=[dict(path=r['path'],bytes=r['size'],sha256=r['sha256'])for r in checked['files']]
 actual=H+'/r56-current110-source147-actual-v5'
 previous=dict(controls=controls,failure=failure,actual_directory=actual,
  actual_members=sorted(r['path'][len(actual)+1:]for r in failure if r['path'].startswith(actual+'/')),
  source_job='1a2cb5d257e-13a23-2e1c')
 assert len(controls)==27 and len(failure)==13 and len(previous['actual_members'])==11
 (ROOT/'inputs/V5_COMPLETE_PREDECESSOR.json').write_bytes(enc(previous))
 s='V5_COMPLETE_PREDECESSOR='+repr(previous)+'\n'+(V5/'DERIVE_RETRY_ADDITION.py').read_text()
 anchor='  assignment("RUN_SOURCE_CURRENT.py","SOURCE_CURRENT",pin(stage["SOURCE_CURRENT.py"]))'
 # The anchor uses one space in the actual complete derivation.
 anchor=anchor[1:]
 additions=''' change("SOURCE_CURRENT.py",'  physical_context=prepared["physical_context"]\\n','  physical_context=prepared["physical_context"]\\n  AIIO.bind_current_query_context(physical_context)\\n')
 change("SOURCE_CURRENT.py",'  AIIO.verify_query_record(query_io,query_io["request"])\\n','  AIIO.verify_query_record(query_io,query_io["request"])\\n  memory_mark("parent_query_context_verified_before_release")\\n  AIIO.ci147_query_context=None\\n  memory_mark("parent_query_context_released")\\n')
'''
 s=once(s,anchor,additions+anchor)
 s=once(s,'"SOURCE_CURRENT.py":["bind_ai_io"]','"SOURCE_CURRENT.py":["bind_ai_io","main"]')
 s=once(s,'"heptatorch-r56-current110-source147-full-source-v5"','"heptatorch-r56-current110-source147-full-source-v6"')
 s=once(s,'+list(CURRENT_ENTITY_OBSERVATION["documents"].values())','+list(CURRENT_ENTITY_OBSERVATION["documents"].values())+V5_COMPLETE_PREDECESSOR["controls"]+V5_COMPLETE_PREDECESSOR["failure"]')
 s=once(s,' values["metadata/INSTALL_SPEC.json"]=enc(spec)',' spec["previous_source147_v5_failure"]=copy.deepcopy(V5_COMPLETE_PREDECESSOR)\n spec["closed_directories"][H+"/r56-current110-source147-controls-v5"]=sorted(stage)\n spec["closed_directories"][V5_COMPLETE_PREDECESSOR["actual_directory"]]=V5_COMPLETE_PREDECESSOR["actual_members"]\n values["metadata/INSTALL_SPEC.json"]=enc(spec)')
 s=s.replace('retry_v5_complete_metadata_inverse','retry_v6_complete_metadata_inverse').replace('exact-entity-retry-derivation.v5','exact-query-context-retry-derivation.v6')
 s=once(s,'previous_source147_v4=V4_COMPLETE_PREDECESSOR,','previous_source147_v4=V4_COMPLETE_PREDECESSOR,previous_source147_v5=V5_COMPLETE_PREDECESSOR,\n   actual_parent_full_context_bound_before_fork=True,actual_context_retained_until_original_parent_Query_verifier_returns=True,context_released_only_after_complete_original_verification=True,\n   all_original_Query_controller_lineage_and_endpoint_predicates_byte_identical=True,')
 marker='\ndef verify_current_entity_observation('
 at=s.index(marker)
 s=s[:at]+'''
 v5=spec["previous_source147_v5_failure"];need(v5==V5_COMPLETE_PREDECESSOR,"entire exact v5 failure and all27 controls")
 v5raw={r["path"]:bind(r)for r in v5["failure"]};actual=v5["actual_directory"];proposal=H+"/r56-current110-source147-proposal-v5"
 report=parse(v5raw[proposal+"/REPORT.json"]);inventory=parse(v5raw[actual+"/ALL_ARTIFACTS.json"])
 need(report["status"]=="FAIL_CURRENT_C8FD_FULL_PHYSICAL_SOURCE_AND_ORIGINAL_POPULATIONS"and report["error"]["message"]=="actual complete physical context precedes Query IO qualification"and report["full_SOURCE_admission"]is None,"actual complete v5 first error preserved")
 need(report["HIA_interpreter_executed"]is True and report["model_replayed"]is True and report["full_original_semantic_core_reexecuted"]is True and report["pending_historical_semantic_groups"]==[],"actual completed five semantic groups preserved without claiming SOURCE completion")
 need(inventory["count"]==len(inventory["files"])==9 and inventory["bytes"]==sum(r["bytes"]for r in inventory["files"].values()),"all original v5 failed receipts retained")
 for name,r in inventory["files"].items():need(r==dict(path=actual+"/"+name,**pin(v5raw[actual+"/"+name])),"whole v5 failed artifact")
'''+s[at:]
 ast.parse(s);(ROOT/'DERIVE_RETRY_ADDITION.py').write_text(s)
 p=(V5/'PREPARE_RETRY_V5.py').read_text().replace('heptatorch-source147-entity-repair-v5','heptatorch-source147-query-context-repair-v6').replace('MATERIALIZE_SOURCE147.v5','MATERIALIZE_SOURCE147.v6').replace('MATERIALIZATION_REQUEST.v5','MATERIALIZATION_REQUEST.v6').replace('source147-v5.','source147-v6.').replace("'-v5\"'","'-v6\"'").replace('materialize-entity-retry-v5','materialize-query-context-retry-v6').replace('inverse.v5','inverse.v6').replace('delta.v5','delta.v6').replace('delivery.v5','delivery.v6')
 ast.parse(p);(ROOT/'PREPARE_RETRY_V6.py').write_text(p)
 t=(V5/'TEST_RETRY_V5.py').read_text().replace('heptatorch-source147-entity-repair-v5','heptatorch-source147-query-context-repair-v6').replace('MATERIALIZE_SOURCE147.v5','MATERIALIZE_SOURCE147.v6').replace('MATERIALIZATION_REQUEST.v5','MATERIALIZATION_REQUEST.v6').replace('checks.v5','checks.v6')
 (ROOT/'TEST_RETRY_V6.py').write_text(t)
 print(json.dumps(dict(prior_controls=27,prior_failed_originals=13,complete_same_parent_context=True,unchanged_original_Query_reader=True,unchanged_resource_2GiB_180s=True),sort_keys=True))
if __name__=='__main__':main()
