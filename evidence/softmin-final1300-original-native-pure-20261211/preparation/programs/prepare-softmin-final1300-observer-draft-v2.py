#!/usr/bin/env python3
"""Create-only preparation of final1300 observers; no profile or numerical admission is performed."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

def need(value, message):
    if not value:
        raise AssertionError(message)
def sha(raw):
    return hashlib.sha256(raw).hexdigest()
def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(0o600)
def main(args):
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,
         "isolated source preparation")
    raw=args.bundle.read_bytes()
    need(sha(raw)==args.expected_bundle_sha256,"whole prepared input")
    data=json.loads(raw);target=Path(data["target"]);origin=Path(data["original_directory"])
    need(data["schema"]=="heptatorch.softmin-final1300.prepared-observers.v1" and
         data["source_profile_binding_pending"] is True and data["native_executed"] is False,
         "draft-only declaration")
    need(not target.exists() and not args.output.exists(),"create-only new observer and preparation output")
    contract_raw=(origin/"source-contract.json").read_bytes()
    need(sha(contract_raw)==data["original_contract_sha256"],"whole original contract")
    original=json.loads(contract_raw)
    need(len(original["local_inputs"])==17,"all original17 inputs")
    for name,pin in original["local_inputs"].items():
        need(sha((origin/name).read_bytes())==pin,"all original frozen source bytes")
    for name,row in data["files"].items():
        body=row["text"].encode()
        need(len(body)==row["bytes"] and sha(body)==row["sha256"],"whole prepared file")
        if name.endswith(".py"):
            compile(body,str(target/name),"exec",dont_inherit=True,optimize=0)
    derived=json.loads(data["files"]["derivation.json"]["text"])
    for name,row in derived["files"].items():
        before=(origin/name).read_bytes()
        after=data["files"][name]["text"].encode()
        need(sha(before)==row["original_sha256"] and sha(after)==row["derived_sha256"],"whole inverse endpoints")
        forward=before.decode()
        for edit in row["edits"]:
            need(forward.count(edit["before"])==edit["count"],"forward multiplicity")
            forward=forward.replace(edit["before"],edit["after"])
        need(forward.encode()==after,"entire forward transformation")
        reverse=after.decode()
        for edit in reversed(row["edits"]):
            need(reverse.count(edit["after"])==edit["count"],"inverse multiplicity")
            reverse=reverse.replace(edit["after"],edit["before"])
        need(reverse.encode()==before and data["files"]["framework-original/"+name]["text"].encode()==before,
             "whole actual original restored")
    parent=data["preparation_parent"]
    need(sha(Path(parent["path"]).read_bytes())==parent["sha256"] and
         sha(Path(parent["report"]).read_bytes())==parent["report_sha256"],"entire first prepared source preserved")
    row=data["admission_v1_inverse"]
    before=Path(row["origin_path"]).read_bytes()
    after=data["files"]["admission.py"]["text"].encode()
    need(sha(before)==row["original_sha256"] and sha(after)==row["derived_sha256"],"both profile path adaptation endpoints")
    forward=before.decode()
    for edit in row["edits"]:
        need(forward.count(edit["before"])==edit["count"],"whole admission forward")
        forward=forward.replace(edit["before"],edit["after"])
    reverse=after.decode()
    for edit in reversed(row["edits"]):
        need(reverse.count(edit["after"])==edit["count"],"whole admission reverse")
        reverse=reverse.replace(edit["after"],edit["before"])
    need(forward.encode()==after and reverse.encode()==before,"entire profile path/module-inverse adaptation")
    for name,row in data["files"].items():
        write(target/name,row["text"].encode())
    result=dict(status="PASS_PREPARED_FINAL1300_OBSERVER_SOURCES_AND_COMPLETE_INVERSES_ONLY",
                target=str(target),bundle_sha256=sha(raw),files={name:{k:v for k,v in row.items() if k!="text"}
                    for name,row in data["files"].items()},original_contract_sha256=sha(contract_raw),
                complete_original_qualifier_and_reader_restored=True,
                original17_inputs_unchanged=True,profile_contract_bound=False,
                source_controls_executed=False,native_executed=False,Torch_executed=False)
    args.output.mkdir(parents=True)
    write(args.output/"report.json",(json.dumps(result,sort_keys=True,indent=2)+"\n").encode())
    print(json.dumps({k:result[k] for k in ("status","target","bundle_sha256")},sort_keys=True),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--bundle",type=Path,required=True)
    p.add_argument("--expected-bundle-sha256",required=True)
    p.add_argument("--output",type=Path,required=True)
    main(p.parse_args())
