"""Adapt only the complete source producer BASIS constant to the fixed parent6107."""
import argparse
import ast
import hashlib
import json
import os
import stat
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
FILES={"prepare.py","derive.py","controls.py","basis-original-derive.py",
       "basis-original-custody.py","basis-parent-custody.py","README.md"}
FIELDS=("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")
FIXED={
 "basis-original-derive.py":(5658,"c600297188cc769274b724cb26167120cc4847993fdbcf041c864a2c08739707"),
 "basis-original-custody.py":(10024,"de22210b15363e479b65242bcc471a7c73915b6e341a4d40b2b076db373f7e45"),
 "basis-parent-custody.py":(6107,"901d687e8a4a3497fad72facb038eae0d049c83ff2eaf191a9811e1dde609917"),
 "controls.py":(8650,"39decafeab0f93f26274509ae51340ff371998a4e211ca72988b7c1659bc238d"),
}
BEFORE=b'BASIS = {"bytes": 10024, "sha256": "de22210b15363e479b65242bcc471a7c73915b6e341a4d40b2b076db373f7e45"}'
AFTER=b'BASIS = {"bytes": 6107, "sha256": "901d687e8a4a3497fad72facb038eae0d049c83ff2eaf191a9811e1dde609917"}'

def need(value,message):
    if not value:raise AssertionError("parent6107 source adaptation: "+message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def identity(path):
    need(path.is_absolute() and path.resolve(strict=True)==path,"canonical file")
    value=path.lstat()
    need(stat.S_ISREG(value.st_mode) and value.st_nlink==1 and stat.S_IMODE(value.st_mode)==0o644,
         "ordinary independent mode0644 file")
    return {name:getattr(value,name) for name in FIELDS}
def read(path,want=None):
    before=identity(path)
    with path.open("rb") as stream:
        need({n:getattr(os.fstat(stream.fileno()),n) for n in FIELDS}==before,"opened identity")
        raw=stream.read()
        need({n:getattr(os.fstat(stream.fileno()),n) for n in FIELDS}==before,"whole opened file stable")
    need(identity(path)==before and len(raw)==before["st_size"],"whole input stable")
    if want is not None:need(pin(raw)=={n:want[n] for n in ("bytes","sha256")},"whole fixed input")
    return raw,dict(path=str(path),**pin(raw),mode=0o644,physical_identity=before)
def save(path,value):
    raw=value if type(value) is bytes else (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with path.open("xb") as stream:stream.write(raw)
    path.chmod(0o644)
    observed,row=read(path,pin(raw));need(observed==raw,"complete output readback")
    return row
def definitions(raw):
    lines=raw.splitlines(keepends=True)
    rows=[node for node in ast.parse(raw).body if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef))]
    need(len(rows)==len({n.name for n in rows}),"unique complete function definitions")
    return {n.name:b"".join(lines[n.lineno-1:n.end_lineno]) for n in rows}
def adapt(payload):
    for name,(size,digest) in FIXED.items():
        need(pin(payload[name])==dict(bytes=size,sha256=digest),"entire original basis "+name)
    original=payload["basis-original-derive.py"]
    need(original.count(BEFORE)==1,"one original whole BASIS declaration")
    offset=original.index(BEFORE)
    candidate=original[:offset]+AFTER+original[offset+len(BEFORE):]
    need(candidate[:offset]+BEFORE+candidate[offset+len(AFTER):]==original,"complete producer inverse")
    old_defs,new_defs=definitions(original),definitions(candidate)
    need(old_defs==new_defs and list(old_defs)==list(new_defs),"every original producer function byte-identical")
    old_read=definitions(payload["basis-original-custody.py"])
    parent_read=definitions(payload["basis-parent-custody.py"])
    need(all(old_read[name]==parent_read[name] for name in ("read","pin","same")),
         "complete parent read/pin/same bodies equal the previous fixed proof subjects")
    need(payload["derive.py"]==candidate,"deployed derived producer equals complete constant-only reconstruction")
    compile(candidate,"explicit-parent6107-basis-adaptation","exec",dont_inherit=True,optimize=0)
    return candidate,dict(
        schema="heptatorch.noalias3485.parent6107-custody-pin-producer-inverse.v1",
        status="PASS_ONLY_PARENT6107_BASIS_CONSTANT_ADAPTED",
        original_producer=pin(original),candidate_producer=pin(candidate),
        edit=dict(offset=offset,before=BEFORE.decode(),after=AFTER.decode()),
        complete_original_producer_inverse=pin(original),
        all_original_producer_functions_unchanged={n:pin(v) for n,v in old_defs.items()},
        original_custody=pin(payload["basis-original-custody.py"]),
        parent_custody=pin(payload["basis-parent-custody.py"]),
        shared_complete_function_bodies={n:pin(parent_read[n]) for n in ("read","pin","same")},
        controls_whole_bytes_unchanged=pin(payload["controls.py"]),
        source_only=True,full_binding_executed=False,compiler_executed=False,
        native_executed=False,Torch_executed=False,performance_qualified=False)
def bootstrap(expected):
    raw,record=read(HERE/"inputs.json")
    need(pin(raw)["sha256"]==expected,"caller fixed full package lock")
    lock=json.loads(raw)
    need(lock["schema"]=="heptatorch.noalias3485.parent6107-custody-pin-inputs.v1"
         and set(lock["files"])==FILES,"complete fixed source closure")
    payload,rows={},{"inputs.json":record}
    for name,want in lock["files"].items():
        need(want["mode"]=="100644","fixed Git mode")
        payload[name],rows[name]=read(HERE/name,want)
    return payload,rows
def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--expected-inputs-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.implementation.name=="cpython" and sys.version_info[:3]==(3,12,16),"isolated exact CPython 3.12.16")
    payload,before=bootstrap(args.expected_inputs_sha256)
    candidate,proof=adapt(payload)
    need(args.output.is_absolute() and args.output.parent.resolve(strict=True)==args.output.parent
         and not args.output.exists() and not args.output.is_symlink() and not args.output.is_relative_to(HERE),
         "fresh separate source-only output")
    args.output.mkdir(mode=0o755)
    outputs={"derive.py":save(args.output/"derive.py",candidate),
             "producer-inverse.json":save(args.output/"producer-inverse.json",proof)}
    _,after=bootstrap(args.expected_inputs_sha256)
    need(before==after,"all whole input bytes/modes/physical identities unchanged")
    report=dict(status="PASS_PARENT6107_BASIS_ADAPTATION_SOURCE_ONLY",inputs_before=before,inputs_after=after,
                outputs=outputs,producer_inverse=proof,full_binding_executed=False,native_executed=False,Torch_executed=False)
    save(args.output/"report.json",report)
    print(json.dumps({"status":report["status"],"candidate_producer":pin(candidate)},sort_keys=True))
    return 0
if __name__=="__main__":raise SystemExit(main())
