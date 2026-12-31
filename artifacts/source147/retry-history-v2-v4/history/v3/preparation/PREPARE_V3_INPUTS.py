"""Derive the next create-only SOURCE installer from the completed v2 evidence.

This only prepares exact code/metadata. It does not execute or qualify SOURCE.
"""
import ast, hashlib, json, pathlib, shutil

ROOT = pathlib.Path(__file__).resolve().parent
V2 = pathlib.Path('/workspace/heptatorch-source147-stage-repair-v2')
T2 = pathlib.Path('/tmp/heptatorch-source147-stage-repair-v2')
T3 = pathlib.Path('/tmp/heptatorch-source147-profile-repair-v3')
H = '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'

def pin(b):
    return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest())

def enc(v):
    return (json.dumps(v, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False)+'\n').encode()

def replace_once(text, a, b):
    assert text.count(a) == 1, (a, text.count(a))
    return text.replace(a, b)

def main():
    (ROOT/'inputs').mkdir(parents=True, exist_ok=True)
    for p in (V2/'inputs').iterdir():
        if p.is_file():
            shutil.copyfile(p, ROOT/'inputs'/p.name)
    T3.mkdir(exist_ok=True)
    if not (T3/'original-values').exists():
        shutil.copytree(T2/'original-values', T3/'original-values')
    oldstage = H+'/r56-current110-source147-controls-v2'
    actual = H+'/r56-current110-source147-actual-v2'
    proposal = H+'/r56-current110-source147-proposal-v2'
    predecessor_controls = [dict(path=oldstage+'/'+p.name, **pin(p.read_bytes()))
                            for p in sorted((T2/'derived-values/stage').iterdir()) if p.is_file()]
    assert len(predecessor_controls) == 27
    inventory = json.loads((V2/'actual-source/ALL_ARTIFACTS.json').read_bytes())
    failure = {actual+'/'+name: row for name, row in inventory['files'].items()}
    for name in ['HANDOFF.json', 'ALL_ARTIFACTS.json']:
        failure[actual+'/'+name] = dict(path=actual+'/'+name, **pin((V2/'actual-source'/name).read_bytes()))
    for name in ['REPORT.json', 'HANDOFF.json']:
        failure[proposal+'/'+name] = dict(path=proposal+'/'+name, **pin((V2/'proposal-source'/name).read_bytes()))
    assert len(failure) == 13
    for path, row in failure.items():
        local = V2/'actual-source'/path[len(actual)+1:] if path.startswith(actual+'/') else V2/'proposal-source'/path[len(proposal)+1:]
        assert row == dict(path=path, **pin(local.read_bytes()))
    constants = dict(controls=predecessor_controls, failure=[failure[p] for p in sorted(failure)],
                     actual_directory=actual, actual_members=sorted(list(inventory['files'])+['ALL_ARTIFACTS.json','HANDOFF.json']),
                     source_job='1a2cb163ab4-13a23-2686',
                     full_readback=pin((V2/'actual-source/ALL13_COMPLETE_READBACK.json').read_bytes()))
    (ROOT/'inputs/V2_COMPLETE_PREDECESSOR.json').write_bytes(enc(constants))
    s = (V2/'DERIVE_RETRY_ADDITION.py').read_text()
    s = replace_once(s, '# Exact current stage and complete587 byte-sum binding; no model computation changes.',
                     '# Exact current stage, complete587 binding, and PROFILE/index schema alignment; no model computation changes.\nV2_COMPLETE_PREDECESSOR='+repr(constants))
    s = replace_once(s, '"-followupv2.service"', '"-followupv3.service"')
    anchor = ' change("AI_SOURCE_IO.py","CI147_INPUT_ROOT="+repr(RETRY_OLD_INPUT),"CI147_INPUT_ROOT="+repr(INPUTROOT))'
    patch = ''' change("CURRENT_TARGET_INTEGRATION.py",'profile["source_counts"]==dict(functions=4470,blocks=44441,instructions=210404,external_calls=26562,units_planned=64)',
  'profile["source_counts"]==dict(functions=4470,blocks=44441,instructions=210404,units_planned=64) and {k:I[k] for k in K["counts"]}=={k:O[k] for k in K["counts"]}==K["counts"]')
 assignment("RUN_SOURCE_CURRENT.py","UNIT",RETRY_UNIT)
 assignment("CURRENT_SOURCE_SUPPORT.py","UNIT",RETRY_UNIT)
 pins=ast.literal_eval(next(n.value for n in ast.parse(stage["RUN_SOURCE_CURRENT.py"]).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="CONTROL_PINS" for t in n.targets)))
 pins["helper"]=pin(stage["CURRENT_TARGET_INTEGRATION.py"]);assignment("RUN_SOURCE_CURRENT.py","CONTROL_PINS",pins)
'''
    s = replace_once(s, anchor, patch+anchor)
    s = replace_once(s, ' meta("CURRENT_STATIC_REQUEST.json",retry_relocate(parse(stage["CURRENT_STATIC_REQUEST.json"])))',
        ' static=retry_relocate(parse(stage["CURRENT_STATIC_REQUEST.json"]));static["helper"]=dict(path=STAGE+"/CURRENT_TARGET_INTEGRATION.py",**pin(stage["CURRENT_TARGET_INTEGRATION.py"]));meta("CURRENT_STATIC_REQUEST.json",static)')
    s = replace_once(s, ' ci=retry_relocate(parse(stage["CURRENT_INPUTS.json"]))',
        ' ci=retry_relocate(parse(stage["CURRENT_INPUTS.json"]));ci["modules"]["helper"]=dict(path=STAGE+"/CURRENT_TARGET_INTEGRATION.py",**pin(stage["CURRENT_TARGET_INTEGRATION.py"]))')
    s = replace_once(s, ' run=retry_relocate(parse(stage["RUN_SOURCE_INPUTS.json"]));',
        ' run=retry_relocate(parse(stage["RUN_SOURCE_INPUTS.json"]));run["stage"]["unit"]=RETRY_UNIT;')
    s = replace_once(s, '  proofname=name+".whole_inverse.json";',
        '  proofname="STATIC_HELPER_WHOLE_INVERSE.json" if name=="CURRENT_TARGET_INTEGRATION.py" else name+".whole_inverse.json";')
    s = s.replace('retry_v2_complete_metadata_inverse','retry_v3_complete_metadata_inverse')
    s = replace_once(s, '"heptatorch-r56-current110-source147-full-source-v2"', '"heptatorch-r56-current110-source147-full-source-v3"')
    s = replace_once(s, ']+list(RETRY_FAILURE.values())', ']+list(RETRY_FAILURE.values())+V2_COMPLETE_PREDECESSOR["controls"]+V2_COMPLETE_PREDECESSOR["failure"]')
    s = replace_once(s, ' values["metadata/INSTALL_SPEC.json"]=enc(spec)',
        ' spec["previous_source147_v2_failure"]=copy.deepcopy(V2_COMPLETE_PREDECESSOR)\n spec["closed_directories"][H+"/r56-current110-source147-controls-v2"]=sorted(stage)\n spec["closed_directories"][V2_COMPLETE_PREDECESSOR["actual_directory"]]=V2_COMPLETE_PREDECESSOR["actual_members"]\n values["metadata/INSTALL_SPEC.json"]=enc(spec)')
    s = replace_once(s, '"RUN_SOURCE_CURRENT.py":["bind_inputs","bind_ai_io"]}',
        '"RUN_SOURCE_CURRENT.py":["bind_inputs","bind_ai_io"],"CURRENT_TARGET_INTEGRATION.py":["ci147_canonical_metadata"]}')
    s = replace_once(s, 'schema="heptatorch.current110.source147.exact-retry-derivation.v2"',
        'schema="heptatorch.current110.source147.exact-profile-retry-derivation.v3"')
    s = replace_once(s, '  previous_source147_failure=RETRY_FAILURE,',
        '  previous_source147_failure=RETRY_FAILURE,previous_source147_v2=V2_COMPLETE_PREDECESSOR,\n  PROFILE_exact_four_counts_and_both_indices_exact_five_counts=True,external_calls_26562_preserved=True,\n  all110_HIA_members_and_PROFILE_and_physical_gate_unmodified=True,')
    s += '''
 v2=spec["previous_source147_v2_failure"];need(v2==V2_COMPLETE_PREDECESSOR,"complete exact actual v2 failure and all27 predecessor controls")
 original={row["path"]:bind(row)for row in v2["failure"]}
 actual=v2["actual_directory"];proposal=H+"/r56-current110-source147-proposal-v2"
 inventory=parse(original[actual+"/ALL_ARTIFACTS.json"])
 need(inventory["count"]==len(inventory["files"])==9 and inventory["bytes"]==sum(r["bytes"]for r in inventory["files"].values())==19410,"whole exact failed v2 receipt population")
 for name,row in inventory["files"].items():need(row==dict(path=actual+"/"+name,**pin(original[actual+"/"+name])),"every original v2 failed artifact entire bytes")
 report=parse(original[proposal+"/REPORT.json"]);handoff=parse(original[proposal+"/HANDOFF.json"])
 need(report["status"]==handoff["status"]=="FAIL_CURRENT_C8FD_FULL_PHYSICAL_SOURCE_AND_ORIGINAL_POPULATIONS" and report["error"]["type"]=="AssertionError" and report["error"]["message"]=="all actual source147 counts","exact genuine source147 v2 schema failure")
 need(handoff["report"]==dict(path=proposal+"/REPORT.json",**pin(original[proposal+"/REPORT.json"])),"whole failed proposal report handoff")
 receipt=parse(original[actual+"/receipts/r56-current110-source147-ci-v1/RECEIPT.json"])
 need(receipt["exit_code"]==1 and receipt["output_complete"]is True and receipt["observation_check"]is True and receipt["supervisor_timeout"]is False and receipt["error"]is None and receipt["timeout_seconds"]==180 and receipt["memory_max_bytes"]==2147483648,"genuine non-timeout failed complete original SOURCE")
 need(receipt["unit"]=="heptatorch-r47-c188-r56-current110-source147-ci-v1-followupv2.service","exact old v2 unit retained distinct from new v3 unit")
 outer=parse(original[actual+"/FINAL_REPORT.json"])
 need(outer["status"]==expected and outer["full_SOURCE_admission"]is None and outer["native_executed"]is False,"failed SOURCE cannot transfer qualification")
'''
    ast.parse(s)
    (ROOT/'DERIVE_RETRY_ADDITION.py').write_text(s)
    p = (V2/'PREPARE_RETRY_V2.py').read_text()
    p = p.replace('heptatorch-source147-stage-repair-v2','heptatorch-source147-profile-repair-v3')
    p = p.replace('MATERIALIZE_SOURCE147.v2','MATERIALIZE_SOURCE147.v3').replace('MATERIALIZATION_REQUEST.v2','MATERIALIZATION_REQUEST.v3')
    p = p.replace('source147-v2.','source147-v3.').replace("'-v2\"'", "'-v3\"'")
    p = p.replace('materialize-retry-v2','materialize-profile-retry-v3')
    p = p.replace('inverse.v2','inverse.v3').replace('delta.v2','delta.v3').replace('delivery.v2','delivery.v3')
    ast.parse(p)
    (ROOT/'PREPARE_RETRY_V3.py').write_text(p)
    print(json.dumps(dict(v2_controls=27,v2_failed_files=13,derived_helper=pin(s.encode()),prepare=pin(p.encode())),sort_keys=True))

if __name__=='__main__':
    main()
