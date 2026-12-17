#!/usr/bin/env python3
"""Emit native Half/BFloat16 low-rank leaf matmul AD with dtype-correct contraction boundaries."""
import argparse, ast, hashlib, json, re
from pathlib import Path
HERE=Path(__file__).resolve().parent
PFX="halfmmad2962_"
PARENT="4836bfe73403e3cbd3e46d7f0310d54a0ccf8853095d59b5b79a25421d329441"
def need(v,m):
    if not v: raise ValueError(m)
def pin(b):
    if isinstance(b,str):b=b.encode()
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output","--out",dest="out",type=Path,required=True);a=p.parse_args()
    parent_raw=a.parent.read_bytes();need(pin(parent_raw)==dict(bytes=9680608,sha256=PARENT),"whole parent2962")
    text=parent_raw.decode();matches=list(re.finditer(r"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",text,re.M));old={m[1]:m[0] for m in matches}
    need(len(old)==len(matches)==2962 and PFX not in text,"all unique parent functions and fresh namespace")
    basis=(HERE/"basis-hia-dsl.py").read_bytes()
    need(pin(basis)==dict(bytes=50301,sha256="22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77"),"whole original DSL")
    tree=ast.parse(basis);nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in ("need","args","Function","result","error")]
    env=dict(json=json,PREFIX=PFX);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(HERE/"basis-hia-dsl.py"),"exec"),env)
    F,args,result,error=[env[k] for k in ("Function","args","result","error")]
    forward_raw=(HERE/"basis-forward-kernels.hepta").read_bytes()
    need(pin(forward_raw)==dict(bytes=32291,sha256="29dd0947df5b06aa13e77b35d96066228464ba076326d9a231ad805d541aba6e"),"whole historical native Half/BFloat16 forward kernels")
    forward={m[1]:m[0] for m in re.finditer(r"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",forward_raw.decode(),re.M)}
    imports={name:body for name,body in forward.items() if name.startswith("typedmm_lowrank_")}
    expected_imports={"typedmm_lowrank_"+kind+"_"+suffix for kind in ("half","bf16") for suffix in ("valid","new","tensor")}|{"typedmm_lowrank_point"}
    need(set(imports)==expected_imports and set(forward)==expected_imports|{"matmul"} and not set(imports)&set(old),"all seven absent forward dependencies")
    owned_raw=(HERE/"basis-owned-accumulate.hepta").read_bytes()
    need(pin(owned_raw)==dict(bytes=2446,sha256="a2443cd4bab0b15558e5a04d41dac53585a6a997839570a885b521198f1089e8"),"whole actual owned leaf/retained accumulation predecessor")
    owned_body=owned_raw.decode()
    need(owned_body.startswith("fn halfclone2832_previous_accumulate(") and owned_body.count("fn ")==1,"one complete owned accumulator")
    sources=dict(old,**imports,halfclone2832_previous_accumulate=owned_body)
    new={name:body for name,body in imports.items() if not name.endswith("_tensor")}
    replacements={};inverses=[]
    def add(f):
        need(f.name not in new and f.name not in old,"unique native helper");new[f.name]=f.done()
    def clone(name,suffix,changes=()):
        target=PFX+suffix;before=sources[name];after=before;log=[]
        for x,y in [("fn "+name+"(","fn "+target+"("),*changes]:
            n=after.count(x);need(n>0 and x!=y and y not in after,("unambiguous native clone",name,x));after=after.replace(x,y);log.append(dict(before=x,after=y,count=n))
        recovered=after
        for e in reversed(log):need(recovered.count(e["after"])==e["count"],"whole clone inverse count");recovered=recovered.replace(e["after"],e["before"])
        need(recovered==before,"complete original clone inverse");need(target not in new,"unique clone");new[target]=after
        inverses.append(dict(original=name,derived=target,edits=log,original_pin=pin(before),derived_pin=pin(after),whole_original_inverse=True))
    def replace(name,body):
        need(name not in replacements and name not in new,"one whole public replacement")
        if name in old:replacements[name]=body
        else:need(name in imports,"only exact missing native forward public function");new[name]=body
        clone(name,"previous_"+name)
    def eq(f,v,k):return f.op("compare.eq",v,f.const(k))
    def nz(f,v):return f.op("compare.ne",v,f.const(0))
    def ands(f,*xs):
        v=xs[0]
        for x in xs[1:]:v=f.op("bool.and",v,x)
        return v
    def shape_at(f,s,p,i):return f.load(s,f.op("int.add.wrap",f.at(p,96),f.op("int.mul.wrap",i,f.const(8))))
    clone("halfclone2832_previous_accumulate","owned_accumulate")
    chain=["record_body","history_original_record","mixed_original_record","view_previous_record","record"]
    for name in chain:
        changes=[('"function":"'+c+'"','"function":"'+PFX+c+'"') for c in chain if '"function":"'+c+'"' in old[name]]
        if name=="record_body":changes.append(('"function":"saved_copy"','"function":"'+PFX+'saved_copy"'))
        clone(name,name,changes)
    clone("saved_copy","saved_copy",[
        ('v25:u64 = const() {"value":4}','v25:u64 = const() {"value":2}'),
        ('v72:u64 = const() {"value":4}','v72:u64 = const() {"value":2}'),
        ('v124:u64 = const() {"value":4}','v124:u64 = const() {"value":2}'),
        ('  v76:u64 = call(v56,v74,v75) {"function":"put4"}','  halfmm_saved_width:u64 = const() {"value":2}\n  v76:u64 = call(v56,v74,halfmm_saved_width,v75) {"function":"typed_store"}')])
    clone("matmul_saved_get","saved_get",[
        ('v38:u64 = const() {"value":4}','v38:u64 = const() {"value":2}'),
        ('  v41:u64 = call(v13,v40) {"function":"get4"}','  halfmm_saved_load_width:u64 = const() {"value":2}\n  v41:u64 = call(v13,v40,halfmm_saved_load_width) {"function":"typed_load"}')])
    for dtype,label in ((5,"half"),(6,"bf16")):
        source="typedmm_lowrank_"+label+"_tensor"
        clone(source,label+"_body",[
            ('"function":"typedmm_lowrank_'+label+'_valid"','"function":"'+PFX+label+'_input"'),
            ('"function":"typedmm_lowrank_'+label+'_new"','"function":"'+PFX+label+'_new"')])
        # The original public forward allocator deliberately rejects requires=1.
        # Allocate its exact unchanged zero-AD descriptor only inside this fully
        # validated leaf-matmul route; the wrapper then sets AD and records parents.
        f=F(label+"_new",args("s","rank","shape","requires"));s,rank,shape,required=f.start
        f.branch(eq(f,required,1),"allocate",[s,rank,shape],"unsupported",[s])
        s,rank,shape=f.block("allocate",args("s","rank","shape"))
        f.ret(f.call("typedmm_lowrank_"+label+"_new",s,rank,shape,f.const(0)))
        error(f,"unsupported",5);add(f)
        f=F(label+"_input",args("s","node"));s,n=f.start
        good=ands(f,eq(f,f.call("halfad2774_leaf_valid",s,n),1),eq(f,f.call("tensor_dtype",s,n),dtype))
        f.branch(good,"yes",[],"unsupported",[s]);result(f,"yes",1);error(f,"unsupported",5);add(f)
        f=F(label+"_dispatch",args("s","a","b"));s,l,r=f.start
        f.branch(ands(f,nz(f,f.call("valid",s,l)),nz(f,f.call("valid",s,r))),"inspect",[s,l,r],"zero",[])
        s,l,r=f.block("inspect",args("s","a","b"));ap=f.call("dptr",s,l);bp=f.call("dptr",s,r)
        required=f.op("bit.or",f.load(s,ap,32),f.load(s,bp,32))
        f.branch(eq(f,required,0),"previous",[s,l,r],"ad",[s,l,r])
        s,l,r=f.block("previous",args("s","a","b"));f.ret(f.call(PFX+"previous_"+source,s,l,r))
        s,l,r=f.block("ad",args("s","a","b"));y=f.own(label+"_body",s,l,r)
        f.branch(nz(f,y),"record",[s,l,r,y],"zero",[])
        s,l,r,y=f.block("record",args("s","a","b","y"));yp=f.call("dptr",s,y)
        f.put(s,yp,32,f.const(1));f.put(s,yp,176,f.call("f64matmul2781_batches",s,l,r));f.put(s,yp,184,f.call("f64matmul2781_inner",s,l))
        f.ret(f.own("record",s,y,f.const(25),l,r));result(f,"zero",0)
        replace(source,f.done().replace("fn "+PFX+label+"_dispatch(","fn "+source+"("))
    f=F("leaf_valid",args("s","node"));s,n=f.start
    f.ret(f.call("halfad2774_leaf_valid",s,n));add(f)
    f=F("save_valid",args("s","token","node","copied"));s,t,n,c=f.start
    f.branch(eq(f,c,0),"alias",[s,t,n],"copy_flag",[s,t,n,c])
    s,t,n=f.block("alias",args("s","token","node"));f.ret(f.call("f64ad_saved_valid",s,t,n))
    s,t,n,c=f.block("copy_flag",args("s","token","node","copied"));f.branch(eq(f,c,1),"row",[s,t,n],"no",[])
    s,t,n=f.block("row",args("s","token","node"));row=f.call("so_saved_live",s,t);f.branch(nz(f,row),"objects",[s,n,row],"no",[])
    s,n,row=f.block("objects",args("s","node","row"));st=f.call("so_uget",s,f.at(row,16));vr=f.call("so_uget",s,f.at(row,24));sr=f.call("so_storage_live",s,st);vv=f.call("so_version_live",s,vr)
    f.branch(ands(f,nz(f,sr),nz(f,vv)),"extent",[s,n,row,sr],"no",[])
    s,n,row,sr=f.block("extent",args("s","node","row","storage"));np=f.call("dptr",s,n);length=f.op("int.mul.wrap",f.load(s,np,8),f.const(2))
    tests=[eq(f,f.call("so_uget",s,f.at(row,o)),0) for o in (32,40,56)]
    tests.extend([f.op("compare.eq",f.call("so_uget",s,f.at(row,48)),length),f.op("compare.eq",f.call("so_uget",s,f.at(sr,24)),length)])
    f.ret(f.choose(ands(f,*tests),f.const(1),f.const(0)));result(f,"no",0);add(f)
    f=F("shape_valid",args("s","node","a","b"));s,n,l,r=f.start
    yp=f.call("dptr",s,n);ap=f.call("dptr",s,l);bp=f.call("dptr",s,r);ar=f.load(s,ap);br=f.load(s,bp)
    f.branch(ands(f,f.op("compare.gt",ar,f.const(0)),f.op("compare.gt",br,f.const(0))),"initial",[s,yp,ap,bp,ar,br],"no",[])
    s,yp,ap,bp,ar,br=f.block("initial",args("s","yp","ap","bp","ar","br"))
    abr=f.choose(f.op("compare.gt",ar,f.const(2)),f.op("int.sub.wrap",ar,f.const(2)),f.const(0))
    bbr=f.choose(f.op("compare.gt",br,f.const(2)),f.op("int.sub.wrap",br,f.const(2)),f.const(0))
    batch=f.choose(f.op("compare.gt",abr,bbr),abr,bbr)
    out_rank=f.op("int.add.wrap",batch,f.choose(f.op("compare.gt",ar,f.const(1)),f.const(1),f.const(0)))
    out_rank=f.op("int.add.wrap",out_rank,f.choose(f.op("compare.gt",br,f.const(1)),f.const(1),f.const(0)))
    inner=shape_at(f,s,ap,f.op("int.sub.wrap",ar,f.const(1)))
    ri=shape_at(f,s,bp,f.choose(eq(f,br,1),f.const(0),f.op("int.sub.wrap",br,f.const(2))))
    ok=ands(f,f.op("compare.eq",inner,ri),f.op("compare.eq",f.load(s,yp),out_rank),f.op("compare.eq",f.load(s,yp,176),batch),f.op("compare.eq",f.load(s,yp,184),inner))
    f.branch(ok,"loop",[s,yp,ap,bp,ar,br,abr,bbr,batch,f.const(0)],"no",[])
    s,yp,ap,bp,ar,br,abr,bbr,batch,i=f.block("loop",args("s","yp","ap","bp","ar","br","abr","bbr","batch","i"))
    f.branch(f.op("compare.lt",i,batch),"axis_a",[s,yp,ap,bp,ar,br,abr,bbr,batch,i],"matrix",[s,yp,ap,bp,ar,br,batch])
    s,yp,ap,bp,ar,br,abr,bbr,batch,i=f.block("axis_a",args("s","yp","ap","bp","ar","br","abr","bbr","batch","i"));ia=f.op("int.add.wrap",i,abr)
    f.branch(f.op("compare.ge",ia,batch),"read_a",[s,yp,ap,bp,ar,br,abr,bbr,batch,i,ia],"axis_b",[s,yp,ap,bp,ar,br,abr,bbr,batch,i,f.const(1)])
    s,yp,ap,bp,ar,br,abr,bbr,batch,i,ia=f.block("read_a",args("s","yp","ap","bp","ar","br","abr","bbr","batch","i","ia"));av=shape_at(f,s,ap,f.op("int.sub.wrap",ia,batch));f.jump("axis_b",[s,yp,ap,bp,ar,br,abr,bbr,batch,i,av])
    s,yp,ap,bp,ar,br,abr,bbr,batch,i,av=f.block("axis_b",args("s","yp","ap","bp","ar","br","abr","bbr","batch","i","av"));ib=f.op("int.add.wrap",i,bbr)
    f.branch(f.op("compare.ge",ib,batch),"read_b",[s,yp,ap,bp,ar,br,abr,bbr,batch,i,av,ib],"check_axis",[s,yp,ap,bp,ar,br,abr,bbr,batch,i,av,f.const(1)])
    s,yp,ap,bp,ar,br,abr,bbr,batch,i,av,ib=f.block("read_b",args("s","yp","ap","bp","ar","br","abr","bbr","batch","i","av","ib"));bv=shape_at(f,s,bp,f.op("int.sub.wrap",ib,batch));f.jump("check_axis",[s,yp,ap,bp,ar,br,abr,bbr,batch,i,av,bv])
    s,yp,ap,bp,ar,br,abr,bbr,batch,i,av,bv=f.block("check_axis",args("s","yp","ap","bp","ar","br","abr","bbr","batch","i","av","bv"))
    compatible=f.op("bool.or",f.op("compare.eq",av,bv),f.op("bool.or",eq(f,av,1),eq(f,bv,1)))
    ok=ands(f,compatible,f.op("compare.eq",shape_at(f,s,yp,i),f.choose(eq(f,av,1),bv,av)))
    f.branch(ok,"loop",[s,yp,ap,bp,ar,br,abr,bbr,batch,f.op("int.add.wrap",i,f.const(1))],"no",[])
    s,yp,ap,bp,ar,br,batch=f.block("matrix",args("s","yp","ap","bp","ar","br","batch"))
    f.branch(f.op("compare.gt",ar,f.const(1)),"left_dim",[s,yp,ap,bp,ar,br,batch],"right_dim",[s,yp,bp,br,batch])
    s,yp,ap,bp,ar,br,batch=f.block("left_dim",args("s","yp","ap","bp","ar","br","batch"))
    lhs=shape_at(f,s,ap,f.op("int.sub.wrap",ar,f.const(2)));out=shape_at(f,s,yp,batch)
    f.branch(f.op("compare.eq",lhs,out),"right_dim",[s,yp,bp,br,f.op("int.add.wrap",batch,f.const(1))],"no",[])
    s,yp,bp,br,i=f.block("right_dim",args("s","yp","bp","br","i"));f.branch(f.op("compare.gt",br,f.const(1)),"right_check",[s,yp,bp,br,i],"yes",[])
    s,yp,bp,br,i=f.block("right_check",args("s","yp","bp","br","i"));rhs=shape_at(f,s,bp,f.op("int.sub.wrap",br,f.const(1)));out=shape_at(f,s,yp,i)
    f.ret(f.choose(f.op("compare.eq",rhs,out),f.const(1),f.const(0)));result(f,"yes",1);result(f,"no",0);add(f)
    f=F("node_valid",args("s","node"));s,n=f.start
    f.branch(eq(f,f.call("halfad2774_geometry",s,n),1),"fields",[s,n],"no",[])
    s,n=f.block("fields",args("s","node"));p=f.call("dptr",s,n)
    zeros=[24,160,168,248,256,264,272,296,368,376,*range(408,576,8),*range(584,672,8)]
    acc=f.const(0)
    for off in zeros:acc=f.op("bit.or",acc,f.load(s,p,off))
    checks=[eq(f,acc,0),eq(f,f.load(s,p,40),25),eq(f,f.load(s,p,32),1)]
    for off in (72,80,328,344,352):checks.append(f.op("compare.le",f.load(s,p,off),f.const(1)))
    checks.extend([eq(f,f.op("bit.or",f.load(s,p,72),f.load(s,p,80)),1),f.op("compare.le",f.load(s,p,312),f.load(s,p,208)),eq(f,f.call("halfclone2806_binding_valid",s,n),1)])
    l=f.load(s,p,48);r=f.load(s,p,56)
    for v in (l,r):checks.extend([f.op("compare.gt",v,f.const(0)),f.op("compare.lt",v,n)])
    f.branch(ands(f,*checks),"parents",[s,n,p,l,r],"no",[])
    s,n,p,l,r=f.block("parents",args("s","node","p","a","b"))
    f.branch(ands(f,eq(f,f.own("leaf_valid",s,l),1),eq(f,f.own("leaf_valid",s,r),1)),"shape",[s,n,p,l,r],"no",[])
    s,n,p,l,r=f.block("shape",args("s","node","p","a","b"));ap=f.call("dptr",s,l);bp=f.call("dptr",s,r)
    dtype=f.call("tensor_dtype",s,n);typed=ands(f,f.op("compare.eq",dtype,f.call("tensor_dtype",s,l)),f.op("compare.eq",dtype,f.call("tensor_dtype",s,r)),f.op("compare.eq",f.load(s,p,72),f.load(s,ap,32)),f.op("compare.eq",f.load(s,p,80),f.load(s,bp,32)))
    f.branch(ands(f,typed,eq(f,f.own("shape_valid",s,n,l,r),1)),"saves",[s,p,l,r],"no",[])
    s,p,l,r=f.block("saves",args("s","p","a","b"));f.branch(eq(f,f.load(s,p,328),1),"freed",[s,p],"side",[s,p,l,r,f.const(0)])
    s,p=f.block("freed",args("s","p"));v=f.op("bit.or",f.load(s,p,280),f.load(s,p,288));l=f.load(s,p,48);r=f.load(s,p,56)
    # Original release_backward_saved clears tokens and keeps historical copy flags.
    expected_left=f.choose(eq(f,f.load(s,p,80),1),f.call("matmul_copy_side",s,l,r,f.const(0)),f.const(0))
    expected_right=f.choose(eq(f,f.load(s,p,72),1),f.call("matmul_copy_side",s,l,r,f.const(1)),f.const(0))
    exact=ands(f,eq(f,v,0),f.op("compare.eq",f.load(s,p,344),expected_left),f.op("compare.eq",f.load(s,p,352),expected_right))
    f.ret(f.choose(exact,f.const(1),f.const(0)))
    s,p,l,r,side=f.block("side",args("s","p","a","b","side"))
    offset=f.op("int.mul.wrap",side,f.const(8));token=f.load(s,f.op("int.add.wrap",f.at(p,280),offset));copied=f.load(s,f.op("int.add.wrap",f.at(p,344),offset))
    wanted=f.choose(eq(f,side,0),f.load(s,p,80),f.load(s,p,72));parent=f.choose(eq(f,side,0),l,r)
    f.branch(eq(f,wanted,1),"save_check",[s,p,l,r,side,token,copied,parent],"save_absent",[s,p,l,r,side,token,copied])
    s,p,l,r,side,t,c,n=f.block("save_check",args("s","p","a","b","side","token","copied","node"))
    f.branch(eq(f,f.own("save_valid",s,t,n,c),1),"next",[s,p,l,r,side],"no",[])
    s,p,l,r,side,t,c=f.block("save_absent",args("s","p","a","b","side","token","copied"));f.branch(eq(f,f.op("bit.or",t,c),0),"next",[s,p,l,r,side],"no",[])
    s,p,l,r,side=f.block("next",args("s","p","a","b","side"));f.branch(eq(f,side,0),"side",[s,p,l,r,f.const(1)],"yes",[])
    result(f,"yes",1);result(f,"no",0);add(f)
    f=F("preflight",args("s","node"));s,n=f.start;f.branch(eq(f,f.own("node_valid",s,n),1),"live",[s,n],"unsupported",[s])
    s,n=f.block("live",args("s","node"));p=f.call("dptr",s,n);f.branch(eq(f,f.load(s,p,328),0),"first",[s,p],"freed",[s])
    s,p=f.block("first",args("s","p"));t=f.load(s,p,280);f.branch(eq(f,t,0),"second",[s,p],"first_check",[s,p,t])
    s,p,t=f.block("first_check",args("s","p","token"));f.branch(eq(f,f.call("graph_saved_check",s,t),1),"second",[s,p],"zero",[])
    s,p=f.block("second",args("s","p"));t=f.load(s,p,288);f.branch(eq(f,t,0),"yes",[],"second_check",[s,t])
    s,t=f.block("second_check",args("s","token"));f.ret(f.call("graph_saved_check",s,t))
    result(f,"yes",1);result(f,"zero",0);error(f,"unsupported",7);error(f,"freed",5);add(f)
    f=F("zeros_like",args("s","node"));s,n=f.start;y=f.call("halfclone2806_empty_like",s,n);f.branch(nz(f,y),"begin",[s,y],"zero",[])
    s,y=f.block("begin",args("s","y"));p=f.call("dptr",s,y);count=f.load(s,p,8);f.jump("loop",[s,y,count,f.const(0)])
    s,y,count,i=f.block("loop",args("s","y","count","i"));f.branch(f.op("compare.lt",i,count),"element",[s,y,count,i],"done",[y])
    s,y,count,i=f.block("element",args("s","y","count","i"));f.call("typed_store",s,f.call("taddr",s,y,i),f.const(2),f.const(0));f.jump("loop",[s,y,count,f.op("int.add.wrap",i,f.const(1))])
    y,=f.block("done",args("y"));f.ret(y);result(f,"zero",0);add(f)
    # Fixed PyTorch d0f2af8: LinearAlgebra::_matmul_impl/should_fold.
    # The existing complete fold_view predicate handles singleton dimensions/strides.
    # Exact fixed _matmul_impl folds a singleton rank3 batch when that
    # broadcast operand requires gradients, before its normal should_fold.
    f=F("fold_route",args("s","node"));s,n=f.start;p=f.call("dptr",s,n);l=f.load(s,p,48);r=f.load(s,p,56)
    ap=f.call("dptr",s,l);bp=f.call("dptr",s,r);ar=f.load(s,ap);br=f.load(s,bp)
    f.branch(ands(f,eq(f,ar,3),eq(f,br,3)),"singleton",[s,l,r,ap,bp,ar,br],"ordinary",[s,l,r,ap,bp,ar,br])
    s,l,r,ap,bp,ar,br=f.block("singleton",args("s","a","b","ap","bp","ar","br"))
    av=shape_at(f,s,ap,f.const(0));bv=shape_at(f,s,bp,f.const(0))
    f.branch(f.op("compare.ne",av,bv),"singleton_left",[s,l,r,ap,bp,ar,br,av,bv],"ordinary",[s,l,r,ap,bp,ar,br])
    s,l,r,ap,bp,ar,br,av,bv=f.block("singleton_left",args("s","a","b","ap","bp","ar","br","av","bv"))
    f.branch(ands(f,eq(f,av,1),eq(f,f.load(s,ap,32),1)),"right_fold",[],"singleton_right",[s,l,r,ap,bp,ar,br,bv])
    s,l,r,ap,bp,ar,br,bv=f.block("singleton_right",args("s","a","b","ap","bp","ar","br","bv"))
    f.branch(ands(f,eq(f,bv,1),eq(f,f.load(s,bp,32),1)),"left_fold",[],"ordinary",[s,l,r,ap,bp,ar,br])
    s,l,r,ap,bp,ar,br=f.block("ordinary",args("s","a","b","ap","bp","ar","br"))
    f.branch(ands(f,f.op("compare.ge",ar,f.const(3)),f.op("compare.le",br,f.const(2))),"left",[s,l,bp],"right_test",[s,l,r,ap,ar,br])
    s,l,bp=f.block("left",args("s","a","bp"));fold=f.op("bool.or",eq(f,f.load(s,bp,32),1),eq(f,f.call("fold_view",s,l,f.const(0),f.const(0)),1))
    f.ret(f.choose(fold,f.const(1),f.const(0)))
    s,l,r,ap,ar,br=f.block("right_test",args("s","a","b","ap","ar","br"))
    f.branch(ands(f,f.op("compare.ge",br,f.const(3)),f.op("compare.le",ar,f.const(2))),"right",[s,r,ap,ar],"none",[])
    s,r,ap,ar=f.block("right",args("s","b","ap","ar"))
    fold=f.op("bool.or",eq(f,f.load(s,ap,32),1),ands(f,f.op("compare.ne",ar,f.const(2)),eq(f,f.call("fold_view",s,r,f.const(0),f.const(1)),1)))
    f.ret(f.choose(fold,f.const(2),f.const(0)));result(f,"left_fold",1);result(f,"right_fold",2);result(f,"none",0);add(f)
    f=F("direct_side",args("s","node","side"));s,n,side=f.start;p=f.call("dptr",s,n)
    ap=f.call("dptr",s,f.load(s,p,48));bp=f.call("dptr",s,f.load(s,p,56));ar=f.load(s,ap);br=f.load(s,bp)
    fold=f.own("fold_route",s,n)
    left=ands(f,eq(f,br,1),f.op("bool.or",f.op("compare.le",ar,f.const(2)),eq(f,fold,1)))
    right=ands(f,eq(f,ar,1),f.op("bool.or",eq(f,br,1),eq(f,fold,2)))
    selected=f.op("bool.or",ands(f,eq(f,side,0),left),ands(f,eq(f,side,1),right))
    f.ret(f.choose(selected,f.const(1),f.const(0)));add(f)
    # clone_obey_contract uses empty_strided.copy_: create the actual copy and bump once.
    f=F("right_contract",args("s","node","gradient"));s,n,g=f.start
    f.branch(eq(f,g,0),"zero",[],"inspect",[s,n,g])
    s,n,g=f.block("inspect",args("s","node","gradient"));p=f.call("dptr",s,n);l=f.load(s,p,48);r=f.load(s,p,56)
    copied=ands(f,eq(f,f.own("fold_route",s,n),2),eq(f,f.call("matmul_copy_side",s,l,r,f.const(1)),1))
    f.branch(copied,"allocate",[s,r,g],"unchanged",[g])
    s,n,g=f.block("allocate",args("s","node","gradient"));y=f.call("halfclone2806_empty_like",s,n)
    f.branch(nz(f,y),"begin",[s,g,y],"zero",[])
    s,g,y=f.block("begin",args("s","gradient","copy"));count=f.load(s,f.call("dptr",s,y),8);f.jump("loop",[s,g,y,count,f.const(0)])
    s,g,y,count,i=f.block("loop",args("s","gradient","copy","count","i"));f.branch(f.op("compare.lt",i,count),"copy",[s,g,y,count,i],"bump",[s,y])
    s,g,y,count,i=f.block("copy",args("s","gradient","copy","count","i"))
    f.call("typed_store",s,f.call("taddr",s,y,i),f.const(2),f.call("tget",s,g,i));f.jump("loop",[s,g,y,count,f.op("int.add.wrap",i,f.const(1))])
    s,y=f.block("bump",args("s","copy"));f.branch(eq(f,f.call("bump_version",s,y),1),"unchanged",[y],"zero",[])
    g,=f.block("unchanged",args("gradient"));f.ret(g);result(f,"zero",0);add(f)
    # Each low precision InputBuffer addition rounds once to its own dtype.
    # Owned dot/mm contributions merge in place; batched view contributions
    # require a distinct owned sum, preserving the old retained sum semantics.
    f=F("shared_sum",args("s","node","left","right"));s,n,l,r=f.start
    f.branch(f.op("compare.le",f.load(s,f.call("dptr",s,n)),f.const(2)),"owned",[s,l,r],"out_of_place",[s,n,l,r])
    s,n,l,r=f.block("out_of_place",args("s","node","left","right"));f.ret(f.call("halfclone2806_retained_sum",s,n,l,r))
    s,l,r=f.block("owned",args("s","left","right"));good=f.call("halfclone2806_add_into",s,l,l,r,f.const(1))
    f.ret(f.choose(eq(f,good,1),l,f.const(0)));add(f)
    # Dot/MV element products, matrix contractions, expanded BMM contributions
    # and broadcast reductions have distinct low-precision rounding boundaries.
    # HIA keeps every contraction in native F32, casts an expanded per-batch
    # result once, then performs the broadcast sum in F32 before its final cast.
    # A should_fold small operand contracts all batches before the first cast.
    f=F("matrix_size",args("s","node"));s,n=f.start;p=f.call("dptr",s,n)
    ap=f.call("dptr",s,f.load(s,p,48));bp=f.call("dptr",s,f.load(s,p,56));ar=f.load(s,ap);br=f.load(s,bp)
    f.branch(eq(f,ar,1),"right",[s,bp,br,f.const(1)],"left",[s,ap,bp,ar,br])
    s,ap,bp,ar,br=f.block("left",args("s","ap","bp","ar","br"));rows=shape_at(f,s,ap,f.op("int.sub.wrap",ar,f.const(2)));f.jump("right",[s,bp,br,rows])
    s,bp,br,rows=f.block("right",args("s","bp","br","rows"));cols=f.choose(eq(f,br,1),f.const(1),shape_at(f,s,bp,f.op("int.sub.wrap",br,f.const(1))))
    f.ret(f.op("int.mul.wrap",rows,cols));add(f)
    f=F("batch_count",args("s","node"));s,n=f.start;p=f.call("dptr",s,n);rank=f.load(s,p,176)
    f.jump("loop",[s,p,rank,f.const(0),f.const(1)])
    s,p,rank,i,total=f.block("loop",args("s","p","rank","i","total"))
    f.branch(f.op("compare.lt",i,rank),"axis",[s,p,rank,i,total],"done",[total])
    s,p,rank,i,total=f.block("axis",args("s","p","rank","i","total"));size=shape_at(f,s,p,i)
    f.jump("loop",[s,p,rank,f.op("int.add.wrap",i,f.const(1)),f.op("int.mul.wrap",total,size)])
    total,=f.block("done",args("total"));f.ret(total);add(f)
    f=F("target_k",args("s","node","side","index"));s,n,side,index=f.start;p=f.call("dptr",s,n);inner=f.load(s,p,184)
    f.branch(eq(f,side,0),"left",[index,inner],"right",[s,p,index,inner])
    index,inner=f.block("left",args("index","inner"));f.ret(f.op("int.rem.checked",index,inner))
    s,p,index,inner=f.block("right",args("s","p","index","inner"));bp=f.call("dptr",s,f.load(s,p,56));br=f.load(s,bp)
    f.branch(eq(f,br,1),"vector",[index],"matrix",[s,bp,br,index,inner])
    index,=f.block("vector",args("index"));f.ret(index)
    s,bp,br,index,inner=f.block("matrix",args("s","bp","br","index","inner"));cols=shape_at(f,s,bp,f.op("int.sub.wrap",br,f.const(1)))
    row=f.op("int.div.checked",index,cols);f.ret(f.op("int.rem.checked",row,inner));add(f)
    f=F("term",args("s","node","seed","side","index","k"));s,n,g,side,i,k=f.start
    opposite=f.op("int.sub.wrap",f.const(1),side);index=f.call("matmul_index",s,n,opposite,i,k)
    other=f.own("saved_get",s,n,opposite,index);seed=f.call("tget",s,g,i);dtype=f.call("tensor_dtype",s,n)
    f.ret(f.call("mulf",f.call("half_mul_to_f32",seed,dtype),f.call("half_mul_to_f32",other,dtype)));add(f)
    # The upper 32nd bit reports whether this batch contains this target.
    # No temporary Tensor or host floating-point calculation is involved.
    f=F("partial",args("s","node","seed","side","target","k","begin","end","direct"));s,n,g,side,target,k,begin,end,direct=f.start
    f.jump("loop",[s,n,g,side,target,k,end,direct,begin,f.const(0),f.const(0)])
    s,n,g,side,target,k,end,direct,i,total,seen=f.block("loop",args("s","node","seed","side","target","k","end","direct","i","total","seen"))
    f.branch(f.op("compare.lt",i,end),"match",[s,n,g,side,target,k,end,direct,i,total,seen],"done",[total,seen])
    s,n,g,side,target,k,end,direct,i,total,seen=f.block("match",args("s","node","seed","side","target","k","end","direct","i","total","seen"))
    index=f.call("matmul_index",s,n,side,i,k)
    f.branch(f.op("compare.eq",index,target),"product",[s,n,g,side,target,k,end,direct,i,total,seen],"next",[s,n,g,side,target,k,end,direct,i,total,seen])
    s,n,g,side,target,k,end,direct,i,total,seen=f.block("product",args("s","node","seed","side","target","k","end","direct","i","total","seen"));term=f.own("term",s,n,g,side,i,k)
    first=ands(f,eq(f,direct,1),eq(f,seen,0));summed=f.call("addf",total,term);total=f.choose(first,term,summed)
    f.jump("next",[s,n,g,side,target,k,end,direct,i,total,f.const(1)])
    s,n,g,side,target,k,end,direct,i,total,seen=f.block("next",args("s","node","seed","side","target","k","end","direct","i","total","seen"))
    f.jump("loop",[s,n,g,side,target,k,end,direct,f.op("int.add.wrap",i,f.const(1)),total,seen])
    total,seen=f.block("done",args("total","seen"));flag=f.choose(nz(f,seen),f.const(4294967296),f.const(0))
    f.ret(f.op("bit.or",total,flag));add(f)
    f=F("point",args("s","node","seed","side","target"));s,n,g,side,target=f.start;p=f.call("dptr",s,n);inner=f.load(s,p,184)
    f.branch(nz(f,inner),"geometry",[s,n,g,side,target,p],"zero",[])
    s,n,g,side,target,p=f.block("geometry",args("s","node","seed","side","target","p"));dtype=f.call("tensor_dtype",s,n);k=f.own("target_k",s,n,side,target)
    direct=f.own("direct_side",s,n,side);route=f.own("fold_route",s,n)
    folded=f.op("bool.or",ands(f,eq(f,side,0),eq(f,route,2)),ands(f,eq(f,side,1),eq(f,route,1)))
    f.branch(folded,"fold",[s,n,g,side,target,k,direct,dtype,f.load(s,p,8)],"batches",[s,n,g,side,target,k,direct,dtype])
    s,n,g,side,target,k,direct,dtype,count=f.block("fold",args("s","node","seed","side","target","k","direct","dtype","count"))
    partial=f.own("partial",s,n,g,side,target,k,f.const(0),count,direct);value=f.op("bit.and",partial,f.const(4294967295));f.jump("cast",[value,dtype])
    s,n,g,side,target,k,direct,dtype=f.block("batches",args("s","node","seed","side","target","k","direct","dtype"))
    batches=f.own("batch_count",s,n);matrix=f.own("matrix_size",s,n)
    f.jump("loop",[s,n,g,side,target,k,batches,matrix,direct,dtype,f.const(0),f.const(0),f.const(0)])
    s,n,g,side,target,k,batches,matrix,direct,dtype,b,total,has=f.block("loop",args("s","node","seed","side","target","k","batches","matrix","direct","dtype","b","total","has"))
    f.branch(f.op("compare.lt",b,batches),"batch",[s,n,g,side,target,k,batches,matrix,direct,dtype,b,total,has],"cast",[total,dtype])
    s,n,g,side,target,k,batches,matrix,direct,dtype,b,total,has=f.block("batch",args("s","node","seed","side","target","k","batches","matrix","direct","dtype","b","total","has"))
    begin=f.op("int.mul.wrap",b,matrix);end=f.op("int.add.wrap",begin,matrix)
    partial=f.own("partial",s,n,g,side,target,k,begin,end,direct)
    f.branch(f.op("compare.gt",partial,f.const(4294967295)),"reduce",[s,n,g,side,target,k,batches,matrix,direct,dtype,b,total,has,partial],"next",[s,n,g,side,target,k,batches,matrix,direct,dtype,b,total,has])
    s,n,g,side,target,k,batches,matrix,direct,dtype,b,total,has,partial=f.block("reduce",args("s","node","seed","side","target","k","batches","matrix","direct","dtype","b","total","has","partial"))
    raw=f.op("bit.and",partial,f.const(4294967295));rounded=f.call("half_mul_cast",raw,f.const(0),dtype,f.const(32704));wide=f.call("half_mul_to_f32",rounded,dtype)
    value=f.choose(eq(f,has,0),wide,f.call("addf",total,wide))
    f.jump("next",[s,n,g,side,target,k,batches,matrix,direct,dtype,b,value,f.const(1)])
    s,n,g,side,target,k,batches,matrix,direct,dtype,b,total,has=f.block("next",args("s","node","seed","side","target","k","batches","matrix","direct","dtype","b","total","has"))
    f.jump("loop",[s,n,g,side,target,k,batches,matrix,direct,dtype,f.op("int.add.wrap",b,f.const(1)),total,has])
    total,dtype=f.block("cast",args("total","dtype"));f.ret(f.call("half_mul_cast",total,f.const(0),dtype,f.const(32704)));result(f,"zero",0);add(f)
    f=F("fill_side",args("s","node","seed","side","gradient"));s,n,g,side,y=f.start
    f.branch(nz(f,y),"start_fill",[s,n,g,side,y],"yes",[])
    s,n,g,side,y=f.block("start_fill",args("s","node","seed","side","gradient"));count=f.load(s,f.call("dptr",s,y),8)
    f.jump("loop",[s,n,g,side,y,count,f.const(0)])
    s,n,g,side,y,count,i=f.block("loop",args("s","node","seed","side","gradient","count","i"))
    f.branch(f.op("compare.lt",i,count),"word",[s,n,g,side,y,count,i],"yes",[])
    s,n,g,side,y,count,i=f.block("word",args("s","node","seed","side","gradient","count","i"));value=f.own("point",s,n,g,side,i)
    stored=f.call("typed_store",s,f.call("taddr",s,y,i),f.const(2),value)
    f.branch(eq(f,stored,1),"loop",[s,n,g,side,y,count,f.op("int.add.wrap",i,f.const(1))],"zero",[])
    result(f,"yes",1);result(f,"zero",0);add(f)
    f=F("vjp",args("s","node","seed","left","right"));s,n,g,l,r=f.start
    f.branch(eq(f,f.own("fill_side",s,n,g,f.const(0),l),1),"right",[s,n,g,r],"zero",[])
    s,n,g,r=f.block("right",args("s","node","seed","right"));f.ret(f.own("fill_side",s,n,g,f.const(1),r));result(f,"zero",0);add(f)
    f=F("leaf_accumulate",args("s","node","gradient"));s,n,g=f.start;f.branch(nz(f,g),"enabled",[s,n,g],"yes",[])
    s,n,g=f.block("enabled",args("s","node","gradient"));p=f.call("dptr",s,n);f.branch(eq(f,f.load(s,p,32),1),"accumulate",[s,n,g],"yes",[])
    s,n,g=f.block("accumulate",args("s","node","gradient"));f.ret(f.own("owned_accumulate",s,n,g));result(f,"yes",1);add(f)
    f=F("backward",args("s","node","seed","retain"));s,n,g,retain=f.start
    f.branch(eq(f,f.own("preflight",s,n),1),"seed_kind",[s,n,g,retain],"zero",[])
    s,n,g,retain=f.block("seed_kind",args("s","node","seed","retain"));f.branch(eq(f,g,0),"implicit",[s,n,g,retain],"explicit",[s,n,g,retain])
    s,n,g,retain=f.block("implicit",args("s","node","seed","retain"));p=f.call("dptr",s,n);f.branch(eq(f,f.load(s,p,8),1),"allocate_seed",[s,n,g,retain],"shape_error",[s])
    s,n,g,retain=f.block("explicit",args("s","node","seed","retain"));good=ands(f,eq(f,f.call("halfclone2806_gradient_value_valid",s,g),1),eq(f,f.call("gradient_shape_matches",s,n,g),1),f.op("compare.eq",f.call("tensor_dtype",s,n),f.call("tensor_dtype",s,g)))
    f.branch(good,"allocate_seed",[s,n,g,retain],"shape_error",[s])
    s,n,g,retain=f.block("allocate_seed",args("s","node","seed","retain"));seed=f.call("halfclone2806_seed",s,n,g);f.branch(nz(f,seed),"left_flag",[s,n,seed,retain],"zero",[])
    s,n,g,retain=f.block("left_flag",args("s","node","seed","retain"));p=f.call("dptr",s,n);l=f.load(s,p,48);r=f.load(s,p,56)
    f.branch(eq(f,f.load(s,p,72),1),"left_alloc",[s,n,g,retain,l,r],"right_flag",[s,n,g,retain,l,r,f.const(0)])
    s,n,g,retain,l,r=f.block("left_alloc",args("s","node","seed","retain","a","b"));lg=f.own("zeros_like",s,l);f.branch(nz(f,lg),"right_flag",[s,n,g,retain,l,r,lg],"zero",[])
    s,n,g,retain,l,r,lg=f.block("right_flag",args("s","node","seed","retain","a","b","lg"));p=f.call("dptr",s,n)
    f.branch(eq(f,f.load(s,p,80),1),"right_alloc",[s,n,g,retain,l,r,lg],"compute",[s,n,g,retain,l,r,lg,f.const(0)])
    s,n,g,retain,l,r,lg=f.block("right_alloc",args("s","node","seed","retain","a","b","lg"));rg=f.own("zeros_like",s,r);f.branch(nz(f,rg),"compute",[s,n,g,retain,l,r,lg,rg],"zero",[])
    s,n,g,retain,l,r,lg,rg=f.block("compute",args("s","node","seed","retain","a","b","lg","rg"));computed=f.own("vjp",s,n,g,lg,rg)
    contract=f.own("right_contract",s,n,rg);good=ands(f,eq(f,computed,1),f.op("bool.or",eq(f,rg,0),nz(f,contract)))
    f.branch(good,"retained",[s,n,g,retain,l,r,lg,contract],"zero",[])
    s,n,g,retain,l,r,lg,rg=f.block("retained",args("s","node","seed","retain","a","b","lg","rg"));row=f.call("retained_row",s,n)
    f.branch(nz(f,row),"retain_flag",[s,n,g,retain,l,r,lg,rg,row],"bad",[s])
    s,n,g,retain,l,r,lg,rg,row=f.block("retain_flag",args("s","node","seed","retain","a","b","lg","rg","row"));flags=f.call("so_uget",s,f.at(row,56));flag=f.op("bit.and",flags,f.const(1))
    f.branch(eq(f,flag,1),"retain_accumulate",[s,n,g,retain,l,r,lg,rg],"same",[s,n,retain,l,r,lg,rg])
    s,n,g,retain,l,r,lg,rg=f.block("retain_accumulate",args("s","node","seed","retain","a","b","lg","rg"))
    f.branch(eq(f,f.own("owned_accumulate",s,n,g),1),"same",[s,n,retain,l,r,lg,rg],"zero",[])
    s,n,retain,l,r,lg,rg=f.block("same",args("s","node","retain","a","b","lg","rg"))
    f.branch(f.op("compare.eq",l,r),"merge",[s,n,retain,l,lg,rg],"left_accumulate",[s,n,retain,l,r,lg,rg])
    s,n,retain,l,lg,rg=f.block("merge",args("s","node","retain","a","lg","rg"));merged=f.own("shared_sum",s,l,lg,rg)
    f.branch(nz(f,merged),"one_accumulate",[s,n,retain,l,merged],"zero",[])
    s,n,retain,l,g=f.block("one_accumulate",args("s","node","retain","a","gradient"))
    f.branch(eq(f,f.own("leaf_accumulate",s,l,g),1),"release",[s,n,retain],"zero",[])
    s,n,retain,l,r,lg,rg=f.block("left_accumulate",args("s","node","retain","a","b","lg","rg"))
    f.branch(eq(f,f.own("leaf_accumulate",s,l,lg),1),"right_accumulate",[s,n,retain,r,rg],"zero",[])
    s,n,retain,r,rg=f.block("right_accumulate",args("s","node","retain","b","rg"))
    f.branch(eq(f,f.own("leaf_accumulate",s,r,rg),1),"release",[s,n,retain],"zero",[])
    s,n,retain=f.block("release",args("s","node","retain"));f.branch(eq(f,retain,0),"drop",[s,n],"yes",[])
    s,n=f.block("drop",args("s","node"));f.ret(f.call("release_backward_saved",s,n))
    result(f,"yes",1);result(f,"zero",0);error(f,"shape_error",2);error(f,"bad",9);add(f)
    # Only the low-rank Half/BFloat16 leaf-matmul route is extended. Existing
    # clone chains, all F64 handlers and every unrelated dtype retain their
    # entire predecessor bodies under exact aliases.
    f=F("selected",args("s","node"));s,n=f.start
    f.branch(eq(f,f.call("halfclone2806_selected",s,n),1),"operation",[s,n],"no",[])
    s,n=f.block("operation",args("s","node"));p=f.call("dptr",s,n)
    f.ret(f.choose(eq(f,f.load(s,p,40),25),f.const(1),f.const(0)));result(f,"no",0);add(f)
    for name in ("halfclone2806_audit_node","u1542_rankn_adview_admit"):
        f=F("route_"+name,args("s","node"));s,n=f.start
        f.branch(eq(f,f.own("node_valid",s,n),1),"yes",[],"previous",[s,n])
        s,n=f.block("previous",args("s","node"));f.ret(f.call(PFX+"previous_"+name,s,n));result(f,"yes",1)
        replace(name,f.done().replace("fn "+PFX+"route_"+name+"(","fn "+name+"("))
    f=F("execute",args("s","node","seed","retain"));s,n,g,retain=f.start;floor=f.call("getw",s,f.const(8))
    f.branch(eq(f,f.own("backward",s,n,g,retain),1),"finish",[s,floor],"zero",[])
    s,floor=f.block("finish",args("s","floor"));f.ret(f.call("finish_command",s,floor));result(f,"zero",0);add(f)
    f=F("backward_route",args("s","node","seed","retain"));s,n,g,retain=f.start
    f.branch(eq(f,f.own("selected",s,n),1),"matmul",[s,n,g,retain],"previous",[s,n,g,retain])
    s,n,g,retain=f.block("matmul",args("s","node","seed","retain"));f.ret(f.own("execute",s,n,g,retain))
    s,n,g,retain=f.block("previous",args("s","node","seed","retain"));f.ret(f.call(PFX+"previous_backward_execute",s,n,g,retain))
    replace("backward_execute",f.done().replace("fn "+PFX+"backward_route(","fn backward_execute("))
    f=F("row_release",args("s","node"));s,n=f.start
    f.branch(eq(f,f.call("halfclone2806_selected",s,n),1),"classify",[s,n],"previous",[s,n])
    s,n=f.block("classify",args("s","node"));p=f.call("dptr",s,n);op=f.load(s,p,40)
    supported=f.op("bool.or",eq(f,op,0),eq(f,op,25))
    retained=ands(f,supported,eq(f,f.load(s,p,200),0),f.op("compare.gt",f.load(s,p,208),f.const(0)))
    f.branch(retained,"validate",[s,n,op],"previous",[s,n])
    s,n,op=f.block("validate",args("s","node","op"))
    f.branch(eq(f,op,0),"leaf",[s,n],"matmul",[s,n])
    s,n=f.block("leaf",args("s","node"));f.branch(eq(f,f.call("halfad2774_leaf_valid",s,n),1),"incoming",[s,n],"bad",[s])
    s,n=f.block("matmul",args("s","node"));f.branch(eq(f,f.own("node_valid",s,n),1),"incoming",[s,n],"bad",[s])
    s,n=f.block("incoming",args("s","node"));v=f.call("stridedchain2414_incoming_valid",s,n)
    f.branch(eq(f,v,1),"yes",[],"bad",[s])
    s,n=f.block("previous",args("s","node"));f.ret(f.call(PFX+"previous_tensor_row_release",s,n));result(f,"yes",1);error(f,"bad",9)
    replace("tensor_row_release",f.done().replace("fn "+PFX+"row_release(","fn tensor_row_release("))
    f=F("graph_release",args("s","node"));s,n=f.start
    f.branch(eq(f,f.own("selected",s,n),1),"counts",[s,n],"previous",[s,n])
    s,n=f.block("counts",args("s","node"));p=f.call("dptr",s,n);dead=eq(f,f.op("bit.or",f.load(s,p,200),f.load(s,p,208)),0)
    f.branch(dead,"validate",[s,n],"previous",[s,n])
    s,n=f.block("validate",args("s","node"));f.branch(eq(f,f.own("node_valid",s,n),1),"ordered",[s,n],"bad",[s])
    s,n=f.block("ordered",args("s","node"));f.ret(f.call("tb221_graph_node_release_ordered",s,n))
    s,n=f.block("previous",args("s","node"));f.ret(f.call(PFX+"previous_dtype_original_graph_node_release",s,n));error(f,"bad",9)
    replace("dtype_original_graph_node_release",f.done().replace("fn "+PFX+"graph_release(","fn dtype_original_graph_node_release("))
    # New typed matmul admission is bounded to the original low-rank public
    # contract. Every preexisting F32/F64/high-rank route remains byte-exact.
    f=F("public_matmul",args("s","a","b"));s,l,r=f.start
    f.branch(eq(f,f.call("valid",s,l),1),"dtype",[s,l,r],"zero",[])
    s,l,r=f.block("dtype",args("s","a","b"));p=f.call("dptr",s,l);dtype=f.call("tensor_dtype",s,l)
    f.branch(f.op("compare.le",f.load(s,p),f.const(4)),"half",[s,l,r,dtype],"previous",[s,l,r])
    s,l,r,dtype=f.block("half",args("s","a","b","dtype"))
    f.branch(eq(f,dtype,5),"half_call",[s,l,r],"bf16",[s,l,r,dtype])
    s,l,r=f.block("half_call",args("s","a","b"));f.ret(f.call("typedmm_lowrank_half_tensor",s,l,r))
    s,l,r,dtype=f.block("bf16",args("s","a","b","dtype"))
    f.branch(eq(f,dtype,6),"bf16_call",[s,l,r],"previous",[s,l,r])
    s,l,r=f.block("bf16_call",args("s","a","b"));f.ret(f.call("typedmm_lowrank_bf16_tensor",s,l,r))
    s,l,r=f.block("previous",args("s","a","b"));f.ret(f.call(PFX+"previous_matmul",s,l,r));result(f,"zero",0)
    replace("matmul",f.done().replace("fn "+PFX+"public_matmul(","fn matmul("))
    f=F("public_argument",args("s","opcode","position","handle"));s,op,pos,h=f.start
    selected=ands(f,eq(f,op,32),f.op("bool.or",eq(f,pos,1),eq(f,pos,2)))
    f.branch(selected,"lookup",[s,op,pos,h],"previous",[s,op,pos,h])
    s,op,pos,h=f.block("lookup",args("s","opcode","position","handle"));n=f.call("rankn_previous_public_node",s,h)
    f.branch(nz(f,n),"dtype",[s,op,pos,h,n],"zero",[])
    s,op,pos,h,n=f.block("dtype",args("s","opcode","position","handle","node"));dtype=f.call("tensor_dtype",s,n)
    p=f.call("dptr",s,n);typed=f.op("bool.or",eq(f,dtype,5),eq(f,dtype,6))
    f.branch(ands(f,typed,f.op("compare.le",f.load(s,p),f.const(4))),"accepted",[n],"previous",[s,op,pos,h])
    n,=f.block("accepted",args("node"));f.ret(n)
    s,op,pos,h=f.block("previous",args("s","opcode","position","handle"));f.ret(f.call(PFX+"previous_command_argument",s,op,pos,h));result(f,"zero",0)
    replace("command_argument",f.done().replace("fn "+PFX+"public_argument(","fn command_argument("))
    emitted=text
    for n,b in replacements.items():need(emitted.count(old[n])==1,"unique old body");emitted=emitted.replace(old[n],b)
    for n,b in new.items():emitted+=b
    recovered=emitted
    for n,b in reversed(list(new.items())):need(recovered.endswith(b),"whole suffix inverse");recovered=recovered[:-len(b)]
    for n,b in replacements.items():need(recovered.count(b)==1,"whole replacement inverse");recovered=recovered.replace(b,old[n])
    need(recovered==text,"entire parent recovered")
    ms=list(re.finditer(r"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",emitted,re.M));bodies={m[1]:m[0] for m in ms}
    need(len(ms)==len(bodies)==len(old)+len(new),"all unique successor functions")
    arities={n:len(re.match(r"^fn \w+\(([^)]*)\)",b)[1].split(",")) if re.match(r"^fn \w+\(([^)]*)\)",b)[1] else 0 for n,b in bodies.items()}
    calls={n:set() for n in bodies};external={}
    for n,b in bodies.items():
        for m in re.finditer(r'\bcall\(([^\n)]*)\) \{"function":"(\w+)"\}',b):
            argc=0 if not m[1] else len(m[1].split(","));target=m[2]
            if target in bodies:need(argc==arities[target],("native call arity",n,target,argc,arities[target]));calls[n].add(target)
            else:external.setdefault(target,set()).add(argc)
    parent_external={}
    for n,b in old.items():
        for m in re.finditer(r'\bcall\(([^\n)]*)\) \{"function":"(\w+)"\}',b):
            if m[2] not in old:parent_external.setdefault(m[2],set()).add(0 if not m[1] else len(m[1].split(",")))
    need(external==parent_external,"exact old external dependency set")
    active=set();done=set()
    def visit(n):
        need(n not in active,("native call cycle",n))
        if n in done:return
        active.add(n)
        for c in calls[n]:visit(c)
        active.remove(n);done.add(n)
    for n in bodies:visit(n)
    readonly_closures={}
    forbidden=('"function":"putw"','"function":"terror"','"function":"typed_store"','"function":"so_put"','buffer.store(','buffer.store_bytes(','buffer.try_new(','owner.drop(')
    for root in ("leaf_valid","save_valid","shape_valid","node_valid","selected"):
        closure=set()
        def collect(n):
            if n in closure:return
            closure.add(n)
            for c in calls[n]:collect(c)
        collect(PFX+root)
        for n in closure:
            need(not any(x in bodies[n] for x in forbidden),("whole readonly admission",root,n))
            for call in re.findall(r'\{"function":"(\w+)"\}',bodies[n]):need(call in bodies,("readonly external",root,call))
        readonly_closures[PFX+root]=sorted(closure)
    for n,b in old.items():
        if n not in replacements:need(bodies[n]==b,("entire untouched original body",n))
    a.out.mkdir(parents=True,exist_ok=False)
    (a.out/"aggregate.hepta").write_bytes(emitted.encode())
    delta="\n".join([*replacements.values(),*new.values()]);(a.out/"complete-delta.hepta").write_text(delta)
    report=dict(schema="heptatorch.current2962-half-bf16-leaf-matmul-autograd.native-source.v1",status="PASS_COMPLETE_SOURCE_INVERSE",parent=pin(parent_raw),source=pin(emitted),functions=len(bodies),added_functions=len(new),changed_functions=list(replacements),original_unchanged_functions=len(old)-len(replacements),whole_parent_inverse=True,complete_parent_inverse=True,changed_originals=list(replacements),clone_inverses=inverses,imported_forward_functions={n:pin(b) for n,b in imports.items()},imported_owned_accumulator=pin(owned_raw),current2962_leaf_and_retained_layout_and_version_functions_unchanged=True,whole_changed_original_bodies={n:old[n] for n in replacements},native_call_arity_checked=True,native_call_DAG_checked=True,readonly_admission_closures=readonly_closures,all_unchanged_original_bodies_checked=True,external_calls={k:sorted(v) for k,v in external.items()},native_executed=False,full_pytorch_rewrite_complete=False,scope="Half/BFloat16 rank1..4 matmul with two original leaf inputs, native F32 contractions and dtype-rounded batch reduction, retained result and leaf accumulation, exact saved tokens, ordinary public lifecycle. Current2962 Half leaf/retained layout, Version and clone bodies, plus every F64 implementation, remain unchanged. Only two strict public matmul entry wrappers and five current AD/admission/lifecycle entries are replaced with complete aliases. New owned matmul gradients use a separate exact predecessor accumulator. Same-image actual192, clone108 and complete pure qualifications are pending.")
    (a.out/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("status","source","functions","added_functions","changed_functions","original_unchanged_functions","whole_parent_inverse")},sort_keys=True),flush=True)
if __name__=="__main__":main()
