#!/usr/bin/env python3
"""Signed Int64-only matmul overlay on the complete current training2962 source."""
import argparse, ast, hashlib, importlib.util, json, re, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT={"bytes":9680608,"sha256":"4836bfe73403e3cbd3e46d7f0310d54a0ccf8853095d59b5b79a25421d329441"}
BASIS={"bytes":12760,"sha256":"2467cc360b9178e007b9929939b05657cc16ac5bb6a3c15efa0c56d9c812aa51"}
PUBLISH={"bytes":10248,"sha256":"c46746ba55e70e85bec53c997bf0296d165cfba1e1c632a4028804447eff7273"}
SAME=("dtype_width","rankn_f64_binary_store","rankn_i64_binary_admit","rankn_i64_binary_available","rankn_i64_binary_count","rankn_i64_binary_strides","rankn_make_descriptor","rankn_previous_public_node","rankn_previous_valid","rankn_views_admit","typed_load","typed_store")
MISSING=("matmulrankn2791_fill","matmulrankn2791_offset_add","matmulrankn2791_point","matmulrankn2791_tensor","matmulrankn2791_value")
def need(v,m):
    if not v: raise ValueError(m)
def pin(b):
    if isinstance(b,str):b=b.encode()
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,j):
    with p.open("x") as f:f.write(json.dumps(j,sort_keys=True,indent=2)+"\n")
def basis():
    raw=(HERE/"basis-int64-v1-compose.py").read_bytes();need(pin(raw)==BASIS,"complete original Int64 producer")
    spec=importlib.util.spec_from_file_location("int64_unified2962_original_producer",HERE/"basis-int64-v1-compose.py")
    B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
    return B
def change(text,edits,expected_count=1):
    current=text;proof=[]
    for before,after in edits:
        need(current.count(before)==expected_count and after not in current,"exact complete-body specialization count")
        current=current.replace(before,after);proof.append(dict(before=before,after=after,count=expected_count))
    inverse=current
    for x in reversed(proof):
        need(inverse.count(x["after"])==x["count"],"complete inverse count")
        inverse=inverse.replace(x["after"],x["before"])
    need(inverse==text,"whole original specialized body restored")
    return current,dict(original=pin(text),derived=pin(current),edits=proof,whole_original_inverse=True)
