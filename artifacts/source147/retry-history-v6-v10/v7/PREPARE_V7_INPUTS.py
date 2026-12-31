"""Retain the actual parent binding; remove only two undeclared diagnostic calls."""
import ast,hashlib,json,pathlib,shutil
ROOT=pathlib.Path(__file__).resolve().parent
V6=pathlib.Path('/tmp/heptatorch-source147-query-context-repair-v6/working')
T6=V6.parent;T7=ROOT.parent
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def once(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
def main():
 shutil.copytree(V6/'inputs',ROOT/'inputs',dirs_exist_ok=True)
 if not(T7/'original-values').exists():shutil.copytree(T6/'original-values',T7/'original-values')
 controls=[dict(path=H+'/r56-current110-source147-controls-v6/'+p.name,**pin(p.read_bytes()))for p in sorted((T6/'derived-values/stage').iterdir())if p.is_file()]
 checked=json.loads((V6/'actual-source/ALL13_COMPLETE_READBACK.json').read_bytes());assert checked['all_whole_pins_verified']and checked['complete_files']==13
 failure=[dict(path=r['path'],bytes=r['size'],sha256=r['sha256'])for r in checked['files']];actual=H+'/r56-current110-source147-actual-v6'
 previous=dict(controls=controls,failure=failure,actual_directory=actual,actual_members=sorted(r['path'][len(actual)+1:]for r in failure if r['path'].startswith(actual+'/')),source_job='1a2cb7508b3-13a23-30f4')
 assert len(controls)==27 and len(failure)==13 and len(previous['actual_members'])==11
 (ROOT/'inputs/V6_COMPLETE_PREDECESSOR.json').write_bytes(enc(previous))
 s='V6_COMPLETE_PREDECESSOR='+repr(previous)+'\n'+(V6/'DERIVE_RETRY_ADDITION.py').read_text()
 for name in ['parent_query_context_verified_before_release','parent_query_context_released']:
  s=once(s,r'\n  memory_mark("'+name+'")','')
 s=once(s,'"heptatorch-r56-current110-source147-full-source-v6"','"heptatorch-r56-current110-source147-full-source-v7"')
 s=once(s,'+V5_COMPLETE_PREDECESSOR["controls"]+V5_COMPLETE_PREDECESSOR["failure"]','+V5_COMPLETE_PREDECESSOR["controls"]+V5_COMPLETE_PREDECESSOR["failure"]+V6_COMPLETE_PREDECESSOR["controls"]+V6_COMPLETE_PREDECESSOR["failure"]')
 s=once(s,' values["metadata/INSTALL_SPEC.json"]=enc(spec)',' spec["previous_source147_v6_failure"]=copy.deepcopy(V6_COMPLETE_PREDECESSOR)\n spec["closed_directories"][H+"/r56-current110-source147-controls-v6"]=sorted(stage)\n spec["closed_directories"][V6_COMPLETE_PREDECESSOR["actual_directory"]]=V6_COMPLETE_PREDECESSOR["actual_members"]\n values["metadata/INSTALL_SPEC.json"]=enc(spec)')
 s=s.replace('retry_v6_complete_metadata_inverse','retry_v7_complete_metadata_inverse').replace('exact-query-context-retry-derivation.v6','exact-query-context-lifetime-retry-derivation.v7')
 s=once(s,'previous_source147_v5=V5_COMPLETE_PREDECESSOR,','previous_source147_v5=V5_COMPLETE_PREDECESSOR,previous_source147_v6=V6_COMPLETE_PREDECESSOR,\n   original_fixed_six_memory_observations_byte_identical=True,no_new_diagnostic_call_or_whitelist_entry=True,')
 marker='\ndef verify_current_entity_observation(';at=s.index(marker)
 s=s[:at]+'''
 v6=spec["previous_source147_v6_failure"];need(v6==V6_COMPLETE_PREDECESSOR,"entire exact v6 failure and all27 controls")
 v6raw={r["path"]:bind(r)for r in v6["failure"]};actual=v6["actual_directory"];proposal=H+"/r56-current110-source147-proposal-v6"
 report=parse(v6raw[proposal+"/REPORT.json"]);inventory=parse(v6raw[actual+"/ALL_ARTIFACTS.json"])
 need(report["status"]=="FAIL_CURRENT_C8FD_FULL_PHYSICAL_SOURCE_AND_ORIGINAL_POPULATIONS"and report["error"]["message"]=="fixed side-only memory observation"and report["full_SOURCE_admission"]is None,"actual complete v6 first error preserved")
 need('memory_mark("parent_query_context_verified_before_release")'in report["error"]["traceback"],"exact actual diagnostic failure following original parent verification")
 need(report["HIA_interpreter_executed"]is True and report["model_replayed"]is True and report["full_original_semantic_core_reexecuted"]is True and report["pending_historical_semantic_groups"]==[],"actual complete v6 groups without transferred SOURCE qualification")
 need(inventory["count"]==len(inventory["files"])==9 and inventory["bytes"]==sum(r["bytes"]for r in inventory["files"].values()),"all original v6 failed receipts retained")
 for name,r in inventory["files"].items():need(r==dict(path=actual+"/"+name,**pin(v6raw[actual+"/"+name])),"whole v6 failed artifact")
'''+s[at:]
 ast.parse(s);(ROOT/'DERIVE_RETRY_ADDITION.py').write_text(s)
 p=(V6/'PREPARE_RETRY_V6.py').read_text().replace('heptatorch-source147-query-context-repair-v6','heptatorch-source147-query-lifetime-repair-v7').replace('MATERIALIZE_SOURCE147.v6','MATERIALIZE_SOURCE147.v7').replace('MATERIALIZATION_REQUEST.v6','MATERIALIZATION_REQUEST.v7').replace('source147-v6.','source147-v7.').replace("'-v6\"'","'-v7\"'").replace('materialize-query-context-retry-v6','materialize-query-lifetime-retry-v7').replace('inverse.v6','inverse.v7').replace('delta.v6','delta.v7').replace('delivery.v6','delivery.v7')
 ast.parse(p);(ROOT/'PREPARE_RETRY_V7.py').write_text(p)
 t=(V6/'TEST_RETRY_V6.py').read_text().replace('heptatorch-source147-query-context-repair-v6','heptatorch-source147-query-lifetime-repair-v7').replace('MATERIALIZE_SOURCE147.v6','MATERIALIZE_SOURCE147.v7').replace('MATERIALIZATION_REQUEST.v6','MATERIALIZATION_REQUEST.v7').replace('checks.v6','checks.v7');(ROOT/'TEST_RETRY_V7.py').write_text(t)
 t=(V6/'TEST_QUERY_CONTEXT_LIFETIME.py').read_text()
 extra=''' main_before=next(n for n in ast.parse((ROOT.parent/'original-values/stage/SOURCE_CURRENT.py').read_bytes()).body if isinstance(n,ast.FunctionDef)and n.name=='main')
 def memory_calls(n):return [ast.dump(x,include_attributes=False)for x in ast.walk(n)if isinstance(x,ast.Call)and isinstance(x.func,ast.Name)and x.func.id=='memory_mark']
 assert memory_calls(fn)==memory_calls(main_before)and len(memory_calls(fn))==6
 checks.append(dict(name='all_six_original_fixed_memory_calls_exactly_unchanged',pass_=True))
 current_main=ast.get_source_segment(source.decode(),fn)
 original_source=(ROOT.parent/'original-values/stage/SOURCE_CURRENT.py').read_text();original_main=ast.get_source_segment(original_source,main_before)
 assert current_main.replace('  AIIO.bind_current_query_context(physical_context)\\n','').replace('  AIIO.ci147_query_context=None\\n','')==original_main
 checks.append(dict(name='entire_original_main_restored_by_only_two_context_lifetime_statements',pass_=True))
'''
 t=once(t," out=dict(schema='heptatorch.source147.query-context-production-lifetime-tests.v1'",extra+" out=dict(schema='heptatorch.source147.query-context-production-lifetime-tests.v1'")
 ast.parse(t);(ROOT/'TEST_QUERY_CONTEXT_LIFETIME.py').write_text(t)
 print(json.dumps(dict(prior_controls=27,prior_failed_originals=13,removed_only_two_undeclared_diagnostic_calls=True,original_six_memory_observations_and_whitelist_retained=True),sort_keys=True))
if __name__=='__main__':main()
