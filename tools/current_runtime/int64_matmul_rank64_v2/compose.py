#!/usr/bin/env python3
"""Retain the complete Int64 v1 arithmetic and add its strict rank-N publication route."""
import argparse, ast, hashlib, importlib.util, json, re, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=9476461,sha256="7654b3317000efa70cb543ddb22d7bccce29790913794edd132b26bbd2eff252")
BASIS=dict(bytes=12760,sha256="2467cc360b9178e007b9929939b05657cc16ac5bb6a3c15efa0c56d9c812aa51")
PUBLISH=dict(bytes=10248,sha256="c46746ba55e70e85bec53c997bf0296d165cfba1e1c632a4028804447eff7273")
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):
    if isinstance(b,str):b=b.encode()
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated complete source producer")
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    basis=(HERE/"basis-int64-v1-compose.py").read_bytes();need(pin(basis)==BASIS,"entire original v1 producer")
    sp=importlib.util.spec_from_file_location("int64_v2_whole_original_composer",HERE/"basis-int64-v1-compose.py")
    B=importlib.util.module_from_spec(sp);sp.loader.exec_module(B)
    raw=B.read(a.parent);need(pin(raw)==PARENT,"complete frozen2846 parent")
    text=raw.decode();old=B.functions(text);need(len(old)==2846 and "int64mm_v1_" not in text and "int64mm_v2_" not in text,"whole parent and fresh namespaces")
    fixed=json.loads(B.read(HERE/"original-functions.json"))
    for name,body in fixed["functions"].items():need(old[name]==body,"entire arithmetic dependency "+name)
    published=B.read(HERE/"original-publish.hepta")
    need(pin(published)==PUBLISH and old["matmulrankn2791_publish"].encode()==published,"whole original publisher body on actual parent")
    new,replaced,inverses=B.derive(old)
    v1_new=dict(new);v1_replaced=dict(replaced)
    original=published.decode();special=original;edits=[]
    for before,after in [
        ("fn matmulrankn2791_publish(","fn int64mm_v2_publish("),
        ('v20:u64 = const() {"value":0}','v20:u64 = const() {"value":2}'),
        ('v22:u64 = const() {"value":4}','v22:u64 = const() {"value":2}')]:
        need(special.count(before)==1 and after not in special,"exact dtype2 publication specialization")
        special=special.replace(before,after);edits.append(dict(before=before,after=after,count=1))
    inverse=special
    for e in reversed(edits):
        need(inverse.count(e["after"])==e["count"],"publisher inverse count")
        inverse=inverse.replace(e["after"],e["before"])
    need(inverse==original,"all original publication predicates recovered")
    new["int64mm_v2_publish"]=special
    previous=original.replace("fn matmulrankn2791_publish(","fn int64mm_v2_previous_publish(")
    need(previous.replace("fn int64mm_v2_previous_publish(","fn matmulrankn2791_publish(")==original,"entire original publication alias")
    new["int64mm_v2_previous_publish"]=previous
    dsl=B.read(HERE/"basis-hia-dsl.py");need(pin(dsl)==B.DSL,"whole original HIA DSL")
    nodes=[n for n in ast.parse(dsl).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in ("need","args","Function","result","error")]
    env=dict(json=json,PREFIX="int64mm_v2_");exec(compile(ast.Module(body=nodes,type_ignores=[]),str(HERE/"basis-hia-dsl.py"),"exec"),env)
    F,args,result=[env[n] for n in ("Function","args","result")]
    def eq(f,v,c):return f.op("compare.eq",v,f.const(c))
    f=F("publish_wrapper",args("s","node","opcode"));s,node,op=f.start
    f.branch(eq(f,op,32),"inspect",[s,node,op],"previous",[s,node,op])
    s,node,op=f.block("inspect",args("s","node","opcode"))
    f.branch(eq(f,f.call("rankn_previous_valid",s,node),1),"dtype",[s,node,op],"zero",[])
    s,node,op=f.block("dtype",args("s","node","opcode"))
    f.branch(eq(f,f.call("tensor_dtype",s,node),2),"integer",[s,node,op],"previous",[s,node,op])
    s,node,op=f.block("integer",args("s","node","opcode"));f.ret(f.own("publish",s,node,op))
    s,node,op=f.block("previous",args("s","node","opcode"));f.ret(f.own("previous_publish",s,node,op))
    result(f,"zero",0)
    replaced["matmulrankn2791_publish"]=f.done().replace("fn int64mm_v2_publish_wrapper(","fn matmulrankn2791_publish(")
    need(len(new)==10 and len(replaced)==3 and all(new[n]==b for n,b in v1_new.items()) and all(replaced[n]==b for n,b in v1_replaced.items()),"all eight original Int64 additions and both original entry wrappers unchanged")
    emitted=text
    for name,body in replaced.items():
        need(emitted.count(old[name])==1,"one full replacement");emitted=emitted.replace(old[name],body)
    for body in new.values():emitted+=body
    recovered=emitted
    for body in reversed(list(new.values())):
        need(recovered.endswith(body),"new complete suffix inverse");recovered=recovered[:-len(body)]
    for name,body in replaced.items():
        need(recovered.count(body)==1,"whole replacement inverse count");recovered=recovered.replace(body,old[name])
    need(recovered==text,"entire original2846 parent recovered")
    current=B.functions(emitted)
    need(len(current)==2856 and all(current[n]==b for n,b in old.items() if n not in replaced),"all2843 other parent bodies unchanged")
    external=B.check_calls(old,current)
    report=dict(schema="heptatorch.int64-matmul2856-publication.source.v2",status="PASS_COMPLETE_SOURCE_INVERSE",parent=pin(raw),source=pin(emitted),functions=len(current),
        added_functions=list(new),changed_functions=list(replaced),original_unchanged_functions=2843,complete_parent_inverse=True,whole_parent_inverse=True,
        clone_inverses=inverses,whole_changed_original_bodies={n:old[n] for n in replaced},publication_specialization=dict(original=PUBLISH,derived=pin(special),edits=edits,whole_original_inverse=True),
        entire_v1_integer_arithmetic_and_entry_bodies_unchanged=True,original_noninteger_publication_alias=pin(previous),native_call_arity_checked=True,native_call_DAG_checked=True,external_calls=external,
        supported_dtype=2,supported_ranks=[1,64],integer_arithmetic="native modulo-2^64 multiply and add",gradient_supported=False,other_dtype_routes_unchanged=True,
        native_executed=False,numerical_qualified=False,full_pytorch_rewrite_complete=False)
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"aggregate.hepta").write_bytes(emitted.encode())
    (a.output/"complete-delta.hepta").write_text("\n".join([*replaced.values(),*new.values()]))
    (a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    need(B.read(a.parent)==raw,"complete parent remained unchanged")
    print(json.dumps({n:report[n] for n in ("status","source","functions","added_functions","changed_functions")}),flush=True)
if __name__=="__main__":main()
