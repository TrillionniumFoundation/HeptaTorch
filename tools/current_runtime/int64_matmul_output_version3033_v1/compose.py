#!/usr/bin/env python3
"""Restore the existing vector-matrix output Version convention for native Int64."""
import argparse,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=9933377,sha256="4d8699975dbb49f11f90109bdba7b9e36b031b49e179dad7809e2dfab36113e7")
TARGET="int64mm_v1_tensor"
BEFORE=dict(bytes=15866,sha256="f999451045fe3df2b5c4a7d249cfc1233f9e5cae0368500b2d7cb3af6b572017")
HELPER=dict(bytes=626,sha256="e4106d2b66e0c5d305b77bce08b9eeddb7997f4cdf57522e632354085659ecd9")
MARKER='block fill(fill_s:mutbuf,fill_a:u64,fill_b:u64,fill_dtype:u64,fill_batchrank:u64,fill_rows:u64,fill_columns:u64,fill_inner:u64,fill_node:u64)\n'
INSERT='  int64_result_version:u64 = call(fill_s,fill_node,fill_a,fill_b) {"function":"matmul_output_version"}\n'
FUNCTION=re.compile(r"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
CALL=re.compile(r'\bcall\(([^\n)]*)\) \{"function":"(\w+)"\}')
def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):
    if isinstance(raw,str):raw=raw.encode("ascii")
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    path=Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"ordinary complete single-link input "+str(path))
    raw=path.read_bytes();b=path.lstat()
    need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input "+str(path))
    return raw
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def functions(text):
    rows=list(FUNCTION.finditer(text));result={m[1]:m[0] for m in rows}
    need(len(rows)==len(result)==len(re.findall(r"^fn ",text,re.M)),"complete unique HIA functions")
    return result
def save(path,value):
    with Path(path).open("x") as stream:stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def derive(old):
    """Return additions, replacements and proof for a complete current function mapping."""
    before=old[TARGET];helper=old["matmul_output_version"]
    need(pin(before)==BEFORE and before==read(HERE/"original-int64-tensor.hepta").decode("ascii"),"whole original Int64 constructor body")
    need(pin(helper)==HELPER and helper==read(HERE/"matmul-output-version.hepta").decode("ascii"),"whole existing output Version convention")
    need(before.count(MARKER)==1 and INSERT not in before and "int64_result_version" not in before,"one fresh result fill entry and fresh SSA name")
    after=before.replace(MARKER,MARKER+INSERT,1)
    need(after.count(INSERT)==1 and after.replace(INSERT,"",1)==before,"every original constructor byte restored")
    need(after==read(HERE/"fixed-int64-tensor.hepta").decode("ascii"),"complete readable fixed HIA body")
    old_calls={callee for _,callee in CALL.findall(before)}
    new_calls={callee for _,callee in CALL.findall(after)}
    need(new_calls==old_calls|{"matmul_output_version"} and "matmul_output_version" not in old_calls,"one existing native dependency added")
    need(new_calls<=set(old),"all direct constructor dependencies exist in current runtime")
    closure=set();todo=["matmul_output_version"]
    while todo:
        name=todo.pop()
        if name in closure:continue
        need(name in old,"version helper closure contains no new external call")
        closure.add(name);todo.extend(callee for _,callee in CALL.findall(old[name]) if callee not in closure)
    proof=dict(schema="heptatorch.int64-vector-matrix-version.whole-function-graft.v1",
        target=TARGET,original=pin(before),derived=pin(after),helper=pin(helper),
        insert_after=MARKER,insert=INSERT,whole_original_function_inverse=True,
        original_body=before,derived_body=after,
        existing_direct_dependencies={n:pin(old[n]) for n in sorted(new_calls)},
        unchanged_version_helper_closure={n:pin(old[n]) for n in sorted(closure)},
        added_functions=[],changed_functions=[TARGET],
        rule="call existing matmul_output_version(s,result,left,right) before filling the fresh result",
        inferred_shape_domain="left rank 1 and right rank 2, independent of output and contraction sizes",
        native_executed=False,numerical_qualification_transferred=False)
    return {},{TARGET:after},proof
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"real isolated complete source gate")
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",required=True,type=Path);p.add_argument("--output",required=True,type=Path);a=p.parse_args()
    index_raw=read(HERE/"source-index.json");index=json.loads(index_raw)
    census={q.relative_to(HERE).as_posix() for q in HERE.rglob("*") if q.is_file()}
    need(census==set(index["files"])|{"source-index.json"},"complete frozen source census")
    inputs={str(HERE/"source-index.json"):pin(index_raw)}
    for name,want in index["files"].items():
        raw=read(HERE/name);need(pin(raw)==want,"complete frozen source "+name);inputs[str(HERE/name)]=pin(raw)
    raw=read(a.parent);need(pin(raw)==PARENT,"whole original actual3033 parent")
    inputs[str(a.parent)]=pin(raw);text=raw.decode("ascii");old=functions(text)
    need(len(old)==3033,"original complete3033 function population")
    new,replacements,graft=derive(old);need(not new and list(replacements)==[TARGET],"one complete existing function only")
    emitted=text.replace(old[TARGET],replacements[TARGET],1)
    need(text.count(old[TARGET])==emitted.count(replacements[TARGET])==1,"one whole old and new constructor")
    recovered=emitted.replace(replacements[TARGET],old[TARGET],1)
    need(recovered==text,"entire parent source byte inverse")
    current=functions(emitted)
    need(set(current)==set(old) and len(current)==3033,"same complete3033 function population")
    need(all(current[n]==b for n,b in old.items() if n!=TARGET),"all3032 other complete function bodies unchanged")
    need(FUNCTION.sub("",text)==FUNCTION.sub("",emitted),"all nonfunction source bytes unchanged")
    B=module(HERE/"basis-int64-compose.py","int64_version_original_call_checker")
    C=module(HERE/"basis-source-checker.py","int64_version_original_ssa_checker")
    external=B.check_calls(old,current)
    for name,body in current.items():C.check_function(name,body.encode("ascii"))
    report=dict(schema="heptatorch.int64-vector-matrix-version3033.source.v1",
        status="PASS_COMPLETE_SOURCE_INVERSE",parent=pin(raw),source=pin(emitted),
        parent_functions=3033,functions=3033,changed_functions=[TARGET],added_functions=[],
        original_unchanged_functions=3032,complete_parent_inverse=True,whole_parent_inverse=True,
        whole_function_graft=graft,all_function_SSA_and_block_arities_checked=True,
        all_native_call_arities_checked=True,native_call_DAG_checked=True,external_calls=external,
        inputs=inputs,native_executed=False,runtime_qualified=False,numerical_qualification_transferred=False,
        original3033_strict92_outcome="FAIL: vector_matrix.result.version native0 reference1",
        full_pytorch_rewrite_complete=False)
    a.output.mkdir(parents=True,exist_ok=False)
    with (a.output/"aggregate.hepta").open("xb") as stream:stream.write(emitted.encode("ascii"))
    save(a.output/"source-admission.json",report)
    for name,want in inputs.items():need(pin(read(name))==want,"all complete source inputs unchanged")
    print(json.dumps({k:report[k] for k in ("status","source","functions","changed_functions","original_unchanged_functions","whole_parent_inverse")}),flush=True)
if __name__=="__main__":main()
