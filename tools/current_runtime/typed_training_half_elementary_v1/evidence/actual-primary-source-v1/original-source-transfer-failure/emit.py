#!/usr/bin/env python3
"""Whole-parent Half/BFloat16 neg and square graphs on the combined2962 image."""
import argparse, hashlib, importlib.util, json, re
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PARENT={"bytes":9649970,"sha256":"4b7aa8d03b681fa8e8ca3e2647ff43a33f09895171c3ead79e5591c21254d4ac"}
PARENT_FUNCTIONS=2962
PREFIX="halfgraph2914_"
DSL="tools/current_runtime/f64_unary_autograd_v1/emit.py"
DSL_PIN={"bytes":37691,"sha256":"67ac190c307b1cd251f3739571d533bfbe50aac197fd1066718297449f8e1aa1"}
CHANGED=("unary","halfclone2806_node_valid","halfclone2806_chain_check",
         "halfclone2806_step","halfclone2806_backward",
         "tensor_row_release","dtype_original_graph_node_release")
FUNCTION=re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",re.M)

def need(ok,message):
    if not ok: raise ValueError(message)
def identity(raw):
    if isinstance(raw,str):raw=raw.encode()
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def partition(raw):
    rows=list(FUNCTION.finditer(raw)); result={m[1].decode():m[0].decode() for m in rows}
    need(len(rows)==len(result)==len(re.findall(rb"^fn ",raw,re.M)),"all unique complete function bodies")
    return result

