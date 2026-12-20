"""Replay the three original selected-driver stages without changing their ledger."""
import hashlib,json,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(ok,message):
    if not ok:raise ValueError("actual typed-ReLU lineage: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(raw):return dict(bytes=len(raw),sha256=sha(raw))
def replay(historical,current,record):
    need(sha(historical)==record["original_sha256"]and sha(current)==record["derived_sha256"],
         "complete historical and actual selected driver")
    need(len(record["stages"])==3,"all three existing producer stages")
    value=historical;proof=[]
    for stage in record["stages"]:
        need(stage["whole_file_inverse_exact"]is True and stage["native_execution_performed"]is False,
             "original complete source-only stage")
        need(sha(value)==stage["original_sha256"],"exact complete stage input")
        before=value
        for edit in stage["replacements"]:
            a,b=edit["before"].encode(),edit["after"].encode();count=edit["count"]
            need(type(count)is int and count>0 and a!=b and value.count(a)==count,"all original forward anchors")
            value=value.replace(a,b,count)
        need(sha(value)==stage["derived_sha256"],"exact complete stage output")
        reverse=value
        for edit in reversed(stage["replacements"]):
            a,b=edit["before"].encode(),edit["after"].encode();count=edit["count"]
            need(reverse.count(b)==count,"all original inverse anchors")
            reverse=reverse.replace(b,a,count)
        need(reverse==before,"entire original stage restored")
        proof.append(dict(original=pin(before),derived=pin(value),edits=len(stage["replacements"]),
                          whole_forward_and_reverse=True))
    need(value==current,"actual selected driver including all pre-existing control successors")
    reverse=current
    for stage in reversed(record["stages"]):
        need(sha(reverse)==stage["derived_sha256"],"reverse complete output identity")
        for edit in reversed(stage["replacements"]):
            a,b=edit["before"].encode(),edit["after"].encode();count=edit["count"]
            need(reverse.count(b)==count,"whole-chain inverse anchors")
            reverse=reverse.replace(b,a,count)
        need(sha(reverse)==stage["original_sha256"],"reverse complete input identity")
    need(reverse==historical,"entire three-stage historical driver restored")
    return dict(stages=proof,historical=pin(historical),selected=pin(current),
                complete_chain_forward_and_reverse=True)
def verify(inputs,repository,current):
    origin=json.loads(inputs.bind(HERE/"lineage-origin.json"))
    path=Path(repository)/"tools/current_runtime/successor_admission/derivations.json"
    need(str(path)==origin["path"],"original unchanged producer ledger path")
    raw=inputs.bind(path,origin["sha256"])
    need(len(raw)==origin["bytes"]and stat.S_IMODE(path.stat().st_mode)==origin["mode"],
         "entire original producer ledger bytes and mode")
    ledger=json.loads(raw);need(len(ledger["files"])==origin["original_files"]==52,"all original ledger members")
    selected=ledger["files"][origin["selected_path"]]
    record=json.loads(inputs.bind(HERE/"lineage-record.json"))
    need(selected==record,"whole selected record with original exact integer words and proofs")
    historical=inputs.bind(HERE/"basis/basis-historical-typed-relu.py",record["original_sha256"])
    result=replay(historical,current,record)
    return dict(result,original_ledger=origin,selected_record=pin(inputs.bind(HERE/"lineage-record.json")))
