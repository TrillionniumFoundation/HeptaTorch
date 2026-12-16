#!/usr/bin/env python3
"""Emit bounded native AsStrided graph chains over contiguous intermediate inputs.

All gradient reductions, scatter, accumulation, graph edges and temporary
ownership execute in emitted HIA. Python emits source and proves full inverses.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
PARENT_BYTES = 7488149
PARENT_SHA256 = "99e4dcf62a115bd1fc757d97c4250f712562e8f523f0a11d7cdb93724412bb5d"
PARENT_FUNCTIONS = 2398
FUNCTIONS = 2409
PREFIX = "stridedchain2409_"
DSL = HERE.parent / "rankn_strided_autograd_v1/emit.py"
DSL_SHA256 = "22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77"
FUNCTION = re.compile(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
WRAPPERS = {"strided60015_node_valid": PREFIX+"node_valid", "command": PREFIX+"dispatch"}
ALIASES = {"strided60015_node_valid": PREFIX+"previous_node_valid", "command": PREFIX+"previous_command"}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    if isinstance(raw,str):
        raw=raw.encode()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def generate(parent):
    need(identity(parent)==dict(bytes=PARENT_BYTES,sha256=PARENT_SHA256),"exact entire frozen2398 parent")
    text=parent.decode()
    matches=list(FUNCTION.finditer(text))
    originals={m[1]:m[0] for m in matches}
    need(len(matches)==len(originals)==PARENT_FUNCTIONS and PREFIX not in text and '"value":60016}' not in text,
         "all2398 unique original functions and absent successor namespace")
    dsl_raw=DSL.read_bytes()
    need(identity(dsl_raw)["sha256"]==DSL_SHA256,"whole fixed HIA emitter primitives")
    spec=importlib.util.spec_from_file_location("chain2409_exact_original_hia_dsl",DSL)
    dsl=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dsl)

    class Function(dsl.Function):
        def __init__(self,suffix,arguments):
            super().__init__(suffix,arguments)
            self.name=PREFIX+suffix
        def own(self,suffix,*values):
            return self.call(PREFIX+suffix,*values)

    args=dsl.args
    bodies={}
    inverses=[]

    def add(f):
        need(f.name not in bodies,"one complete native function")
        bodies[f.name]=f.done()

    def clone(old_name,suffix,changes):
        old=originals[old_name]
        new_name=PREFIX+suffix
        edits=[("fn "+old_name+"(","fn "+new_name+"("),*changes]
        current=old
        log=[]
        for before,after in edits:
            count=current.count(before)
            need(count==1 and after not in current,("one exact whole-function specialization",old_name,before))
            current=current.replace(before,after)
            log.append(dict(before=before,after=after,count=count))
        restored=current
        for e in reversed(log):
            need(restored.count(e["after"])==e["count"],"exact complete inverse cardinality")
            restored=restored.replace(e["after"],e["before"])
        need(restored==old and new_name not in bodies,"entire parent native function restored")
        bodies[new_name]=current
        inverses.append(dict(original_name=old_name,emitted_name=new_name,original=identity(old),
            emitted=identity(current),edits=log,complete_original_inverse=True))

    # The entire direct-view validator is preserved. This specialization binds
    # its existing root checks to the real _base root (640), while chain_depth
    # separately verifies every immediate autograd parent edge (48).
    clone("strided60015_view_valid","root_view_valid",[
        ('av225:u64 = const() {"value":48}','av225:u64 = const() {"value":640}'),
        ('av23:u64 = call(av5,av22) {"function":"getw"}','av23:u64 = const() {"value":0}'),
        ('av43:u64 = call(av5,av42) {"function":"getw"}','av43:u64 = const() {"value":0}')])

    f=Function("chain_depth",args("s","view"))
    s,view=f.start
    valid=f.own("root_view_valid",s,view)
    f.branch(f.op("compare.eq",valid,f.const(1)),"root",[s,view],"zero",[])
    s,view=f.block("root",args("s","view"))
    vp=f.call("dptr",s,view)
    root=f.load(s,vp,640)
    f.jump("loop",[s,view,root,f.const(0)])
    s,node,root,depth=f.block("loop",args("s","node","root","depth"))
    f.branch(f.op("compare.lt",depth,f.const(8)),"validate",[s,node,root,depth],"zero",[])
    s,node,root,depth=f.block("validate",args("s","node","root","depth"))
    valid=f.own("root_view_valid",s,node)
    f.branch(f.op("compare.eq",valid,f.const(1)),"edge",[s,node,root,depth],"zero",[])
    s,node,root,depth=f.block("edge",args("s","node","root","depth"))
    np=f.call("dptr",s,node)
    parent=f.load(s,np,48)
    same=f.op("compare.eq",f.load(s,np,640),root)
    bounded=f.op("compare.le",f.load(s,np,8),f.const(4096))
    graph_owned=f.op("compare.eq",f.load(s,np,208),f.load(s,np,88))
    valid=f.op("bool.and",f.op("bool.and",same,bounded),graph_owned)
    f.branch(valid,"parent_header",[s,node,parent,root,depth],"zero",[])
    s,node,parent,root,depth=f.block("parent_header",args("s","node","parent","root","depth"))
    valid=f.call("strided60015_header",s,parent)
    f.branch(f.op("compare.eq",valid,f.const(1)),"generation",[s,node,parent,root,depth],"zero",[])
    s,node,parent,root,depth=f.block("generation",args("s","node","parent","root","depth"))
    np=f.call("dptr",s,node)
    pp=f.call("dptr",s,parent)
    ordered=f.op("compare.lt",f.load(s,pp,320),f.load(s,np,320))
    f.branch(ordered,"root_or_intermediate",[s,parent,root,depth,pp],"zero",[])
    s,parent,root,depth,pp=f.block("root_or_intermediate",args("s","parent","root","depth","pp"))
    f.branch(f.op("compare.eq",parent,root),"done",[depth],"intermediate",[s,parent,root,depth,pp])
    s,parent,root,depth,pp=f.block("intermediate",args("s","parent","root","depth","pp"))
    contiguous=f.call("strided60015_contiguous",s,parent)
    bounded=f.op("compare.le",f.load(s,pp,8),f.const(256))
    valid=f.op("bool.and",f.op("compare.eq",contiguous,f.const(1)),bounded)
    f.branch(valid,"loop",[s,parent,root,f.op("int.add.wrap",depth,f.const(1))],"zero",[])
    depth,=f.block("done",args("depth"))
    f.ret(f.op("int.add.wrap",depth,f.const(1)))
    dsl.result(f,"zero",0)
    add(f)

    f=Function("view_valid",args("s","view"))
    s,view=f.start
    previous=f.call("strided60015_view_valid",s,view)
    f.branch(f.op("compare.eq",previous,f.const(1)),"yes",[],"chain",[s,view])
    s,view=f.block("chain",args("s","view"))
    depth=f.own("chain_depth",s,view)
    f.ret(f.choose(f.op("compare.ne",depth,f.const(0)),f.const(1),f.const(0)))
    dsl.result(f,"yes",1)
    add(f)

    f=Function("parent_valid",args("s","parent"))
    s,parent=f.start
    leaf=f.call("strided60015_leaf_valid",s,parent)
    f.branch(f.op("compare.eq",leaf,f.const(1)),"yes",[],"chain",[s,parent])
    s,parent=f.block("chain",args("s","parent"))
    depth=f.own("chain_depth",s,parent)
    valid=f.op("bool.and",f.op("compare.gt",depth,f.const(0)),f.op("compare.lt",depth,f.const(8)))
    f.branch(valid,"layout",[s,parent],"no",[])
    s,parent=f.block("layout",args("s","parent"))
    pp=f.call("dptr",s,parent)
    contiguous=f.call("strided60015_contiguous",s,parent)
    valid=f.op("bool.and",f.op("compare.eq",contiguous,f.const(1)),
               f.op("compare.le",f.load(s,pp,8),f.const(256)))
    f.ret(f.choose(valid,f.const(1),f.const(0)))
    dsl.result(f,"yes",1)
    dsl.result(f,"no",0)
    add(f)

    # Complete original geometry, alias creation, root retain, record and final
    # validation remain byte-identical except the immediate-parent admission.
    clone("strided60015_make","make",[
        ('"function":"strided60015_leaf_valid"','"function":"'+PREFIX+'parent_valid"'),
        ('"function":"strided60015_view_valid"','"function":"'+PREFIX+'view_valid"')])

    # Each edge receives its own genuine native VJP. A logical crop at each
    # intermediate input is essential: scatter directly into root Storage would
    # incorrectly preserve positions outside an intermediate's logical span.
    f=Function("contribution",args("s","view","seed"))
    s,view,seed=f.start
    f.jump("loop",[s,view,seed,seed,f.const(8)])
    s,view,seed,external,remaining=f.block("loop",args("s","view","seed","external","remaining"))
    f.branch(f.op("compare.gt",remaining,f.const(0)),"parent",[s,view,seed,external,remaining],"corrupt",[s])
    s,view,seed,external,remaining=f.block("parent",args("s","view","seed","external","remaining"))
    vp=f.call("dptr",s,view)
    parent=f.load(s,vp,48)
    leaf=f.call("strided60015_leaf_valid",s,parent)
    f.branch(f.op("compare.eq",leaf,f.const(1)),"leaf",[s,view,seed,external],
             "intermediate",[s,view,seed,external,remaining,parent])
    s,view,seed,external=f.block("leaf",args("s","view","seed","external"))
    gradient=f.call("strided60015_contribution",s,view,seed)
    f.branch(f.op("compare.ne",gradient,f.const(0)),"finish_seed",[s,seed,external,gradient],"zero",[])
    s,seed,external,gradient=f.block("finish_seed",args("s","seed","external","gradient"))
    f.branch(f.op("compare.ne",seed,external),"retire_last",[s,seed,gradient],"return",[gradient])
    s,seed,gradient=f.block("retire_last",args("s","seed","gradient"))
    sp=f.call("dptr",s,seed)
    f.put(s,sp,200,f.const(0))
    f.jump("return",[gradient])
    gradient,=f.block("return",args("gradient"))
    f.ret(gradient)
    s,view,seed,external,remaining,parent=f.block("intermediate",args("s","view","seed","external","remaining","parent"))
    gradient=f.call("stridedfix2398_previous_contribution",s,view,seed)
    f.branch(f.op("compare.ne",gradient,f.const(0)),"retire_seed",
             [s,parent,seed,external,remaining,gradient],"zero",[])
    s,parent,seed,external,remaining,gradient=f.block("retire_seed",args("s","parent","seed","external","remaining","gradient"))
    f.branch(f.op("compare.ne",seed,external),"retire_intermediate",
             [s,parent,seed,external,remaining,gradient],"next",[s,parent,external,remaining,gradient])
    s,parent,seed,external,remaining,gradient=f.block("retire_intermediate",args("s","parent","seed","external","remaining","gradient"))
    sp=f.call("dptr",s,seed)
    f.put(s,sp,200,f.const(0))
    f.jump("next",[s,parent,external,remaining,gradient])
    s,parent,external,remaining,gradient=f.block("next",args("s","parent","external","remaining","gradient"))
    f.jump("loop",[s,parent,gradient,external,f.op("int.sub.wrap",remaining,f.const(1))])
    dsl.result(f,"zero",0)
    dsl.error(f,"corrupt",9)
    add(f)

    # Preserve every original seed, finite-input, retain_graph, error, accumulation
    # and finish_command predicate. Only route all edge contributions and bind
    # the final AccumulateGrad to the validated true root.
    clone("strided60015_backward","backward",[
        ('"function":"strided60015_view_valid"','"function":"'+PREFIX+'view_valid"'),
        ('v37:u64 = const() {"value":48}','v37:u64 = const() {"value":640}'),
        ('"function":"strided60015_contribution"','"function":"'+PREFIX+'contribution"')])

    # Extend only whole descriptor admission; keep all old60015 forward/backward
    # guards and its explicit chain refusal unchanged. The new graph endpoint
    # is60016, proven absent from the entire fixed2398 parent.
    f=Function("node_valid",args("s","node"))
    s,node=f.start
    previous=f.own("previous_node_valid",s,node)
    f.branch(f.op("compare.eq",previous,f.const(1)),"yes",[],"chain",[s,node])
    s,node=f.block("chain",args("s","node"))
    depth=f.own("chain_depth",s,node)
    f.ret(f.choose(f.op("compare.ne",depth,f.const(0)),f.const(1),f.const(0)))
    dsl.result(f,"yes",1)
    add(f)

    clone("strided60015_response","response",[
        ('{"value":60015}','{"value":60016}')])
    clone("strided60015_command","command",[
        ('"function":"strided60015_make"','"function":"'+PREFIX+'make"'),
        ('"function":"strided60015_backward"','"function":"'+PREFIX+'backward"'),
        ('"function":"strided60015_response"','"function":"'+PREFIX+'response"')])
    f=Function("dispatch",args("r","o","s","rec","at","floor"))
    r,o,s,rec,at,floor=f.start
    opcode=f.call("getr",r,rec)
    f.branch(f.op("compare.eq",opcode,f.const(60016)),"selected",[r,o,s,rec,at,floor],
             "previous",[r,o,s,rec,at,floor])
    r,o,s,rec,at,floor=f.block("selected",args("r","o","s","rec","at","floor"))
    f.ret(f.own("command",r,o,s,rec,at,floor))
    r,o,s,rec,at,floor=f.block("previous",args("r","o","s","rec","at","floor"))
    f.ret(f.own("previous_command",r,o,s,rec,at,floor))
    add(f)

    need(len(bodies)==11 and DSL.read_bytes()==dsl_raw,"eleven complete native functions and fixed DSL bytes")
    generated="".join(bodies.values())
    available=set(originals)|set(bodies)|set(ALIASES.values())
    calls=set(re.findall(r'"function":"([^"]+)"',generated))
    need(calls<=available,("all exact native callees resolve",sorted(calls-available)))
    report=dict(schema="heptatorch.strided-chained-autograd.native-emission.v1",
        status="SOURCE_ONLY_NATIVE_CHAIN_EMISSION_WITH_COMPLETE_PARENT_IDENTITIES",
        parent=identity(parent),parent_functions=PARENT_FUNCTIONS,source=identity(generated),
        functions={name:identity(body) for name,body in bodies.items()},
        complete_function_inverses=inverses,original_hia_dsl=dict(
            repository_path="tools/current_runtime/rankn_strided_autograd_v1/emit.py",**identity(dsl_raw)),
        wrapper_names=list(WRAPPERS),deferred_exact_parent_aliases=list(ALIASES.values()),
        existing_opcode_preserved=60015,new_opcodes=[60016],opcode_unused_in_complete_parent=True,dtype_ids=[0],ranks=[5,64],
        root_contiguous_leaf=True,root_elements_limit=256,intermediate_contiguous=True,
        intermediate_elements_limit=256,output_elements_limit=4096,maximum_view_depth=8,
        immediate_graph_parent_edges_preserved=True,true_root_lifetime_preserved=True,
        native_VJP_for_every_edge=True,intermediate_logical_cropping=True,
        original_leaf_gradient_layout_contract_unchanged=True,
        obsolete_temporaries_retired_only_after_native_consumption=True,
        external_seed_ownership_unchanged=True,create_graph=False,retained_nonleaf_gradient=False,
        overlapping_intermediate_inputs=False,native_executed=False,torch_executed=False,
        runtime_qualified=False,full_pytorch_rewrite_complete=False)
    return generated,report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    source,report=generate(args.parent.read_bytes())
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"kernels.hepta").write_text(source)
    (args.output/"emission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps(dict(status=report["status"],functions=len(report["functions"]),source=report["source"])))


if __name__=="__main__":
    main()
