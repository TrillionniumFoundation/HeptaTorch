"""Whole-source inverse admission for the offline single-gradient division80 reader."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import runpy
import sys

def need(ok,why):
    if not ok:raise ValueError(why)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def definitions(raw):
    text=raw.decode("utf-8");tree=ast.parse(text)
    return {n.name:"\n".join(text.splitlines()[n.lineno-1:n.end_lineno])+"\n"
            for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}

def encode(value):
    return (json.dumps(value,indent=2,sort_keys=True)+"\n").encode()

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--directory",type=Path,required=True)
    parser.add_argument("--config",type=Path,required=True)
    parser.add_argument("--config-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    need(not args.output.exists(),"fresh independent source admission")
    config_raw=args.config.read_bytes()
    need(pin(config_raw)["sha256"]==args.config_sha256,"complete original source-admission config")
    config=json.loads(config_raw)
    root=args.directory
    inputs={}
    for rel,want in config["inputs"].items():
        path=root/rel
        raw=path.read_bytes()
        need(pin(raw)==want,"whole frozen input "+rel)
        inputs[rel]=want
        if path.suffix==".py":ast.parse(raw)
    basis=root/"basis";reader=root/"reader"
    old_result=args.output.with_name(args.output.stem+"-original-parent.json")
    need(not old_result.exists(),"fresh complete original parent result")
    argv=sys.argv
    try:
        sys.argv=[str(basis/"admit_reader.py"),"--reader",str(basis),"--output",str(old_result)]
        runpy.run_path(str(basis/"admit_reader.py"),run_name="__main__")
    finally:sys.argv=argv
    old_report=json.loads(old_result.read_bytes())
    need(old_report["status"]=="PASS_COMPLETE_OFFLINE_READER_SOURCE_INVERSES",
         "all original complete parent inverse predicates actually executed")
    ledger=json.loads((reader/"whole-reader-inverses.json").read_bytes())
    modules=ledger["module_inverses"]
    transport=json.loads((reader/"transport-whole-inverse.json").read_bytes())
    modules=dict(modules,**{"restore_reports.py":transport})
    unchanged={
        "verify_physical.py":["need","sha","pin","unique","read","write","safe_relative","valid_pin",
                              "census","frames","owner_bytes","historical_custody","main"],
        "physical_owner.py":["need","sha","Owner","physical_expected"],
        "join_reports.py":["pairs","same"],
        "restore_reports.py":["need","sha","pin","read","write","main"],
    }
    rows={}
    for name,row in modules.items():
        previous=row["whole_original_source"].encode()
        actual=(reader/name).read_bytes()
        need(pin(previous)==row["original"]==pin((basis/name).read_bytes()),"entire direct parent "+name)
        need(pin(actual)==row["derived"],"entire candidate source "+name)
        derived=previous.decode()
        for edit in row["edits"]:
            need(type(edit["count"]) is int and edit["count"]>0
                 and derived.count(edit["before"])==edit["count"],"exact forward edit domain "+name)
            derived=derived.replace(edit["before"],edit["after"])
        need(derived.encode()==actual,"whole forward source equality "+name)
        restored=derived
        for edit in reversed(row["edits"]):
            need(restored.count(edit["after"])==edit["count"],"exact inverse edit domain "+name)
            restored=restored.replace(edit["after"],edit["before"])
        need(restored.encode()==previous,"whole inverse source equality "+name)
        before,after=definitions(previous),definitions(actual)
        need(all(before[k]==after[k] for k in unchanged[name]),"all complete unaffected definitions "+name)
        rows[name]=dict(original=pin(previous),actual=pin(actual),edits=len(row["edits"]),
                        whole_inverse_exact=True,whole_forward_exact=True,
                        complete_unchanged_definitions=unchanged[name])
    need((reader/"control_frames.py").read_bytes()==(basis/"control_frames.py").read_bytes(),
         "all original full raw refusal parser and physical Saved/freed control reader unchanged")
    need(pin((reader/"exact_json.py").read_bytes())==config["exact_json"],
         "complete independently tested token-preserving Decimal codec")
    for rel,want in inputs.items():
        need(pin((root/rel).read_bytes())==want,"every whole input reread "+rel)
    need(args.config.read_bytes()==config_raw,"whole source-admission config reread")
    result=dict(status="PASS_SINGLE_DIV80_COMPLETE_OFFLINE_READER_SOURCE_INVERSES",
        inputs=inputs,config=pin(config_raw),reader=pin(Path(__file__).read_bytes()),
        complete_original_parent_admission=pin(old_result.read_bytes()),
        original_parent_result=old_report,modules=rows,
        complete_unchanged_control_frames=pin((reader/"control_frames.py").read_bytes()),
        exact_decimal_codec=config["exact_json"],whole_input_reread_unchanged=True,
        native_Torch_or_original_replay_executed=False,complete_data_join_executed=False,
        runtime_qualification_claimed=False)
    raw=encode(result);args.output.write_bytes(raw)
    need(args.output.read_bytes()==raw,"whole source-admission output reread")
    print(json.dumps(dict(status=result["status"],modules=len(rows),report=pin(raw)),sort_keys=True))

if __name__=="__main__":main()
