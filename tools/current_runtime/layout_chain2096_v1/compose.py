#!/usr/bin/env python3
"""Compose unchanged expand225 helpers over the exact recovered typed AD chain."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[3]
CHAIN_SHA = "faa0fb25d0625c6fd839c2a434516bc1d6817e942b6d0a8a3e6eb138340d98c8"


def need(ok,message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("source2019","chain2077","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    path=ROOT/"tools/current_runtime/rankn_expand_v1/compose.py"
    reader_raw=path.read_bytes()
    spec=importlib.util.spec_from_file_location("original_expand225",path)
    original=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(original)
    admitted,calibration=original.compose(args.source2019)
    base=original.functions(args.source2019.read_bytes())
    parent=original.read(args.chain2077)
    need(sha(parent)==CHAIN_SHA,"exact complete2077 source")
    before=original.functions(parent)
    fixed=original.functions(admitted)
    names=original.NAMES
    fallback=original.FALLBACK
    need(len(before)==2077 and not (set(names)|{fallback})&set(before),"all2077 original and fresh names")
    need(not any(re.search(rb'\{"value"\s*:\s*225\}',body) for name,body in before.items()
                 if "command" in name),"opcode225 unassigned")
    old=before["command"]
    renamed=("fn "+fallback+"(").encode()
    inherited=old.replace(b"fn command(",renamed,1)
    need(inherited.replace(renamed,b"fn command(",1)==old,"whole dispatcher inverse")
    tail=b"".join(fixed[name] for name in names)+inherited
    need(parent.count(old)==1,"one complete dispatcher")
    source=parent.replace(old,original.DISPATCH,1)+tail
    after=original.functions(source)
    need(len(after)==2088 and set(after)==set(before)|set(names)|{fallback},"exact2088 functions")
    need([name for name in before if after[name]!=before[name]]==["command"],"all2076 inherited bodies unchanged")
    need(source[:-len(tail)].replace(original.DISPATCH,old,1)==parent,"whole2077 byte inverse")
    need(original.external(after)==original.external(before),"no added external dependency")
    for name in names:
        need(after[name]==fixed[name],"complete original225 helper: "+name)
    def abi(body):
        m=re.fullmatch(rb"fn \w+\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\(\w+\)",body.splitlines()[0])
        need(m is not None,"complete callable declaration")
        return tuple(p.split(b":")[1] for p in m[1].split(b",") if p),m[2],m[3]
    changed=[]
    for name in calibration["native_dependencies"]:
        need(name in before and abi(base[name])==abi(before[name]),"native dependency ABI: "+name)
        if base[name]!=before[name]:
            changed.append(dict(name=name,original2019_sha256=sha(base[name]),chain2077_sha256=sha(before[name])))
    need([row["name"] for row in changed]==["rankn_descriptor_valid"],"known dependency body difference")
    need(path.read_bytes()==reader_raw and original.read(args.chain2077)==parent,"unchanged source inputs")
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"aggregate.hepta").write_bytes(source)
    report=dict(schema="heptatorch.layout-chain2096.expand-composition.v1",status="PASS_COMPLETE_SOURCE_INVERSE",
        functions=2088,parent_functions=2077,source_sha256=sha(source),parent_source_sha256=CHAIN_SHA,
        complete_parent_inverse=True,unchanged_parent_functions=2076,changed_parent_functions=["command"],
        added_functions=[*names,fallback],source2019_calibration=calibration,original_composer_sha256=sha(reader_raw),
        unchanged_expand_helper_bodies=True,modified_dependency_bodies=changed,source_only=True,
        native_executed=False,original_regression_executed=False,whole_pytorch_contract_qualified=False,
        full_pytorch_rewrite_complete=False)
    (args.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k!="source2019_calibration"},sort_keys=True))


if __name__=="__main__":
    main()