def derive(old,B):
    fixed=json.loads(B.read(HERE/"original-functions.json"))["functions"]
    need(not any(n.startswith(("int64mm_v1_","int64mm_v2_","int64mm2962_")) for n in old),"fresh Int64 namespaces")
    for n in SAME:need(old[n]==fixed[n],"unchanged complete arithmetic dependency "+n)
    need(all(n not in old for n in MISSING) and "matmulrankn2791_publish" not in old,"explicit missing current rank-N contraction helpers")
    # The modern typed-view descriptor wrapper is retained in full. Its exact
    # predecessor relationship is checked, not replaced by the older reader.
    descriptor,descriptor_inverse=change(fixed["rankn_descriptor_valid"],[
        ('"function":"typedview2732_view_valid"','"function":"typedview2765_view_valid"'),
        ('"function":"typedview2732_previous_rankn_descriptor_valid"','"function":"typedview2765_previous_rankn_descriptor_valid"')])
    need(old["rankn_descriptor_valid"]==descriptor,"entire modern descriptor wrapper retained")
    template=dict(old)
    for n in MISSING:template[n]=fixed[n]
    new,replaced,inverses=B.derive(template)
    need(len(new)==8 and set(replaced)=={"matmul","command_argument"},"original arithmetic derivation and current complete aliases")
    # All six arithmetic bodies initially match the original exact2856 producer.
    arithmetic_before={n:pin(b) for n,b in new.items() if n not in ("int64mm_v1_previous_matmul","int64mm_v1_previous_argument")}
    value,value_inverse=change(new["int64mm_v1_value"],[
        ('"function":"matmulrankn2791_offset_add"','"function":"int64mm2962_offset_add"')],3)
    new["int64mm_v1_value"]=value
    offset,offset_inverse=change(fixed["matmulrankn2791_offset_add"],[
        ("fn matmulrankn2791_offset_add(","fn int64mm2962_offset_add(")])
    new["int64mm2962_offset_add"]=offset
    original=B.read(HERE/"original-publish.hepta")
    need(pin(original)==PUBLISH,"whole original rank-N publisher")
    special,publication_inverse=change(original.decode(),[
        ("fn matmulrankn2791_publish(","fn int64mm_v2_publish("),
        ('v20:u64 = const() {"value":0}','v20:u64 = const() {"value":2}'),
        ('v22:u64 = const() {"value":4}','v22:u64 = const() {"value":2}')])
    new["int64mm_v2_publish"]=special
    dsl=B.read(HERE/"basis-hia-dsl.py");need(pin(dsl)==B.DSL,"complete original HIA DSL")
    nodes=[n for n in ast.parse(dsl).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in ("need","args","Function","result","error")]
    env=dict(json=json,PREFIX="int64mm2962_")
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(HERE/"basis-hia-dsl.py"),"exec"),env)
    F,args,result=[env[n] for n in ("Function","args","result")]
    def eq(f,v,c):return f.op("compare.eq",v,f.const(c))
    f=F("publish",args("s","node","opcode"));s,node,op=f.start
    f.branch(eq(f,op,32),"inspect",[s,node,op],"previous",[s,node])
    s,node,op=f.block("inspect",args("s","node","opcode"))
    f.branch(eq(f,f.call("rankn_previous_valid",s,node),1),"dtype",[s,node,op],"zero",[])
    s,node,op=f.block("dtype",args("s","node","opcode"))
    f.branch(eq(f,f.call("tensor_dtype",s,node),2),"integer",[s,node,op],"previous",[s,node])
    s,node,op=f.block("integer",args("s","node","opcode"));f.ret(f.call("int64mm_v2_publish",s,node,op))
    s,node=f.block("previous",args("s","node"));f.ret(f.call("publish_tensor",s,node))
    result(f,"zero",0);new[f.name]=f.done()
    # The current command has no previous rank-N publisher. Modify its one
    # original publication call, carrying the existing decoded opcode unchanged.
    command,command_inverse=change(old["softmin_protocol_previous_command"],[
        ('v1940:u64 = call(v1916,v1924) {"function":"publish_tensor"}',
         'v1940:u64 = call(v1916,v1924,v1920) {"function":"int64mm2962_publish"}')])
    replaced["softmin_protocol_previous_command"]=command
    need(len(new)==11 and len(replaced)==3,"eleven exact additions and three entries")
    # The noninteger routes are entire current functions, including F64 training.
    for original_name,alias in (("matmul","int64mm_v1_previous_matmul"),("command_argument","int64mm_v1_previous_argument")):
        need(new[alias].replace("fn "+alias+"(","fn "+original_name+"(")==old[original_name],"complete current public entry retained")
    report=dict(arithmetic_templates={n:pin(fixed[n]) for n in MISSING},
        exact_shared_dependencies={n:pin(old[n]) for n in SAME},
        unchanged_modern_descriptor=pin(descriptor),modern_descriptor_inverse=descriptor_inverse,
        original_six_arithmetic_bodies=arithmetic_before,whole_clone_inverses=inverses,
        integer_value_offset_alias_inverse=value_inverse,complete_offset_helper_inverse=offset_inverse,
        whole_publication_inverse=publication_inverse,whole_current_command_call_inverse=command_inverse,
        complete_current_entry_aliases={n:pin(new[n]) for n in ("int64mm_v1_previous_matmul","int64mm_v1_previous_argument")},
        noninteger_protocol_publication="unchanged publish_tensor(s,node)",signed_dtype=2,ranks=[1,64],AD_supported=False)
    return new,replaced,report
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"real isolated complete producer")
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",required=True,type=Path);p.add_argument("--output",required=True,type=Path);a=p.parse_args()
    B=basis()
    index=json.loads(B.read(HERE/"source-index.json"))
    need(set(index["files"])=={p.name for p in HERE.iterdir() if p.is_file() and p.name!="source-index.json"},"complete source package census")
    for name,expected in index["files"].items():need(pin(B.read(HERE/name))==expected,"complete source input "+name)
    raw=B.read(a.parent);need(pin(raw)==PARENT,"entire current2962 parent")
    text=raw.decode();old=B.functions(text);need(len(old)==2962,"current parent census")
    new,replaced,proof=derive(old,B)
    emitted=text
    for name,body in replaced.items():
        need(emitted.count(old[name])==1,"one full entry replacement");emitted=emitted.replace(old[name],body)
    for body in new.values():emitted+=body
    inverse=emitted
    for body in reversed(list(new.values())):
        need(inverse.endswith(body),"whole added suffix");inverse=inverse[:-len(body)]
    for name,body in replaced.items():
        need(inverse.count(body)==1,"whole replaced inverse");inverse=inverse.replace(body,old[name])
    need(inverse==text,"entire current2962 original recovered")
    current=B.functions(emitted)
    need(len(current)==2973 and all(current[n]==b for n,b in old.items() if n not in replaced),"all2959 other original bodies unchanged")
    external=B.check_calls(old,current)
    report=dict(schema="heptatorch.int64-matmul-unified2962-overlay.source.v1",status="PASS_COMPLETE_CURRENT_PARENT_AND_INTEGER_SOURCE_INVERSE",
        parent=pin(raw),source=pin(emitted),functions=len(current),added_functions=list(new),changed_functions=list(replaced),unchanged_functions=2959,
        whole_parent_inverse=True,whole_changed_original_bodies={n:old[n] for n in replaced},source_inputs=index["files"],proof=proof,
        exact_external_calls=external,complete_call_DAG_and_arity=True,native_executed=False,numerical_qualified=False,
        prior_standalone_qualification_inherited=False,full_pytorch_rewrite_complete=False)
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"aggregate.hepta").write_text(emitted)
    (a.output/"complete-delta.hepta").write_text("\n".join([*replaced.values(),*new.values()]))
    save(a.output/"source-admission.json",report)
    need(B.read(a.parent)==raw,"current parent bytes unchanged after complete derive")
    print(json.dumps({k:report[k] for k in ("status","source","functions","added_functions","changed_functions")}),flush=True)
if __name__=="__main__":main()
