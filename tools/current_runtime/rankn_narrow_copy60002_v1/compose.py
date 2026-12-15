#!/usr/bin/env python3
"""Append real narrow_copy HIA to the complete fixed-main2269 image.
Source composition never launches a compiler, a native application, or Torch.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE=Path(__file__).resolve().parent
MAIN="7fbd4dc05fa0be49bd1658b52cfdf32a6bdabe88"
PARENT={"bytes":7087677,"sha256":"184a9f2dca5a07c1d460b1caf53c24eff8679903fddcec64e6d1712f622f2839"}
PARENT_FUNCTIONS=2269
FALLBACK="rankn_narrow_copy_previous_command"
UPSTREAM={"TensorShape.cpp":{"bytes":172416,"sha256":"ea89ebf0352140a392c29db196c010e8c715b9f98f774b47e8a25e0ca8d542ba"},
          "derivatives.yaml":{"bytes":188779,"sha256":"4a4d1ae1ddea605f57594de991da2c92e89ae11d6aa6edf348107589b548082c"}}
EMIT_PARENT={"bytes":886,"sha256":"add7e2c30f5b45e94cbdb05b4613fd0dcb71910dac61339adac0055d57a9c169"}
CALL=re.compile(rb'"function"\s*:\s*"([^"]+)"')

def need(ok,message):
    if not ok:raise ValueError(message)

def pin(data):
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())

def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def read(path):
    p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"single ordinary source: "+str(p))
    raw=p.read_bytes();b=p.lstat()
    ids=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
    need(ids(a)==ids(b) and len(raw)==a.st_size,"whole stable source: "+str(p));return raw

def json_bytes(x):
    return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def closure(fs,root):
    seen=set();todo=[root];external=set();edges=[]
    while todo:
        n=todo.pop()
        if n in seen or n in external:continue
        if n not in fs:external.add(n);continue
        seen.add(n)
        for child in CALL.findall(fs[n]):
            name=child.decode();edges.append([n,name]);todo.append(name)
    return dict(root=root,members=sorted(seen),external=sorted(external),edges=sorted(edges),
                bodies={n:pin(fs[n]) for n in sorted(seen)})

def compose(parent_path):
    captured={}
    def capture(p):
        p=Path(p).resolve(strict=True);raw=read(p);captured[str(p)]=raw;return raw
    original=capture(parent_path);need(pin(original)==PARENT,"exact fixed-main2269 whole aggregate")
    checker=load("narrow_copy_source_checks",HERE/"source_checks.py")
    author=load("narrow_copy_author",HERE/"emit.py")
    for p in [HERE/"source_checks.py",HERE/"emit.py",Path(__file__)]:
        ast.parse(capture(p),filename=str(p))
    before=checker.functions(original)
    need(len(before)==PARENT_FUNCTIONS,"complete original2269 function population")
    need(not any("narrow_copy" in n for n in before),"no existing narrow_copy implementation")
    # A conservative whole-source constant census. No partial dispatcher inference.
    need(re.search(rb'const\(\) \{"value":'+str(author.WIRE).encode()+rb'\}',original) is None,
         "new opcode absent from every original HIA function")
    emit_before=before["rankn_index_views_emit_response"]
    need(pin(emit_before)==EMIT_PARENT,"entire inherited response emitter")
    expected=author.build(emit_before.decode())
    declared={}
    need({p.name for p in (HERE/"authored").iterdir()}=={n+".hepta" for n in expected},
         "complete authored HIA directory")
    for name,text in expected.items():
        data=capture(HERE/"authored"/(name+".hepta"))
        need(data==text.encode(),"deterministic entire authored body "+name)
        declared[name]=data
    new_names=[n for n in declared if n!="command"]+[FALLBACK]
    need(not set(new_names)&set(before),"new symbols are independent")
    fallback=checker.rename(before["command"],"command",FALLBACK)
    added={n:declared[n] for n in declared if n!="command"};added[FALLBACK]=fallback
    prefix=original[:original.index(b"fn ")]
    candidate=prefix+b"".join(declared["command"] if n=="command" else b for n,b in before.items())+b"".join(added.values())
    after=checker.functions(candidate)
    need(list(after)==list(before)+list(added),"all original order and exact seven appended functions")
    need([n for n in before if before[n]!=after[n]]==["command"],"2268 inherited bodies unchanged")
    restored=checker.rename(after[FALLBACK],FALLBACK,"command")
    inverse=prefix+b"".join(restored if n=="command" else after[n] for n in before)
    need(inverse==original,"complete byte-for-byte fixed-main parent inverse")
    old_external={x.decode() for body in before.values() for x in CALL.findall(body)}-set(before)
    new_external={x.decode() for body in after.values() for x in CALL.findall(body)}-set(after)
    need(new_external==old_external,"no new external runtime dependency")
    typed=checker.typed_edges(after,["command"]+list(added))
    for name,p in UPSTREAM.items():
        need(pin(capture(HERE/"upstream"/name))==p,"whole frozen upstream source "+name)
    need(b"Tensor& narrow_copy_dense_cpu_out(" in captured[str((HERE/"upstream/TensorShape.cpp").resolve())],
         "real upstream implementation retained")
    for p,data in captured.items():need(read(Path(p))==data,"final complete input readback")
    report=dict(schema="heptatorch.rankn-narrow-copy-main7fbd.source.v1",
        status="PASS_SOURCE_ONLY",main=MAIN,parent=PARENT,candidate=pin(candidate),
        functions=len(after),unchanged_parent_functions=PARENT_FUNCTIONS-1,
        changed_parent_functions=["command"],added_functions=list(added),
        full_parent_inverse=True,complete_order_preserved=True,wire=author.WIRE,
        declaration="narrow_copy(Tensor self, int dim, SymInt start, SymInt length) -> Tensor",
        derivative="slice_backward_wrapper(grad,self.sym_sizes(),dim,start,start+length,1); auto_linear — NOT IMPLEMENTED",
        scope=dict(cpu=True,dtypes=[0,1,2,4,5,6],rank=[1,64],noAD=True,forward_only=True,
            symbolic_dimensions=False,out_variant=False,sparse=False,accelerators=False,
            independent_contiguous_storage=True,
            bool_contiguous_source="preserve original raw byte through upstream memcpy path",
            bool_noncontiguous_source="canonical0/1 from upstream expect_contiguous copy path",
            non_bool_bits="preserved without scalar conversion",
            empty_result="allocate fresh canonical descriptor, skip all source-data reads",
            source_version="unchanged",result_version="fresh inherited descriptor initialization",
            resource_policy="unchanged original Owner allocation and whole-frame rollback",
            no_temporary_public_view=True),
        operation=closure(after,"rankn_narrow_copy_tensor"),
        delegation=closure(after,FALLBACK),typed_new_bodies=typed,
        inputs={p:pin(data) for p,data in captured.items()},
        compiler_executed=False,native_executed=False,Torch_executed=False,
        whole_native_declaration_qualified=False,whole_derivative_qualified=False,
        full_pytorch_rewrite_complete=False)
    inverse_record=dict(schema="heptatorch.narrow-copy.whole-inverse.v1",parent=PARENT,candidate=pin(candidate),
        main=MAIN,full_command_before=before["command"].decode(),full_command_after=declared["command"].decode(),
        full_fallback=fallback.decode(),full_added_bodies={n:b.decode() for n,b in added.items()},
        complete_original_function_order=list(before),complete_new_function_order=list(after),
        unchanged_body_pins={n:pin(b) for n,b in before.items() if n!="command"},
        operation_dependency_bodies={n:after[n].decode() for n in report["operation"]["members"] if n not in added})
    return candidate,report,inverse_record

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--parent",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    raw,report,inverse=compose(a.parent)
    a.output.mkdir(parents=True,exist_ok=False)
    for n,b in [("aggregate.hepta",raw),("source-admission.json",json_bytes(report)),("whole-inverse.json",json_bytes(inverse))]:
        target=a.output/n
        with target.open("xb") as f:f.write(b)
        need(read(target)==b,"full composed output reread")
    print(json.dumps({k:report[k] for k in ["status","main","parent","candidate","functions","unchanged_parent_functions","wire"]},sort_keys=True))
if __name__=="__main__":main()
