#!/usr/bin/env python3
"""Exact old admission and source capture for separately scoped resource-only qualification."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
TOOLS=ROOT/"tools/current_runtime"
ORACLE=ROOT.parent/"native-activation-oracle-v1/oracle/bin/python"
ORACLE_LOCK=ROOT.parent/"native-activation-oracle-v1/strict-oracle.lock"
SOURCE="ec7e4d09a7ad2a04e7615122721ef02bcafab1bb6b669d328aa6c00db3cc2a62"
NATIVE="934fd5e51bf6adae90fe6d5c4275b3cebcfd0aa8c9e59cd799d740f91dbabe71"
ORIGINAL={
 "gelu":dict(directory="gelu_f32_qualification1173",source_contract_sha256="2d34d3aea85b4fad9f89e1f4a40a5091895339e8eb9d022b196a20e0076cb7c2",qualifier_sha256="6f7d2ea0fb72427f10d3380101cd4b05847f5e03c87276cad02d417298d17d9d"),
 "celu":dict(directory="celu_f32_lifecycle_resources_v2",source_contract_sha256="0c1df72549493833f50e07849d38c723612296ff958041016c44c31248a9df91",qualifier_sha256="77acbc76f0833f7e4c6a55fed878bc02fc50692aadb8390c9a74c52ada1f43dd")}
sha=lambda raw:hashlib.sha256(raw).hexdigest()

def need(value,message):
    if not value:raise AssertionError(message)

def stable(path,pin=None):
    path=Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),"complete regular source/evidence")
    raw=path.read_bytes();z=path.lstat()
    key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)
    need(key(a)==key(z) and len(raw)==a.st_size and (pin is None or sha(raw)==pin),"stable complete source/evidence identity")
    return raw

def load(path,name,pin):
    raw=stable(path,pin);spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);sys.modules[name]=module
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module

def fixture(pin):
    contract=json.loads(stable(HERE/"source-contract.json",pin))
    need(contract["schema"]=="heptatorch.activation1173.capacity-aware-resource-fixture.v2"
         and contract["native_source_sha256"]==SOURCE and contract["native_sha256"]==NATIVE
         and contract["functions"]==1173 and contract["resource_cases_per_operator"]==4
         and contract["operators"]==["gelu","celu"]
         and contract["oracle_python"]==str(ORACLE) and contract["oracle_lock"]==str(ORACLE_LOCK)
         and contract["original_fixed_65536_window_changed"] is True
         and contract["original_success_or_failure_reclassified"] is False,
         "explicit new four-resource scope per operator without qualification transfer")
    for name,pin in contract["local_inputs"].items():
        need(Path(name).name==name and name!="source-contract.json","flat complete local source role")
        stable(HERE/name,pin)
    for operator,row in ORIGINAL.items():
        directory=TOOLS/row["directory"]
        original=json.loads(stable(directory/"source-contract.json",row["source_contract_sha256"]))
        need(original["local_inputs"]["qualify.py"]==row["qualifier_sha256"]
             and original["candidate_source_sha256"]==SOURCE and original["candidate_functions"]==1173,
             "complete immutable original source candidate")
        for name,pin in original["local_inputs"].items():stable(directory/name,pin)
    return contract

def original(operator):
    need(operator in ORIGINAL,"only the explicitly frozen resource operators")
    row=ORIGINAL[operator];directory=TOOLS/row["directory"]
    contract=json.loads(stable(directory/"source-contract.json",row["source_contract_sha256"]))
    return directory,contract,load(directory/"qualify.py",operator+"_capacity_original_admit",row["qualifier_sha256"])

def bind_extra(output,sources):
    def bind(path,expected=None):
        path=Path(path).resolve(strict=True);raw=stable(path,expected);digest=sha(raw)
        row=dict(bytes=len(raw),sha256=digest,snapshot="source-inputs/"+digest+".bin",mode=stat.S_IMODE(path.stat().st_mode))
        need(str(path) not in sources or sources[str(path)]==row,"one unchanged complete executed source identity")
        target=output/row["snapshot"]
        if target.exists():need(stable(target)==raw,"whole repeated captured source")
        else:
            with target.open("xb") as stream:stream.write(raw)
            target.chmod(0o400)
        sources[str(path)]=row
        return raw
    return bind

def modes(operator):
    need(operator in ORIGINAL,"known exact operator")
    return [("none","none"),("tanh","tanh")] if operator=="gelu" else [
        ("alpha-one",0x3ff0000000000000),("alpha-half",0x3fe0000000000000)]

def references(state,operator):
    fixed=state["fixed_reference"]
    return fixed["complete"]["resource-references.json"] if operator=="gelu" else fixed["resource-references.json"]

def dump(path,value):
    Path(path).write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
