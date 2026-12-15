#!/usr/bin/env python3
"""Compose complete raw16 IEEE SGD arithmetic into exact opcode229 finite2198."""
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
PARENT=dict(bytes=6850721,sha256="9dc36c233e1b10a5775e94b2226223469756e2159bf48687c36954d5c96289da")
VALUE=dict(bytes=1060,sha256="b0bbc543d92291ff1fd2ae09d37c59ae500016c089d1a76841dd3dbc3729dcf4")
FINITE=dict(bytes=1407,sha256="6b8c67d01b33833faa4818f325f8cf9298d504fc9663a53090693f85411ec416")
KERNELS=dict(bytes=2821,sha256="a67e7e95249ec72e209bb408ff5b4edde73f2404d072cb77a1cce63578a6a8fa")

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
    need(pin(raw)==PARENT,"exact complete opcode229 finite2198 parent")
    before=functions(raw)
    need(len(before)==2198,"complete original source population")
    need(pin(before["tsgd229_value"])==VALUE and pin(before["tsgd229_finite"])==FINITE,
         "complete original arithmetic and preflight bodies")
    need(pin(authored)==KERNELS,"complete authored IEEE arithmetic")
    spec=importlib.util.spec_from_file_location("typed_sgd_ieee_author",HERE/"emit.py")
    author=importlib.util.module_from_spec(spec);spec.loader.exec_module(author)
    need(author.build().encode()==authored,"checked-in HIA equals complete authoring program")
    declared=functions(authored,False)
    need(list(declared)==["tsgd229_value","tsgd_ieee_readable_word","tsgd_ieee_fma32"],
         "complete declared IEEE function population")
    old_call=b'{"function":"tb220_finite_word"}'
    new_call=b'{"function":"tsgd_ieee_readable_word"}'
    need(before["tsgd229_finite"].count(old_call)==2,"two complete raw16 value checks")
    preflight=before["tsgd229_finite"].replace(old_call,new_call)
    alias=before["tsgd229_value"].replace(b"fn tsgd229_value(",b"fn tsgd_ieee_previous_value(",1)
    extra={"tsgd_ieee_previous_value":alias,
           **{name:body for name,body in declared.items() if name!="tsgd229_value"}}
    need(not(set(extra)&set(before)),"no inherited function collision")
    replacements={"tsgd229_value":declared["tsgd229_value"],"tsgd229_finite":preflight}
    source=HEADER+b"".join(replacements.get(name,body) for name,body in before.items())+b"".join(extra.values())
    after=functions(source)
    need(len(after)==2201 and list(after)==list(before)+list(extra),"complete ordered successor population")
    changed=[name for name in before if before[name]!=after[name]]
    need(changed==["tsgd229_value","tsgd229_finite"],"only numeric evaluation and raw-word admission change")
    old_value=after["tsgd_ieee_previous_value"].replace(b"fn tsgd_ieee_previous_value(",b"fn tsgd229_value(",1)
    need(after["tsgd229_finite"].count(new_call)==2,"complete two-read inverse")
    old_preflight=after["tsgd229_finite"].replace(new_call,old_call)
    inverses={"tsgd229_value":old_value,"tsgd229_finite":old_preflight}
    inverse=HEADER+b"".join(inverses.get(name,after[name]) for name in before)
    need(inverse==raw,"complete byte-for-byte parent inverse")
    need(after["tsgd229_update"].count(old_call)==1,"typed alpha finite guard retained")
    need(external(after)==external(before),"unchanged external runtime dependencies")
    for body in [*replacements.values(),*extra.values()]:
        check_ssa(body)
    need(all(read(p)==inputs[str(p)] for p in paths),"all complete inputs unchanged")
    report=dict(schema="heptatorch.typed-sgd-ieee.source.v1",status="PASS_COMPLETE_SOURCE_INVERSE",
        parent=PARENT,source=pin(source),source_sha256=pin(source)["sha256"],source_bytes=len(source),
        functions=2201,parent_functions=2198,changed_parent_functions=changed,
        unchanged_parent_functions=2196,added_functions=list(extra),complete_parent_inverse=True,
        authoring_equals_checked_in_hia=True,
        numeric_domain=dict(raw16_parameter_and_gradient_words="all 65536 bit patterns",
            dtypes=[5,6],numel=[1,262144],fixed_cpu_dispatch="AVX2",reference_threads=1,
            finite_nonnegative_binary32_lr=True,typed_alpha_still_required_finite=True,
            vector_prefix_multiple=32,vector_operation="F32 fused multiply-add with one final typed rounding",
            vector_nan_priority=["gradient","alpha","parameter"],generated_invalid_f32_word=4290772992,
            scalar_tail_operation="typed product rounding then typed addition rounding",
            scalar_add_nan_priority=["parameter","rounded product"],
            bfloat16_nan_words=dict(vector=65535,scalar=32704),
            half_nan_sign_and_quiet_payload_preserved=True),
        unchanged_contract=dict(opcode=229,wire_router_and_response=True,
            parameter_and_gradient_geometry=True,ownership_and_binding=True,
            gradient_and_parameter_aliases=True,family=True,learning_rate_validation=True,
            complete_raw_data_read_preflight=True,preflight_before_parameter_writes=True,
            version_capacity_and_increment=True,none_gradient_complete_owner_read_only=True,
            whole_frame_rollback=True,optimizer_object_or_momentum_not_added=True),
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