def generate(parent,repository=None):
    raw=parent if isinstance(parent,bytes) else parent.encode()
    need(identity(raw)==PARENT,"whole fixed2962 parent including separators")
    original=partition(raw);need(len(original)==PARENT_FUNCTIONS and PREFIX.encode() not in raw,"fresh namespace and exact2962 census")
    root=ROOT if repository is None else Path(repository)
    dsl_path=root/DSL;dsl_raw=dsl_path.read_bytes();need(identity(dsl_raw)==DSL_PIN,"whole original generator DSL")
    spec=importlib.util.spec_from_file_location("halfgraph2914_original_native_dsl",dsl_path)
    d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d);d.PREFIX=PREFIX
    F,A,result,error=d.Function,d.args,d.result,d.error
    additions=[]; replacements={}; derivations=[]

    def full_edit(name,new_name,edits,replace=False):
        old=original[name]; text=old
        changes=([("fn "+name+"(","fn "+new_name+"(",1)] if name!=new_name else [])+list(edits)
        log=[]
        for before,after,count in changes:
            need(before!=after and text.count(before)==count and after not in text,
                 "exact complete edit cardinality: "+name)
            text=text.replace(before,after);log.append({"before":before,"after":after,"occurrences":count})
        inverse=text
        for e in reversed(log):
            need(inverse.count(e["after"])==e["occurrences"],"complete inverse cardinality: "+name)
            inverse=inverse.replace(e["after"],e["before"])
        need(inverse==old,"entire original body restored: "+name)
        if replace:replacements[name]=text
        else:additions.append((new_name,text))
        derivations.append({"original_name":name,"effective_name":new_name,
            "original":identity(old),"effective":identity(text),"whole_original_inverse":True,"edits":log})
        return text
    def add(f,name=None):
        if name is not None:f.name=name
        body=f.done()
        if name in CHANGED:replacements[name]=body
        else:additions.append((f.name,body))
    def old_alias(name):
        alias=PREFIX+"previous_"+name
        full_edit(name,alias,[])
        return alias
    aliases={name:old_alias(name) for name in CHANGED}

    # Only privately checked AD operands gain numeric access. Every arithmetic
    # instruction, layout/NaN branch and original allocator body remains whole.
    full_edit("half_neg_tensor",PREFIX+"neg_compute",[
        ('  requires_grad2:bool = compare.ne(grad2,zero2)',
         '  halfgraph_limit2:u64 = const() {"value":1}\n  requires_grad2:bool = compare.gt(grad2,halfgraph_limit2)',1)])
    full_edit("native_half_square",PREFIX+"square_compute",[
        ('  no_grad:bool = compare.eq(grad,zero)',
         '  halfgraph_limit:u64 = const() {"value":1}\n  no_grad:bool = compare.le(grad,halfgraph_limit)',1)])
    full_edit("half_mul_tensor",PREFIX+"multiply_compute",[
        ('  needs_grad2:bool = compare.ne(grad2,zero2)',
         '  halfgraph_limit2:u64 = const() {"value":1}\n  needs_grad2:bool = compare.gt(grad2,halfgraph_limit2)',1)])

    # Clone's full84-word / owned-Storage / Version / retained-gradient structure
    # stays intact. Only graph kind and the two explicitly checked Saved words
    # differ. No descriptor field is projected out.
    full_edit("halfclone2806_clone_structure",PREFIX+"unary_structure",[
        ('  v201:u64 = bit.or(v197,v200)','  v201:u64 = bit.or(v197,v197)',1),
        ('  v209:u64 = bit.or(v205,v208)','  v209:u64 = bit.or(v205,v205)',1),
        ('  v234:u64 = const() {"value":17}\n  v235:bool = compare.eq(v233,v234)',
         '  v234:u64 = const() {"value":6}\n  halfgraph_neg:bool = compare.eq(v233,v234)\n'
         '  halfgraph_square_op:u64 = const() {"value":51}\n'
         '  halfgraph_square:bool = compare.eq(v233,halfgraph_square_op)\n'
         '  v235:bool = bool.or(halfgraph_neg,halfgraph_square)',1),
        ('  ret(v300)\nblock no()',
         '  branch v297 saved(retained_s,retained_node) no()\n'
         'block saved(saved_s:mutbuf,saved_node:u64)\n'
         '  saved_valid:u64 = call(saved_s,saved_node) {"function":"halfgraph2914_saved_state"}\n'
         '  ret(saved_valid)\nblock no()',1)])

    f=F("saved_state",A("s","node"));s,node=f.start;p=f.call("dptr",s,node)
    op=f.load(s,p,40);saved=f.load(s,p,280);freed=f.load(s,p,328);parent=f.load(s,p,48)
    f.branch(f.op("compare.eq",op,f.const(6)),"neg",[saved,freed],"square",[s,parent,saved,freed,op])
    saved,freed=f.block("neg",A("saved","freed"));zero=f.op("bit.or",saved,freed)
    f.ret(f.choose(f.op("compare.eq",zero,f.const(0)),f.const(1),f.const(0)))
    s,parent,saved,freed,op=f.block("square",A("s","parent","saved","freed","op"))
    valid=f.op("bool.and",f.op("compare.eq",op,f.const(51)),f.op("compare.le",freed,f.const(1)))
    f.branch(valid,"state",[s,parent,saved,freed],"no",[])
    s,parent,saved,freed=f.block("state",A("s","parent","saved","freed"))
    f.branch(f.op("compare.eq",freed,f.const(0)),"live",[s,parent,saved],"released",[saved])
    s,parent,saved=f.block("live",A("s","parent","saved"))
    f.ret(f.call("f64ad_saved_valid",s,saved,parent))
    saved,=f.block("released",A("saved"));f.ret(f.choose(f.op("compare.eq",saved,f.const(0)),f.const(1),f.const(0)))
    result(f,"no",0);add(f)

    full_edit("halfclone2806_node_valid","halfclone2806_node_valid",[
        ('  branch v6 parent(clone_s,clone_node) no()',
         '  branch v6 parent(clone_s,clone_node) halfgraph_unary(clone_s,clone_node)\n'
         'block halfgraph_unary(unary_s:mutbuf,unary_node:u64)\n'
         '  unary_valid:u64 = call(unary_s,unary_node) {"function":"halfgraph2914_unary_structure"}\n'
         '  unary_one:u64 = const() {"value":1}\n'
         '  unary_ok:bool = compare.eq(unary_valid,unary_one)\n'
         '  branch unary_ok parent(unary_s,unary_node) no()',1)],True)

    f=F("unary",A("s","operation","node"));s,op,node=f.start
    ok=f.call("valid",s,node);f.branch(f.op("compare.ne",ok,f.const(0)),"kind",[s,op,node],"zero",[])
    s,op,node=f.block("kind",A("s","operation","node"));p=f.call("dptr",s,node)
    dtype=f.load(s,p,576);grad=f.load(s,p,32)
    half=f.op("bool.or",f.op("compare.eq",dtype,f.const(5)),f.op("compare.eq",dtype,f.const(6)))
    operation=f.op("bool.or",f.op("compare.eq",op,f.const(6)),f.op("compare.eq",op,f.const(16)))
    selected=f.op("bool.and",f.op("bool.and",half,operation),f.op("compare.eq",grad,f.const(1)))
    f.branch(selected,"admit",[s,op,node],"legacy",[s,op,node])
    s,op,node=f.block("admit",A("s","operation","node"))
    f.branch(f.op("compare.eq",f.call("halfclone2806_node_valid",s,node),f.const(1)),"compute",[s,op,node],"bad",[s])
    s,op,node=f.block("compute",A("s","operation","node"))
    f.branch(f.op("compare.eq",op,f.const(6)),"negative",[s,op,node],"square",[s,op,node])
    s,op,node=f.block("negative",A("s","operation","node"));y=f.own("neg_compute",s,op,node);f.jump("ready",[s,node,y,f.const(6)])
    s,op,node=f.block("square",A("s","operation","node"));y=f.own("square_compute",s,node);f.jump("ready",[s,node,y,f.const(51)])
    s,node,y,graph=f.block("ready",A("s","node","y","graph"))
    f.branch(f.op("compare.ne",y,f.const(0)),"record",[s,node,y,graph],"zero",[])
    s,node,y,graph=f.block("record",A("s","node","y","graph"));yp=f.call("dptr",s,y)
    f.put(s,yp,32,f.const(1));f.ret(f.call("record",s,y,graph,node,f.const(0)))
    s,op,node=f.block("legacy",A("s","operation","node"));f.ret(f.call(aliases["unary"],s,op,node))
    result(f,"zero",0);error(f,"bad",7);add(f,"unary")

    # Check the entire chain and all Saved versions before any gradient allocation.
    f=F("chain_check",A("s","node"));s,node=f.start
    f.branch(f.op("compare.eq",f.call("halfclone2806_node_valid",s,node),f.const(1)),"loop",[s,node],"bad",[s])
    s,node=f.block("loop",A("s","node"));p=f.call("dptr",s,node);op=f.load(s,p,40);parent=f.load(s,p,48)
    f.branch(f.op("compare.eq",op,f.const(0)),"yes",[],"edge",[s,p,op,parent])
    s,p,op,parent=f.block("edge",A("s","p","operation","parent"))
    f.branch(f.op("compare.eq",op,f.const(51)),"square",[s,p,parent],"loop",[s,parent])
    s,p,parent=f.block("square",A("s","p","parent"));freed=f.load(s,p,328)
    f.branch(f.op("compare.eq",freed,f.const(0)),"saved",[s,p,parent],"freed",[s])
    s,p,parent=f.block("saved",A("s","p","parent"));ok=f.call("graph_saved_check",s,f.load(s,p,280))
    f.branch(f.op("compare.eq",ok,f.const(1)),"loop",[s,parent],"zero",[])
    result(f,"yes",1);result(f,"zero",0);error(f,"freed",5);error(f,"bad",7)
    add(f,"halfclone2806_chain_check")

    # Exact opmath sequence: self * scalar2, round to its original Half dtype,
    # then grad * rounded_scaled_self. Both calls retain the full old kernel.
    f=F("square_gradient",A("s","parent","gradient"));s,parent,gradient=f.start
    dtype=f.call("tensor_dtype",s,parent)
    two=f.call("typed_descriptor",s,f.const(0),f.const(128),f.const(0),f.const(1),dtype)
    f.branch(f.op("compare.ne",two,f.const(0)),"constant",[s,parent,gradient,two],"zero",[])
    s,parent,gradient,two=f.block("constant",A("s","parent","gradient","two"))
    f.call("typed_store",s,f.call("taddr",s,two,f.const(0)),f.const(2),f.const(16384))
    scaled=f.own("multiply_compute",s,f.const(3),parent,two)
    f.branch(f.op("compare.ne",scaled,f.const(0)),"multiply",[s,gradient,scaled],"zero",[])
    s,gradient,scaled=f.block("multiply",A("s","gradient","scaled"))
    f.ret(f.call("half_mul_tensor",s,f.const(3),gradient,scaled))
    result(f,"zero",0);add(f)

    f=F("step",A("s","node","gradient"));s,node,gradient=f.start;p=f.call("dptr",s,node);op=f.load(s,p,40)
    f.branch(f.op("compare.eq",op,f.const(6)),"negative",[s,node,gradient],"square_kind",[s,node,gradient,op])
    s,node,gradient=f.block("negative",A("s","node","gradient"))
    contribution=f.call("half_neg_tensor",s,f.const(6),gradient);f.jump("contribution",[s,node,contribution])
    s,node,gradient,op=f.block("square_kind",A("s","node","gradient","operation"))
    f.branch(f.op("compare.eq",op,f.const(51)),"square",[s,node,gradient],"legacy",[s,node,gradient])
    s,node,gradient=f.block("square",A("s","node","gradient"));p=f.call("dptr",s,node);parent=f.load(s,p,48)
    contribution=f.own("square_gradient",s,parent,gradient);f.jump("contribution",[s,node,contribution])
    s,node,contribution=f.block("contribution",A("s","node","contribution"))
    f.branch(f.op("compare.ne",contribution,f.const(0)),"layout",[s,node,contribution],"zero",[])
    s,node,contribution=f.block("layout",A("s","node","contribution"));p=f.call("dptr",s,node)
    f.ret(f.call("halfretained2914_incoming",s,f.load(s,p,48),contribution))
    s,node,gradient=f.block("legacy",A("s","node","gradient"));f.ret(f.call(aliases["halfclone2806_step"],s,node,gradient))
    result(f,"zero",0);add(f,"halfclone2806_step")

    release_old='block release(release_s:mutbuf,release_node:u64,release_retain:u64,release_parent:u64,release_nextgrad:u64)\n  jump loop(release_s,release_parent,release_nextgrad,release_retain)\n'
    release_new='''block release(release_s:mutbuf,release_node:u64,release_retain:u64,release_parent:u64,release_nextgrad:u64)
  halfgraph_p:u64 = call(release_s,release_node) {"function":"dptr"}
  halfgraph_op_at:u64 = const() {"value":40}
  halfgraph_op_ptr:u64 = int.add.wrap(halfgraph_p,halfgraph_op_at)
  halfgraph_op:u64 = call(release_s,halfgraph_op_ptr) {"function":"getw"}
  halfgraph_square:u64 = const() {"value":51}
  halfgraph_is_square:bool = compare.eq(halfgraph_op,halfgraph_square)
  halfgraph_zero:u64 = const() {"value":0}
  halfgraph_not_retained:bool = compare.eq(release_retain,halfgraph_zero)
  halfgraph_drop:bool = bool.and(halfgraph_is_square,halfgraph_not_retained)
  branch halfgraph_drop halfgraph_saved(release_s,release_node,release_retain,release_parent,release_nextgrad) loop(release_s,release_parent,release_nextgrad,release_retain)
block halfgraph_saved(saved_s:mutbuf,saved_node:u64,saved_retain:u64,saved_parent:u64,saved_nextgrad:u64)
  halfgraph_released:u64 = call(saved_s,saved_node) {"function":"release_backward_saved"}
  halfgraph_one:u64 = const() {"value":1}
  halfgraph_ok:bool = compare.eq(halfgraph_released,halfgraph_one)
  branch halfgraph_ok loop(saved_s,saved_parent,saved_nextgrad,saved_retain) zero()
'''
    full_edit("halfclone2806_backward","halfclone2806_backward",[(release_old,release_new,1)],True)

    for name in ("tensor_row_release","dtype_original_graph_node_release"):
        body=original[name]
        # Exact old selector variable differs between the two full wrappers.
        match=re.search(r'  (v\d+):u64 = const\(\) \{"value":17\}\n  (v\d+):bool = compare.eq\((v\d+),\1\)',body)
        need(match is not None,"whole old17 release selector")
        const,flag,operation=match.groups();old=match[0]
        new=(old.replace(flag+":bool",flag+"_clone:bool")+
             '\n  halfgraph_neg_op:u64 = const() {"value":6}\n'
             '  halfgraph_neg:bool = compare.eq('+operation+',halfgraph_neg_op)\n'
             '  halfgraph_square_op:u64 = const() {"value":51}\n'
             '  halfgraph_square:bool = compare.eq('+operation+',halfgraph_square_op)\n'
             '  halfgraph_unary:bool = bool.or(halfgraph_neg,halfgraph_square)\n'
             '  '+flag+':bool = bool.or('+flag+'_clone,halfgraph_unary)')
        full_edit(name,name,[(old,new,1)],True)

    need(set(replacements)==set(CHANGED),"exact complete seven replacements")
    source=raw.decode()
    for name in CHANGED:
        need(source.count(original[name])==1,"unique entire parent replacement")
        source=source.replace(original[name],replacements[name],1)
    source+="".join(body for name,body in additions)
    generated=partition(source.encode())
    need(len(generated)==PARENT_FUNCTIONS+len(additions),"complete candidate function census")
    inverse=source
    suffix="".join(body for name,body in additions);need(inverse.endswith(suffix),"complete ordered suffix")
    inverse=inverse[:-len(suffix)]
    for name in reversed(CHANGED):
        inverse=inverse.replace(replacements[name],original[name],1)
    need(inverse.encode()==raw,"every original parent byte restored")
    kernels="".join(replacements[name] for name in CHANGED)+suffix
    emission=dict(schema="heptatorch.typed-training-half-elementary2975.emission.v1",
        parent=PARENT,source=identity(source),kernels=identity(kernels),functions=len(generated),
        changed_functions=list(CHANGED),added_functions=[n for n,b in additions],
        all_original_fallback_aliases={n:identity(original[n]) for n in CHANGED},
        complete_original_body_derivations=derivations,
        all_original_parent_bytes_restored=True,
        original_record_Saved_and_half_numeric_bodies_unchanged=True,
        original2914_leaf_and_retained_gradient_layouts_unchanged=True,
        no_new_command_or_descriptor_field=True,native_executed=False)
    return source.encode(),kernels.encode(),emission

def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--repository",type=Path,default=ROOT);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    source,kernels,proof=generate(a.parent.read_bytes(),a.repository)
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"aggregate.hepta").write_bytes(source);(a.output/"kernels.hepta").write_bytes(kernels)
    (a.output/"emission.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:proof[k] for k in ("source","functions","changed_functions","added_functions")},sort_keys=True))
if __name__=="__main__":main()

