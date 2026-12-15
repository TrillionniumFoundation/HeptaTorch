#!/usr/bin/env python3
"""Compose native axis-selective logical reductions on the exact logical2322 lineage."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
LOGICAL230 = HERE.parent/"rankn_logical_reduce230_v1"
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'call\(([^)]*)\) \{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}')
ADDED = ("rankn_logical231_header", "rankn_logical231_mask", "rankn_logical231_allocate",
         "rankn_logical231_initialize", "rankn_logical231_accumulate", "rankn_logical231_fill",
         "rankn_logical231_tensor", "rankn_logical231_emit_response", "rankn_logical231_command")
ANCESTOR = dict(functions=2317,bytes=7205603,
    sha256="1d5ea872f0d76a484ebfbffaec91534f512e6d07fa2b64469ce9439237e83820")
LOGICAL230_FILES = {
    "kernels.hepta":dict(bytes=11282,sha256="f2d9f9ca8db3d12592fe9170426545b84baead205254b792827cc41402fd30f7"),
    "command.hepta":dict(bytes=755,sha256="02492d1bbfc3477b9d895bcc4f5c30945a081f3528117d45320ef49aa045ba3e")
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "regular complete input required: " + str(path))
    raw = path.read_bytes()
    key = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mode, s.st_mtime_ns, s.st_ctime_ns)
    need(key(before) == key(path.lstat()) and len(raw) == before.st_size,
         "input changed during complete read: " + str(path))
    return raw


def functions(raw, header=False):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode("ascii"): m[0] for m in matches}
    need(len(result) == len(matches), "unique complete HIA function names")
    need((HEADER if header else b"") + b"".join(result.values()) == raw,
         "complete HIA source extent")
    return result


def signatures(bodies):
    return {name: re.match(rb"fn \w+\(([^)\n]*)\)", body)[1].decode().split(",")
            if re.match(rb"fn \w+\(([^)\n]*)\)", body)[1] else []
            for name, body in bodies.items()}


def check_body(name, body, all_bodies):
    definitions = re.findall(rb"^  (\w+):\w+ =", body, re.M)
    blocks = {m[1]: m[2].split(b",") if m[2] else []
              for m in re.finditer(rb"^block (\w+)\(([^\n]*)\)$", body, re.M)}
    parameters = [part.split(b":")[0] for parts in blocks.values() for part in parts]
    need(len(definitions + parameters) == len(set(definitions + parameters)),
         "unique function-wide SSA values: " + name)
    need(all(len(parts) <= 16 for parts in blocks.values()), "native block argument bound")
    for line in body.splitlines():
        if line.startswith((b"  jump ", b"  branch ")):
            for match in re.finditer(rb"(\w+)\(([^)]*)\)", line):
                actual = match[2].split(b",") if match[2] else []
                need(match[1] in blocks and len(actual) == len(blocks[match[1]]),
                     "declared native branch and arity: " + name)
    for match in CALL.finditer(body):
        target = match[2].decode()
        # The complete parent external-import set is checked separately.
        if target in all_bodies:
            expected = re.match(rb"fn \w+\(([^)\n]*)\)", all_bodies[target])[1]
            count = len(expected.split(b",")) if expected else 0
            need((len(match[1].split(b",")) if match[1] else 0) == count,
                 "complete native call arity: " + name + " -> " + target)


def externals(bodies):
    return {match[2].decode() for body in bodies.values() for match in CALL.finditer(body)} - set(bodies)


def admit_parent(raw, captured):
    before = functions(raw, True)
    need(len(before)==2322,"complete logical2322 parent population")
    prior = {name:captured[str(LOGICAL230/name)] for name in LOGICAL230_FILES}
    for name, expected in LOGICAL230_FILES.items():
        need(identity(prior[name])==expected,"exact published logical230 source: "+name)
    need(before["command"]==prior["command.hepta"],"exact outer logical230 dispatcher")
    name = "rankn_logical230_previous_command"
    need(name in before,"complete preserved options2317 dispatcher")
    alias = before[name]
    original_command = alias.replace(("fn "+name+"(").encode(),b"fn command(",1)
    need(alias==original_command.replace(b"fn command(",("fn "+name+"(").encode(),1),
         "complete parent alias inversion")
    tail = alias+prior["kernels.hepta"]
    need(raw.endswith(tail),"exact complete logical230 suffix")
    prefix = raw[:-len(tail)]
    need(prefix.count(prior["command.hepta"])==1,"one complete logical230 router")
    ancestor = prefix.replace(prior["command.hepta"],original_command,1)
    need(identity(ancestor)=={k:ANCESTOR[k] for k in ("bytes","sha256")},
         "whole inverse equals exact options2317, without a parent wildcard")
    original = functions(ancestor,True)
    need(len(original)==2317 and original["command"]==original_command,
         "complete options2317 population and original dispatcher")
    need(raw==ancestor.replace(original_command,prior["command.hepta"],1)+tail,
         "entire logical2322 parent reconstituted from fixed source")
    return before, identity(ancestor)


def compose(parent):
    paths = [Path(parent).absolute(),Path(__file__).resolve(),HERE/"profile.json",
             HERE/"kernels.hepta",HERE/"command.hepta",
             LOGICAL230/"kernels.hepta",LOGICAL230/"command.hepta"]
    captured = {str(path):read(path) for path in paths}
    parent_raw = captured[str(paths[0])]
    profile = json.loads(captured[str(HERE/"profile.json")])
    need(profile["schema"]=="heptatorch.rankn-logical231.profile.v1"
         and profile["opcode"]==231 and profile["wire_version"]==1,
         "independent opcode231 version1 profile")
    need(profile["ancestor"]==ANCESTOR and profile["logical230_source_files"]==LOGICAL230_FILES
         and profile["parent_name"]=="logical2322-options2317"
         and profile["parent_functions"]==2322 and profile["functions"]==2332,
         "one exact complete logical2322 lineage")
    before,ancestor = admit_parent(parent_raw,captured)
    dispatch = {name:body for name,body in before.items() if "command" in name or name=="entry"}
    collisions = [name for name,body in dispatch.items()
                  if re.search(rb'\{\s*"value"\s*:\s*231\s*\}',body)]
    need(not collisions,"opcode231 is vacant in every inherited dispatcher: "+repr(collisions))
    for name,expected in profile["helpers"].items():
        need(name in before and identity(before[name])==expected,
             "complete inherited shape/address helper identity: "+name)
    kernels,router = captured[str(HERE/"kernels.hepta")],captured[str(HERE/"command.hepta")]
    for name,raw in (("kernels.hepta",kernels),("command.hepta",router)):
        need(identity(raw)==profile["source_files"][name],"whole authored source: "+name)
    additions = functions(kernels)
    need(tuple(additions)==ADDED and tuple(functions(router))==("command",),
         "nine declared complete native functions and one router")
    alias_name = "rankn_logical231_previous_command"
    need(not(set(additions)&set(before)) and alias_name not in before,"no parent function overwritten")
    alias = before["command"].replace(b"fn command(",("fn "+alias_name+"(").encode(),1)
    expected_emit = before["rankn_logical230_emit_response"].replace(
        b"fn rankn_logical230_emit_response(",b"fn rankn_logical231_emit_response(",1)
    need(expected_emit.count(b'{"value":230}')==1
         and additions["rankn_logical231_emit_response"]==
         expected_emit.replace(b'{"value":230}',b'{"value":231}',1),
         "unchanged complete inherited response framing")
    need(parent_raw.count(before["command"])==1,"one inherited command body")
    tail = alias+kernels
    candidate = parent_raw.replace(before["command"],router,1)+tail
    after = functions(candidate,True)
    need(len(after)==2332,"complete combined2332 population")
    need([name for name in before if before[name]!=after[name]]==["command"],
         "all2321 parent non-router bodies retained")
    need(externals(after)==externals(before),"no new external runtime imports")
    for name in ("command",alias_name,*ADDED):
        check_body(name,after[name],after)
    need(candidate[:-len(tail)].replace(router,before["command"],1)==parent_raw,
         "complete byte-for-byte logical2322 parent inverse")
    for path,raw in captured.items():
        need(read(path)==raw,"complete input unchanged: "+path)
    report = dict(schema="heptatorch.rankn-logical231.source.v1",
        status="PASS_COMPLETE_SOURCE_INVERSE",parent=identity(parent_raw),
        parent_name=profile["parent_name"],parent_functions=2322,ancestor_options2317=ancestor,
        source=identity(candidate),source_sha256=identity(candidate)["sha256"],functions=2332,
        added_functions=[alias_name,*ADDED],changed_parent_functions=["command"],
        unchanged_parent_functions=2321,complete_parent_inverse=True,complete_options2317_inverse=True,
        inherited_opcode231_collisions=collisions,inherited_dispatch_bodies_scanned=len(dispatch),
        opcode=231,response_opcode=231,wire_version=1,helpers=profile["helpers"],
        input_files={path:identity(raw) for path,raw in captured.items()},
        native_executed=False,actual_torch_executed=False,runtime_qualified=False,
        full_pytorch_rewrite_complete=False)
    return candidate,report


def main():
    need(__debug__,"assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    need(not args.output.exists(),"fresh output directory")
    source,report = compose(args.parent)
    args.output.mkdir(parents=True)
    (args.output/"aggregate.hepta").write_bytes(source)
    (args.output/"source-admission.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps({key:report[key] for key in
                     ("status","functions","source_sha256","complete_parent_inverse")},sort_keys=True))


if __name__ == "__main__":
    main()
