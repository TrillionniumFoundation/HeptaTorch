import hashlib,importlib.util,json
from pathlib import Path
BASE=Path(__file__).resolve().parent
OUT=Path("/tmp/heptatorch_root_v334_formal_source")
spec=importlib.util.spec_from_file_location("original2077checker",BASE/"check-complete.py");c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
a=json.loads((BASE/"assembled/actual-source.json").read_bytes());report=json.loads((OUT/"report.json").read_bytes());rows={};changed=[]
for name,prior in a["files"].items():
    raw,record=c.stable(OUT/name)
    if name!="report.json":assert record==report["complete_output_inventory"][name]
    same=raw==prior["text"].encode();row={"record":record,"same_body_as_original48":same}
    if not same:row["text"]=raw.decode();changed.append(name)
    restored=prior["text"].encode()if same else row["text"].encode()
    assert restored==raw and c.pin(restored)=={k:record[k]for k in ("bytes","sha256","git_blob_sha1")}
    rows[name]=row
assert len(rows)==48 and len(report["bound_input_inventory"])==28
result={"schema":"heptatorch.root2077.complete-fresh48-body-delta.v1","original_complete48_carrier":c.pin((BASE/"assembled/actual-source.json").read_bytes()),"fresh_root":str(OUT),"source":report["source"],"files":rows,"complete_fresh48_bodies_reconstructed":True,"changed_body_names":changed,"shared_original_body_count":48-len(changed),"historical_physical_records_preserved":True,"restored_inodes_not_claimed_original":True,"source_report":c.pin((OUT/"report.json").read_bytes())}
raw=(json.dumps(result,indent=2,sort_keys=True)+"\n").encode()
with(BASE/"root-fresh48-delta.json").open("xb")as f:f.write(raw)
print(json.dumps({"status":"PASS_COMPLETE_FRESH48_BODY_CUSTODY","result":c.pin(raw),"shared":48-len(changed),"changed":changed},sort_keys=True))
