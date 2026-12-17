#!/usr/bin/env python3
"""Whole-parent Half/BFloat16 AD multiplication by a same-dtype noAD scalar."""
import argparse, hashlib, importlib.util, json, re
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PARENT={"bytes":9697002,"sha256":"7b3ba582690c50f446621e1a20852ad20011735a10994d7e26934e06733ad674"}
PARENT_FUNCTIONS=2975
PREFIX="halfscalar2975_"
DSL="tools/current_runtime/f64_unary_autograd_v1/emit.py"
DSL_PIN={"bytes":37691,"sha256":"67ac190c307b1cd251f3739571d533bfbe50aac197fd1066718297449f8e1aa1"}
CHANGED=("binary","halfclone2806_node_valid","halfclone2806_chain_check",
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
    need(identity(raw)==PARENT,"whole fixed2975 parent including separators")
    original=partition(raw);need(len(original)==PARENT_FUNCTIONS and PREFIX.encode() not in raw,"fresh namespace and exact2975 census")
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


    # The full original noAD constant reader retains all84 descriptor words,
    # physical Storage/Version, public/private handles, and gradient prohibitions.
    full_edit("f64inplacead_constant_valid",PREFIX+"constant_valid",[
        ('{"function":"f64clone_previous_f64ad_node_valid"}',
         '{"function":"halfclone2806_gradient_value_valid"}',1)])
    # Retain the full generic two-parent/Saved record. The original public
    # binary_saved_bind is F32-specific; this is the already complete typed donor.
    full_edit("f64inplacead_record",PREFIX+"record",[])

    # Reuse every complete Half unary physical predicate. The second parent and
    # Saved288 cease being zero-only and become fully checked typed live objects.
    full_edit("halfgraph2914_unary_structure",PREFIX+"multiply_structure",[
        ('  v45:u64 = bit.or(v41,v44)','  v45:u64 = bit.or(v41,v41)',1),
        ('  v193:u64 = bit.or(v189,v192)','  v193:u64 = bit.or(v189,v189)',1),
        ('  v234:u64 = const() {"value":6}\n'
         '  halfgraph_neg:bool = compare.eq(v233,v234)\n'
         '  halfgraph_square_op:u64 = const() {"value":51}\n'
         '  halfgraph_square:bool = compare.eq(v233,halfgraph_square_op)\n'
         '  v235:bool = bool.or(halfgraph_neg,halfgraph_square)',
         '  v234:u64 = const() {"value":3}\n'
         '  v235:bool = compare.eq(v233,v234)',1),
        ('{"function":"halfgraph2914_saved_state"}',
         '{"function":"halfscalar2975_saved_state"}',1)])

    f=F("saved_state",A("s","node"));s,node=f.start;p=f.call("dptr",s,node)
    right=f.load(s,p,56);left=f.load(s,p,48);si=f.load(s,p,280);sb=f.load(s,p,288);freed=f.load(s,p,328)
    ordered=f.op("bool.and",f.op("compare.gt",right,f.const(0)),f.op("compare.lt",right,node))
    ordered=f.op("bool.and",ordered,f.op("compare.ne",right,left))
    flags=f.op("bool.and",f.op("compare.eq",si,f.const(0)),f.op("compare.le",freed,f.const(1)))
    f.branch(f.op("bool.and",ordered,flags),"constant",[s,node,right,sb,freed],"no",[])
    s,node,right,sb,freed=f.block("constant",A("s","node","right","saved","freed"))
    valid=f.own("constant_valid",s,right)
    same=f.op("compare.eq",f.call("tensor_dtype",s,node),f.call("tensor_dtype",s,right))
    f.branch(f.op("bool.and",same,f.op("compare.eq",valid,f.const(1))),"state",[s,right,sb,freed],"no",[])
    s,right,sb,freed=f.block("state",A("s","right","saved","freed"))
    f.branch(f.op("compare.eq",freed,f.const(0)),"live",[s,right,sb],"released",[sb])
    s,right,sb=f.block("live",A("s","right","saved"));f.ret(f.call("f64ad_saved_valid",s,sb,right))
    sb,=f.block("released",A("saved"));f.ret(f.choose(f.op("compare.eq",sb,f.const(0)),f.const(1),f.const(0)))
    result(f,"no",0);add(f)

    full_edit("halfclone2806_node_valid","halfclone2806_node_valid",[
        ('  branch unary_ok parent(unary_s,unary_node) no()',
         '  branch unary_ok parent(unary_s,unary_node) halfscalar(unary_s,unary_node)\n'
         'block halfscalar(scalar_s:mutbuf,scalar_node:u64)\n'
         '  scalar_valid:u64 = call(scalar_s,scalar_node) {"function":"halfscalar2975_multiply_structure"}\n'
         '  scalar_one:u64 = const() {"value":1}\n'
         '  scalar_ok:bool = compare.eq(scalar_valid,scalar_one)\n'
         '  branch scalar_ok parent(scalar_s,scalar_node) no()',1)],True)

    f=F("binary",A("s","operation","left","right"));s,op,left,right=f.start
    valid=f.call("valid",s,left)
    f.branch(f.op("compare.ne",valid,f.const(0)),"right_valid",[s,op,left,right],"zero",[])
    s,op,left,right=f.block("right_valid",A("s","operation","left","right"))
    valid=f.call("valid",s,right)
    f.branch(f.op("compare.ne",valid,f.const(0)),"kind",[s,op,left,right],"zero",[])
    s,op,left,right=f.block("kind",A("s","operation","left","right"))
    lp,rp=f.call("dptr",s,left),f.call("dptr",s,right)
    ld,rd=f.load(s,lp,576),f.load(s,rp,576)
    half=f.op("bool.or",f.op("compare.eq",ld,f.const(5)),f.op("compare.eq",ld,f.const(6)))
    same=f.op("compare.eq",ld,rd);grad=f.op("compare.eq",f.load(s,lp,32),f.const(1))
    noad=f.op("compare.eq",f.load(s,rp,32),f.const(0))
    selected=f.op("bool.and",f.op("compare.eq",op,f.const(3)),f.op("bool.and",half,same))
    selected=f.op("bool.and",selected,f.op("bool.and",grad,noad))
    f.branch(selected,"left_admit",[s,op,left,right],"legacy",[s,op,left,right])
    s,op,left,right=f.block("left_admit",A("s","operation","left","right"))
    valid=f.call("halfclone2806_node_valid",s,left)
    f.branch(f.op("compare.eq",valid,f.const(1)),"right_admit",[s,op,left,right],"bad",[s])
    s,op,left,right=f.block("right_admit",A("s","operation","left","right"))
    valid=f.own("constant_valid",s,right)
    f.branch(f.op("compare.eq",valid,f.const(1)),"compute",[s,op,left,right],"bad",[s])
    s,op,left,right=f.block("compute",A("s","operation","left","right"))
    y=f.call("halfgraph2914_multiply_compute",s,op,left,right)
    f.branch(f.op("compare.ne",y,f.const(0)),"record",[s,left,right,y],"zero",[])
    s,left,right,y=f.block("record",A("s","left","right","y"));yp=f.call("dptr",s,y)
    f.put(s,yp,32,f.const(1));f.ret(f.own("record",s,y,f.const(3),left,right))
    s,op,left,right=f.block("legacy",A("s","operation","left","right"));f.ret(f.call(aliases["binary"],s,op,left,right))
    result(f,"zero",0);error(f,"bad",7);add(f,"binary")

    # Preserve the original full chain traversal. A multiply edge checks its
    # actual Saved288 snapshot before any gradient allocation; the left value
    # itself is intentionally not saved for a constant derivative.
    full_edit("halfclone2806_chain_check","halfclone2806_chain_check",[
        ('  branch v14 square(edge_s,edge_p,edge_parent) loop(edge_s,edge_parent)',
         '  branch v14 square(edge_s,edge_p,edge_parent) halfscalar_kind(edge_s,edge_p,edge_operation,edge_parent)\n'
         'block halfscalar_kind(hs_s:mutbuf,hs_p:u64,hs_op:u64,hs_parent:u64)\n'
         '  hs_three:u64 = const() {"value":3}\n'
         '  hs_mul:bool = compare.eq(hs_op,hs_three)\n'
         '  branch hs_mul halfscalar_freed(hs_s,hs_p,hs_parent) loop(hs_s,hs_parent)\n'
         'block halfscalar_freed(hf_s:mutbuf,hf_p:u64,hf_parent:u64)\n'
         '  hf_offset:u64 = const() {"value":328}\n'
         '  hf_at:u64 = int.add.wrap(hf_p,hf_offset)\n'
         '  hf_freed:u64 = call(hf_s,hf_at) {"function":"getw"}\n'
         '  hf_zero:u64 = const() {"value":0}\n'
         '  hf_live:bool = compare.eq(hf_freed,hf_zero)\n'
         '  branch hf_live halfscalar_saved(hf_s,hf_p,hf_parent) freed(hf_s)\n'
         'block halfscalar_saved(hv_s:mutbuf,hv_p:u64,hv_parent:u64)\n'
         '  hv_offset:u64 = const() {"value":288}\n'
         '  hv_at:u64 = int.add.wrap(hv_p,hv_offset)\n'
         '  hv_saved:u64 = call(hv_s,hv_at) {"function":"getw"}\n'
         '  hv_valid:u64 = call(hv_s,hv_saved) {"function":"graph_saved_check"}\n'
         '  hv_one:u64 = const() {"value":1}\n'
         '  hv_good:bool = compare.eq(hv_valid,hv_one)\n'
         '  branch hv_good loop(hv_s,hv_parent) zero()',1)],True)

    f=F("step",A("s","node","gradient"));s,node,gradient=f.start;p=f.call("dptr",s,node);op=f.load(s,p,40)
    f.branch(f.op("compare.eq",op,f.const(3)),"multiply",[s,node,gradient,p],"legacy",[s,node,gradient])
    s,node,gradient,p=f.block("multiply",A("s","node","gradient","p"))
    parent,right=f.load(s,p,48),f.load(s,p,56)
    contribution=f.call("half_mul_tensor",s,f.const(3),gradient,right)
    f.branch(f.op("compare.ne",contribution,f.const(0)),"format",[s,parent,contribution],"zero",[])
    s,parent,contribution=f.block("format",A("s","parent","contribution"))
    f.ret(f.call("halfretained2914_incoming",s,parent,contribution))
    s,node,gradient=f.block("legacy",A("s","node","gradient"))
    f.ret(f.call(aliases["halfclone2806_step"],s,node,gradient))
    result(f,"zero",0);add(f,"halfclone2806_step")

    full_edit("halfclone2806_backward","halfclone2806_backward",[
        ('  halfgraph_drop:bool = bool.and(halfgraph_is_square,halfgraph_not_retained)',
         '  halfscalar_op:u64 = const() {"value":3}\n'
         '  halfscalar_is_mul:bool = compare.eq(halfgraph_op,halfscalar_op)\n'
         '  halfscalar_has_saved:bool = bool.or(halfgraph_is_square,halfscalar_is_mul)\n'
         '  halfgraph_drop:bool = bool.and(halfscalar_has_saved,halfgraph_not_retained)',1)],True)

    # Both full original GC wrappers now recognize op3. The whole generic
    # incoming-edge census, two-parent ordered release, Saved release and all
    # old F64 fallback paths remain original and source-pinned.
    for name in ("tensor_row_release","dtype_original_graph_node_release"):
        full_edit(name,name,[
            ('  v9:bool = bool.or(v9_clone,halfgraph_unary)',
             '  halfscalar_previous:bool = bool.or(v9_clone,halfgraph_unary)\n'
             '  halfscalar_mul_op:u64 = const() {"value":3}\n'
             '  halfscalar_mul:bool = compare.eq(v7,halfscalar_mul_op)\n'
             '  v9:bool = bool.or(halfscalar_previous,halfscalar_mul)',1)],True)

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
    emission=dict(schema="heptatorch.typed-training-half-scalar.emission.v1",
        parent=PARENT,source=identity(source),kernels=identity(kernels),functions=len(generated),
        changed_functions=list(CHANGED),added_functions=[n for n,b in additions],
        all_original_fallback_aliases={n:identity(original[n]) for n in CHANGED},
        complete_original_body_derivations=derivations,
        all_original_parent_bytes_restored=True,
        original_record_Saved_and_half_numeric_bodies_unchanged=True,
        original_Half_neg_square_clone_and_F64_functions_unchanged=True,
        selected_domain="same Half dtype, AD left, noAD rank0 right, multiply",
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
