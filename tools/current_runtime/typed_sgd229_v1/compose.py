#!/usr/bin/env python3
"""Compose bounded typed functional SGD into the exact guarded unified2191 source."""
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
PARENT=dict(bytes=6837493,sha256="e2b12e49e87003c589273d0649976d02c10ed267cb635949dc3925a141ee315d")
COMMAND=dict(bytes=807,sha256="9a82fc73648e64da501efef8c47ed456db2fcb694e63be53f38832d548afdc68")
PREVIOUS_WIRE=dict(bytes=6850721,sha256="8f069e3222b7abc0060feeb88b09f4bf70efb21bb9889bd2388dd933165b895d")
KERNELS=dict(bytes=12466,sha256="faaa28aaeacc44d3225a3109d42510807437a2c6d312f3093e4c57967085a31a")
LOCK_SHA="b9ea0aa56dc7b98cf9c8d28a8ede9d7042eeb2cf5c42ed812c771cc7ef092d33"
ROUTER=b'''fn command(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64) -> (u64) effects(read,write,trap) entry(start)
block start(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64)
  opcode:u64 = call(r,rec) {"function":"getr"}
  selected_opcode:u64 = const() {"value":229}
  selected:bool = compare.eq(opcode,selected_opcode)
  branch selected typed(r,o,s,rec,at,floor) previous(r,o,s,rec,at,floor)
block typed(tr:readbuf,to:mutbuf,ts:mutbuf,trec:u64,tat:u64,tfloor:u64)
  result:u64 = call(tr,to,ts,trec,tat,tfloor) {"function":"tsgd229_command"}
  ret(result)
block previous(pr:readbuf,po:mutbuf,ps:mutbuf,prec:u64,pat:u64,pfloor:u64)
  inherited:u64 = call(pr,po,ps,prec,pat,pfloor) {"function":"tsgd229_previous_command"}
  ret(inherited)
end
'''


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
    paths=[Path(parent).resolve(strict=True),Path(__file__).resolve(),HERE/"emit.py",
           HERE/"kernels.hepta",HERE/"upstream-source-lock.json",HERE/"upstream/LICENSE"]
    paths += sorted(p for p in (HERE/"upstream").rglob("*") if p.is_file() and p.name!="LICENSE")
    inputs={str(p):read(p) for p in paths}
    raw=inputs[str(paths[0])];authored=inputs[str(HERE/"kernels.hepta")]
    need(pin(raw)==PARENT,"exact entire guarded unified2191 parent")
    before=functions(raw)
    need(len(before)==2191 and pin(before["command"])==COMMAND,"complete original command")
    need(pin(authored)==KERNELS,"complete authored native SGD kernels")
    locked=inputs[str(HERE/"upstream-source-lock.json")]
    need(pin(locked)["sha256"]==LOCK_SHA,"exact upstream source lock")
    lock=json.loads(locked)
    need(lock["commit"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and lock["repository"]=="pytorch/pytorch","fixed actual reference source")
    for item in lock["files"]:
        data=inputs[str(HERE/"upstream"/item["path"])]
        need(pin(data)==dict(bytes=item["bytes"],sha256=item["sha256"])
             and blob(data)==item["git_blob"],"complete exact upstream file")
    need(pin(inputs[str(HERE/"upstream/LICENSE")])["sha256"]==lock["license_sha256"],"whole upstream license")
    spec=importlib.util.spec_from_file_location("typed_sgd_author",HERE/"emit.py")
    author=importlib.util.module_from_spec(spec);spec.loader.exec_module(author)
    need(author.build().encode()==authored,"checked-in HIA equals complete authoring program")
    added=functions(authored,False)
    need(list(added)==["tsgd229_value","tsgd229_finite","tsgd229_update","tsgd229_step","tsgd229_emit_response","tsgd229_command"],
         "entire declared native extension")
    alias=before["command"].replace(b"fn command(",b"fn tsgd229_previous_command(",1)
    extra={"tsgd229_previous_command":alias,**added}
    need(not(set(extra)&set(before)),"no inherited function collision")
    source=HEADER+b"".join(ROUTER if name=="command" else body for name,body in before.items())
    source += alias+authored
    after=functions(source)
    need(len(after)==2198 and list(after)==list(before)+list(extra),"complete ordered source population")
    need([name for name in before if before[name]!=after[name]]==["command"],"only inherited router changes")
    restored=after["tsgd229_previous_command"].replace(b"fn tsgd229_previous_command(",b"fn command(",1)
    inverse=HEADER+b"".join(restored if name=="command" else after[name] for name in before)
    need(inverse==raw,"complete byte-for-byte parent inverse")
    old_wire_bodies=[]
    for name,body in after.items():
        if name=="command" or name in extra:
            body=body.replace(b"tsgd229_",b"tsgd228_")
            if name in ("command","tsgd229_emit_response"):
                need(body.count(b'{"value":229}')==1,"one explicit wire opcode per router or response")
                body=body.replace(b'{"value":229}',b'{"value":228}',1)
        old_wire_bodies.append(body)
    need(pin(HEADER+b"".join(old_wire_bodies))==PREVIOUS_WIRE,
         "whole previous source restored by wire-only migration")
    need(external(after)==external(before),"unchanged external runtime dependencies")
    for body in [ROUTER,*extra.values()]:
        check_ssa(body)
    need(all(read(p)==inputs[str(p)] for p in paths),"all complete inputs unchanged")
    report=dict(schema="heptatorch.typed-sgd.source.v1",status="PASS_COMPLETE_SOURCE_INVERSE",
        parent=PARENT,source=pin(source),source_sha256=pin(source)["sha256"],source_bytes=len(source),
        functions=2198,parent_functions=2191,changed_parent_functions=["command"],
        unchanged_parent_functions=2190,added_functions=list(extra),complete_parent_inverse=True,
        authoring_equals_checked_in_hia=True,upstream_commit=lock["commit"],
        wire_migration=dict(previous_opcode=228,current_opcode=229,
            previous_source=PREVIOUS_WIRE,previous_runtime_qualified=False,
            complete_wire_only_inverse=True,legacy_opcode_alias=False,
            reason="Opcode228 is independently assigned to rankn_roll_v1"),
        protocol=dict(opcode=229,version=1,action=1,
            words=["opcode","version","action","public_parameter_token","lr_f32_bits",0,0,0],
            updated_value=1,none_gradient_value=0,domain_refusal_status=7),
        domain=dict(dtypes=[5,6],rank=[5,64],numel=[1,262144],parameter_contiguous=True,
            parameter_storage_offset=0,complete_parameter_storage=True,leaf_parameter=True,
            bound_gradient_family=220,foreign_family217_refused=True,
            finite_parameter_gradient_and_typed_alpha_required=True,
            all_parameter_and_gradient_values_preflight_before_writes=True,
            finite_nonnegative_binary32_lr=True,negative_zero_lr_allowed=True,
            fixed_cpu_dispatch="AVX2",reference_threads=1,alpha_rounded_to_parameter_dtype=True,
            vector_prefix_multiple=32,vector_operation="F32 fused multiply-add, one final typed rounding",
            scalar_tail_operation="typed multiply rounding followed by typed add rounding",
            overflow_result_may_be_infinite=True,following_step_requires_finite_parameter=True),
        state=dict(only_parameter_storage_and_shared_version_modified=True,
            version_increment_per_defined_gradient=1,none_gradient_entire_owner_unchanged=True,
            no_optimizer_object_or_momentum_state=True,original_owned_sgd71_79_unchanged=True),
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
