#!/usr/bin/env python3
"""Keep opcode211 metadata/data queries read-only after a parameter Version update."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE=Path(__file__).resolve().parent
HEADER=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION=re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",re.M)
CALL=re.compile(rb'"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"')
PARENT=dict(bytes=6853565,sha256="0218f6e081281abd2a3c8401e12d775fa2d84140395a68192ba128658af3a901")
COMMAND=dict(bytes=6990,sha256="34089ec29b5eec5d6cf35a25af570b461bdd03bf513ffa7a2851807c7b171478")
KERNELS=dict(bytes=1466,sha256="f328a3831bf4a681e035d109f3cbaeae1a2cd0fadbff66d79e10cf0848222faa")

def need(ok,message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def blob(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()


def read(path):
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode),"ordinary complete input")
    raw=path.read_bytes()
    key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)
    need(key(before)==key(path.lstat()) and len(raw)==before.st_size,"stable complete input")
    return raw


def functions(raw,header=True):
    found=list(FUNCTION.finditer(raw))
    bodies={m[1].decode():m[0] for m in found}
    need(len(bodies)==len(found),"unique complete HIA functions")
    need((HEADER if header else b"")+b"".join(bodies.values())==raw,"complete HIA extent")
    return bodies


def external(bodies):
    return {m[1].decode() for b in bodies.values() for m in CALL.finditer(b)}-set(bodies)


def check_ssa(body):
    definitions=re.findall(rb"^  (\w+):\w+ =",body,re.M)
    parameters=[part.split(b":")[0] for row in re.findall(rb"^block \w+\(([^\n]*)\)$",body,re.M)
                for part in row.split(b",") if part]
    need(len(definitions+parameters)==len(set(definitions+parameters)),"unique complete function SSA")
    blocks={m[1]:len(m[2].split(b",")) if m[2] else 0
            for m in re.finditer(rb"^block (\w+)\(([^\n]*)\)$",body,re.M)}
    need(all(n<=16 for n in blocks.values()),"native block argument capacity")
    for line in body.splitlines():
        if line.startswith((b"  jump ",b"  branch ")):
            for m in re.finditer(rb"(\w+)\(([^)]*)\)",line):
                need(m[1] in blocks and blocks[m[1]]==(len(m[2].split(b",")) if m[2] else 0),
                     "complete native branch arity")

def compose(parent):
    paths=[Path(parent).resolve(strict=True),Path(__file__).resolve(),HERE/"emit.py",HERE/"kernels.hepta"]
    inputs={str(p):read(p) for p in paths}
    raw=inputs[str(paths[0])];authored=inputs[str(HERE/"kernels.hepta")]
    need(pin(raw)==PARENT,"exact complete typed IEEE2201 parent")
    before=functions(raw);target="u1542_rankn_adview_command"
    need(len(before)==2201 and pin(before[target])==COMMAND,"whole original211 command")
    need(pin(authored)==KERNELS,"complete authored query lookup")
    spec=importlib.util.spec_from_file_location("typed_view_readonly_author",HERE/"emit.py")
    author=importlib.util.module_from_spec(spec);spec.loader.exec_module(author)
    need(author.build().encode()==authored,"checked-in HIA equals complete authoring program")
    declared=functions(authored,False)
    need(list(declared)==["view_ro211_lookup"],"complete declared native extension")
    old=b'  lnode:u64 = call(ls,lhandle) {"function":"u1542_rankn_adview_lookup"}'
    new=b'  lnode:u64 = call(ls,lhandle,laction) {"function":"view_ro211_lookup"}'
    need(before[target].count(old)==1,"one original generic lookup callsite")
    changed_command=before[target].replace(old,new,1)
    alias=before[target].replace(b"fn u1542_rankn_adview_command(",b"fn view_ro211_previous_command(",1)
    extra={"view_ro211_previous_command":alias,**declared}
    need(not(set(extra)&set(before)),"no inherited function collision")
    source=HEADER+b"".join(changed_command if name==target else body for name,body in before.items())+b"".join(extra.values())
    after=functions(source)
    need(len(after)==2203 and list(after)==list(before)+list(extra),"complete ordered successor population")
    changed=[name for name in before if before[name]!=after[name]]
    need(changed==[target],"only the original211 generic lookup callsite changes")
    restored=after["view_ro211_previous_command"].replace(b"fn view_ro211_previous_command(",b"fn u1542_rankn_adview_command(",1)
    inverse=HEADER+b"".join(restored if name==target else after[name] for name in before)
    need(inverse==raw,"complete byte-for-byte parent inverse")
    need(changed_command.replace(new,old,1)==before[target],"complete one-callsite inverse")
    need(external(after)==external(before),"unchanged external runtime dependencies")
    for body in [changed_command,*extra.values()]:
        check_ssa(body)
    need(all(read(p)==inputs[str(p)] for p in paths),"all complete inputs unchanged")
    report=dict(schema="heptatorch.typed-view-readonly.source.v1",status="PASS_COMPLETE_SOURCE_INVERSE",
        parent=PARENT,source=pin(source),source_sha256=pin(source)["sha256"],source_bytes=len(source),
        functions=2203,parent_functions=2201,changed_parent_functions=changed,
        unchanged_parent_functions=2200,added_functions=list(extra),complete_parent_inverse=True,
        complete_one_callsite_inverse=True,authoring_equals_checked_in_hia=True,
        changed_behavior=dict(opcode=211,actions=[2,3],readonly_public_metadata_and_data=True,
            saved_view_version_field656_not_refreshed=True,
            original_public_handle_validation=True,original_complete_public_state_validation=True,
            original_view_tversion_liveness_check=True),
        unchanged_contract=dict(original_create_actions=[1,5],original_release_action=4,
            original_refresh_function=True,original_family_dispatch_and_validators=True,
            typed_sgd229_wire_and_math=True,all_parameter_gradient_ownership_checks=True,
            error_status_and_whole_frame_rollback=True),
        input_files={path:pin(body) for path,body in inputs.items()},
        native_executed=False,runtime_qualified=False,full_pytorch_rewrite_complete=False)
    return source,report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    need(__debug__,"assertions enabled")
    source,report=compose(args.parent)
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"aggregate.hepta").write_bytes(source)
    (args.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    need(read(args.output/"aggregate.hepta")==source,"complete output readback")
    print(json.dumps({k:report[k] for k in ("status","functions","source","complete_parent_inverse")},sort_keys=True))


if __name__=="__main__":
    main()
