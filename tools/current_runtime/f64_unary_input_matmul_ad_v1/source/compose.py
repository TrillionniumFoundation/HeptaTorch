#!/usr/bin/env python3
"""Emit native F64 matmul VJPs over unary/clone input DAGs; Python edits source only."""
import argparse, ast, hashlib, json, re
from pathlib import Path
HERE=Path(__file__).resolve().parent
PFX="f64mmad2806_"
PARENT="5b8fba1a1f17792e0964a1223b1e0a17868946026704b4a50baeceaa4048057e"
def need(v,m):
    if not v: raise ValueError(m)
def pin(b):
    if isinstance(b,str):b=b.encode()
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output","--out",dest="out",type=Path,required=True);a=p.parse_args()
    raw=a.parent.read_bytes();need(pin(raw)==dict(bytes=9324076,sha256=PARENT),"whole parent2806")
    text=raw.decode();matches=list(re.finditer(r"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",text,re.M));old={m[1]:m[0] for m in matches}
    need(len(old)==len(matches)==2806 and PFX not in text,"all unique parent functions and fresh namespace")
    basis=(HERE/"basis-hia-dsl.py").read_bytes()
    need(pin(basis)==dict(bytes=50301,sha256="22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77"),"whole original DSL")
    tree=ast.parse(basis);nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in ("need","args","Function","result","error")]
    env=dict(json=json,PREFIX=PFX);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(HERE/"basis-hia-dsl.py"),"exec"),env)
    F,args,result,error=[env[k] for k in ("Function","args","result","error")]
    new={};replacements={};inverses=[]
    def add(f):
        need(f.name not in new and f.name not in old,"unique native helper");new[f.name]=f.done()
    def clone(name,suffix,changes=()):
        target=PFX+suffix;before=old[name];after=before;log=[]
        for x,y in [("fn "+name+"(","fn "+target+"("),*changes]:
            n=after.count(x);need(n>0 and x!=y and y not in after,("unambiguous native clone",name,x));after=after.replace(x,y);log.append(dict(before=x,after=y,count=n))
        recovered=after
        for e in reversed(log):need(recovered.count(e["after"])==e["count"],"whole clone inverse count");recovered=recovered.replace(e["after"],e["before"])
        need(recovered==before,"complete original clone inverse");need(target not in new,"unique clone");new[target]=after
        inverses.append(dict(original=name,derived=target,edits=log,original_pin=pin(before),derived_pin=pin(after),whole_original_inverse=True))
    def replace(name,body):
        need(name not in replacements,"one whole replacement");replacements[name]=body;clone(name,"previous_"+name)
    def eq(f,v,k):return f.op("compare.eq",v,f.const(k))
    def nz(f,v):return f.op("compare.ne",v,f.const(0))
    def ands(f,*xs):
        v=xs[0]
        for x in xs[1:]:v=f.op("bool.and",v,x)
        return v
    def shape_at(f,s,p,i):return f.load(s,f.op("int.add.wrap",f.at(p,96),f.op("int.mul.wrap",i,f.const(8))))
    chain=["record_body","history_original_record","mixed_original_record","view_previous_record","record"]
    for name in chain:
        changes=[('"function":"'+c+'"','"function":"'+PFX+c+'"') for c in chain if '"function":"'+c+'"' in old[name]]
        if name=="record_body":changes.append(('"function":"saved_copy"','"function":"'+PFX+'saved_copy"'))
        clone(name,name,changes)
    clone("saved_copy","saved_copy",[
        ('v25:u64 = const() {"value":4}','v25:u64 = const() {"value":8}'),
        ('v72:u64 = const() {"value":4}','v72:u64 = const() {"value":8}'),
        ('v124:u64 = const() {"value":4}','v124:u64 = const() {"value":8}'),
        ('"function":"put4"','"function":"putw"')])
    clone("matmul_saved_get","saved_get",[
        ('v38:u64 = const() {"value":4}','v38:u64 = const() {"value":8}'),
        ('v41:u64 = call(v13,v40) {"function":"get4"}','v41:u64 = call(v13,v40) {"function":"getw"}')])
    clone("f64matmul2781_tensor","tensor_body",[
        ('"function":"f64_valid"','"function":"'+PFX+'input"'),
        ('"function":"f64matmul2781_new"','"function":"'+PFX+'new"')])
    # Descending clone edges establish a finite input DAG without a recursive call.
    f=F("leaf_base",args("s","node"));s,n=f.start;f.jump("loop",[s,n])
    s,n=f.block("loop",args("s","node"))
    f.branch(eq(f,f.call(PFX+"previous_f64ad_node_valid",s,n),1),"kind",[s,n],"clone",[s,n])
    s,n=f.block("kind",args("s","node"));p=f.call("dptr",s,n)
    f.branch(eq(f,f.load(s,p,40),0),"done",[n],"unary_parent",[s,p])
    s,p=f.block("unary_parent",args("s","p"));f.jump("loop",[s,f.load(s,p,48)])
    s,n=f.block("clone",args("s","node"))
    f.branch(eq(f,f.own("clone_valid",s,n),1),"parent",[s,n],"no",[])
    s,n=f.block("parent",args("s","node"));p=f.call("dptr",s,n)
    f.branch(eq(f,f.load(s,p,40),17),"loop",[s,f.load(s,p,48)],"no",[])
    n,=f.block("done",args("node"));f.ret(n);result(f,"no",0);add(f)
    f=F("leaf_valid",args("s","node"));s,n=f.start
    f.ret(f.choose(nz(f,f.own("leaf_base",s,n)),f.const(1),f.const(0)));add(f)
    f=F("input",args("s","node"));s,n=f.start;f.branch(eq(f,f.own("leaf_valid",s,n),1),"yes",[],"unsupported",[s]);result(f,"yes",1);error(f,"unsupported",7);add(f)
    f=F("new",args("s","rank","shape","requires"));s,r,sh,rg=f.start
    f.ret(f.call("typed_descriptor",s,r,sh,f.const(0),f.const(1),f.const(4)));add(f)
    f=F("dispatch",args("s","a","b"));s,l,r=f.start
    va=f.call("valid",s,l);vb=f.call("valid",s,r);f.branch(ands(f,nz(f,va),nz(f,vb)),"inspect",[s,l,r],"zero",[])
    s,l,r=f.block("inspect",args("s","a","b"));lp=f.call("dptr",s,l);rp=f.call("dptr",s,r);req=f.op("bit.or",f.load(s,lp,32),f.load(s,rp,32))
    f.branch(eq(f,req,0),"old",[s,l,r],"ad",[s,l,r])
    s,l,r=f.block("old",args("s","a","b"));f.ret(f.call("f64matmul2781_tensor",s,l,r))
    s,l,r=f.block("ad",args("s","a","b"));y=f.own("tensor_body",s,l,r);f.branch(nz(f,y),"record",[s,l,r,y],"zero",[])
    s,l,r,y=f.block("record",args("s","a","b","y"));yp=f.call("dptr",s,y)
    f.put(s,yp,32,f.const(1));f.put(s,yp,176,f.call("f64matmul2781_batches",s,l,r));f.put(s,yp,184,f.call("f64matmul2781_inner",s,l))
    f.ret(f.own("record",s,y,f.const(25),l,r));result(f,"zero",0);add(f)
    f=F("save_valid",args("s","token","node","copied"));s,t,n,c=f.start
    f.branch(eq(f,c,0),"alias",[s,t,n],"copy_flag",[s,t,n,c])
    s,t,n=f.block("alias",args("s","token","node"));f.ret(f.call("f64ad_saved_valid",s,t,n))
    s,t,n,c=f.block("copy_flag",args("s","token","node","copied"));f.branch(eq(f,c,1),"row",[s,t,n],"no",[])
    s,t,n=f.block("row",args("s","token","node"));row=f.call("so_saved_live",s,t);f.branch(nz(f,row),"objects",[s,n,row],"no",[])
    s,n,row=f.block("objects",args("s","node","row"));st=f.call("so_uget",s,f.at(row,16));vr=f.call("so_uget",s,f.at(row,24));sr=f.call("so_storage_live",s,st);vv=f.call("so_version_live",s,vr)
    f.branch(ands(f,nz(f,sr),nz(f,vv)),"extent",[s,n,row,sr],"no",[])
    s,n,row,sr=f.block("extent",args("s","node","row","storage"));np=f.call("dptr",s,n);length=f.op("int.mul.wrap",f.load(s,np,8),f.const(8))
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
    f.branch(eq(f,f.call("f64ad_geometry",s,n),1),"fields",[s,n],"no",[])
    s,n=f.block("fields",args("s","node"));p=f.call("dptr",s,n)
    zeros=[24,160,168,248,256,264,272,296,368,376,*range(408,576,8),*range(584,672,8)]
    acc=f.const(0)
    for off in zeros:acc=f.op("bit.or",acc,f.load(s,p,off))
    checks=[eq(f,acc,0),eq(f,f.load(s,p,40),25),eq(f,f.load(s,p,32),1)]
    for off in (72,80,328,344,352):checks.append(f.op("compare.le",f.load(s,p,off),f.const(1)))
    checks.extend([eq(f,f.op("bit.or",f.load(s,p,72),f.load(s,p,80)),1),f.op("compare.le",f.load(s,p,312),f.load(s,p,208)),eq(f,f.call("f64ad_binding_valid",s,n),1)])
    l=f.load(s,p,48);r=f.load(s,p,56)
    for v in (l,r):checks.extend([f.op("compare.gt",v,f.const(0)),f.op("compare.lt",v,n)])
    f.branch(ands(f,*checks),"parents",[s,n,p,l,r],"no",[])
    s,n,p,l,r=f.block("parents",args("s","node","p","a","b"))
    f.branch(ands(f,eq(f,f.own("leaf_valid",s,l),1),eq(f,f.own("leaf_valid",s,r),1)),"shape",[s,n,p,l,r],"no",[])
    s,n,p,l,r=f.block("shape",args("s","node","p","a","b"));f.branch(eq(f,f.own("shape_valid",s,n,l,r),1),"saves",[s,p,l,r],"no",[])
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
    # Check every SavedTensor before any VJP allocation or gradient mutation.
    f=F("input_preflight",args("s","node"));s,n=f.start;f.jump("loop",[s,n])
    s,n=f.block("loop",args("s","node"))
    supported=f.op("bool.or",eq(f,f.call(PFX+"previous_f64ad_node_valid",s,n),1),eq(f,f.own("clone_valid",s,n),1))
    f.branch(supported,"kind",[s,n],"unsupported",[s])
    s,n=f.block("kind",args("s","node"));p=f.call("dptr",s,n);op=f.load(s,p,40)
    f.branch(eq(f,op,0),"yes",[],"edge",[s,p,op])
    s,p,op=f.block("edge",args("s","p","operation"));parent=f.load(s,p,48)
    f.branch(eq(f,op,17),"loop",[s,parent],"saved",[s,p,op,parent])
    s,p,op,parent=f.block("saved",args("s","p","operation","parent"))
    f.branch(eq(f,f.load(s,p,328),0),"check",[s,p,op,parent],"freed",[s])
    s,p,op,parent=f.block("check",args("s","p","operation","parent"))
    token=f.choose(eq(f,op,13),f.load(s,p,280),f.load(s,p,296))
    f.branch(eq(f,f.call("graph_saved_check",s,token),1),"loop",[s,parent],"zero",[])
    result(f,"yes",1);result(f,"zero",0);error(f,"unsupported",7);error(f,"freed",5);add(f)
    f=F("preflight",args("s","node"));s,n=f.start;f.branch(eq(f,f.own("node_valid",s,n),1),"live",[s,n],"unsupported",[s])
    s,n=f.block("live",args("s","node"));p=f.call("dptr",s,n);f.branch(eq(f,f.load(s,p,328),0),"first",[s,p],"freed",[s])
    s,p=f.block("first",args("s","p"));t=f.load(s,p,280);f.branch(eq(f,t,0),"second",[s,p],"first_check",[s,p,t])
    s,p,t=f.block("first_check",args("s","p","token"));f.branch(eq(f,f.call("graph_saved_check",s,t),1),"second",[s,p],"zero",[])
    s,p=f.block("second",args("s","p"));t=f.load(s,p,288);f.branch(eq(f,t,0),"inputs",[s,p],"second_check",[s,p,t])
    s,p,t=f.block("second_check",args("s","p","token"))
    f.branch(eq(f,f.call("graph_saved_check",s,t),1),"inputs",[s,p],"zero",[])
    s,p=f.block("inputs",args("s","p"));l=f.load(s,p,48);r=f.load(s,p,56)
    f.branch(eq(f,f.own("input_preflight",s,l),1),"right_input",[s,r],"zero",[])
    s,r=f.block("right_input",args("s","right"));f.ret(f.own("input_preflight",s,r))
    result(f,"zero",0);error(f,"unsupported",7);error(f,"freed",5);add(f)
    f=F("zeros_like",args("s","node"));s,n=f.start;y=f.call("f64ad_empty_like",s,n);f.branch(nz(f,y),"begin",[s,y],"zero",[])
    s,y=f.block("begin",args("s","y"));p=f.call("dptr",s,y);count=f.load(s,p,8);f.jump("loop",[s,y,count,f.const(0)])
    s,y,count,i=f.block("loop",args("s","y","count","i"));f.branch(f.op("compare.lt",i,count),"element",[s,y,count,i],"done",[y])
    s,y,count,i=f.block("element",args("s","y","count","i"));f.call("typed_store",s,f.call("taddr",s,y,i),f.const(8),f.const(0));f.jump("loop",[s,y,count,f.op("int.add.wrap",i,f.const(1))])
    y,=f.block("done",args("y"));f.ret(y);result(f,"zero",0);add(f)
    # Fixed PyTorch d0f2af8: LinearAlgebra::_matmul_impl/should_fold.
    # The existing complete fold_view predicate handles singleton dimensions/strides.
    f=F("fold_route",args("s","node"));s,n=f.start;p=f.call("dptr",s,n);l=f.load(s,p,48);r=f.load(s,p,56)
    ap=f.call("dptr",s,l);bp=f.call("dptr",s,r);ar=f.load(s,ap);br=f.load(s,bp)
    f.branch(ands(f,f.op("compare.ge",ar,f.const(3)),f.op("compare.le",br,f.const(2))),"left",[s,l,bp],"right_test",[s,l,r,ap,ar,br])
    s,l,bp=f.block("left",args("s","a","bp"));fold=f.op("bool.or",eq(f,f.load(s,bp,32),1),eq(f,f.call("fold_view",s,l,f.const(0),f.const(0)),1))
    f.ret(f.choose(fold,f.const(1),f.const(0)))
    s,l,r,ap,ar,br=f.block("right_test",args("s","a","b","ap","ar","br"))
    f.branch(ands(f,f.op("compare.ge",br,f.const(3)),f.op("compare.le",ar,f.const(2))),"right",[s,r,ap,ar],"none",[])
    s,r,ap,ar=f.block("right",args("s","b","ap","ar"))
    fold=f.op("bool.or",eq(f,f.load(s,ap,32),1),ands(f,f.op("compare.ne",ar,f.const(2)),eq(f,f.call("fold_view",s,r,f.const(0),f.const(1)),1)))
    f.ret(f.choose(fold,f.const(2),f.const(0)));result(f,"none",0);add(f)
    f=F("direct_side",args("s","node","side"));s,n,side=f.start;p=f.call("dptr",s,n)
    ap=f.call("dptr",s,f.load(s,p,48));bp=f.call("dptr",s,f.load(s,p,56));ar=f.load(s,ap);br=f.load(s,bp)
    fold=f.own("fold_route",s,n)
    left=ands(f,eq(f,br,1),f.op("bool.or",f.op("compare.le",ar,f.const(2)),eq(f,fold,1)))
    right=ands(f,eq(f,ar,1),f.op("bool.or",f.op("compare.le",br,f.const(2)),eq(f,fold,2)))
    selected=f.op("bool.or",ands(f,eq(f,side,0),left),ands(f,eq(f,side,1),right))
    f.ret(f.choose(selected,f.const(1),f.const(0)));add(f)
    # clone_obey_contract uses empty_strided.copy_: create the actual copy and bump once.
    f=F("right_contract",args("s","node","gradient"));s,n,g=f.start
    f.branch(eq(f,g,0),"zero",[],"inspect",[s,n,g])
    s,n,g=f.block("inspect",args("s","node","gradient"));p=f.call("dptr",s,n);l=f.load(s,p,48);r=f.load(s,p,56)
    copied=ands(f,eq(f,f.own("fold_route",s,n),2),eq(f,f.call("matmul_copy_side",s,l,r,f.const(1)),1))
    f.branch(copied,"allocate",[s,r,g],"unchanged",[g])
    s,n,g=f.block("allocate",args("s","node","gradient"));y=f.call("f64ad_empty_like",s,n)
    f.branch(nz(f,y),"begin",[s,g,y],"zero",[])
    s,g,y=f.block("begin",args("s","gradient","copy"));count=f.load(s,f.call("dptr",s,y),8);f.jump("loop",[s,g,y,count,f.const(0)])
    s,g,y,count,i=f.block("loop",args("s","gradient","copy","count","i"));f.branch(f.op("compare.lt",i,count),"copy",[s,g,y,count,i],"bump",[s,y])
    s,g,y,count,i=f.block("copy",args("s","gradient","copy","count","i"))
    f.call("typed_store",s,f.call("taddr",s,y,i),f.const(8),f.call("tget",s,g,i));f.jump("loop",[s,g,y,count,f.op("int.add.wrap",i,f.const(1))])
    s,y=f.block("bump",args("s","copy"));f.branch(eq(f,f.call("bump_version",s,y),1),"unchanged",[y],"zero",[])
    g,=f.block("unchanged",args("gradient"));f.ret(g);result(f,"zero",0);add(f)
    # Direct dot/mm VJPs own their contributions, so InputBuffer merges in place.
    # BMM reshape contributions retain view ownership and require an out-of-place sum.
    f=F("shared_sum",args("s","node","left","right","owned"));s,n,l,r,owned=f.start
    f.branch(eq(f,owned,1),"begin",[s,l,r],"out_of_place",[s,n,l,r])
    s,n,l,r=f.block("out_of_place",args("s","node","left","right"));f.ret(f.call("f64ad_retained_sum",s,n,l,r))
    s,l,r=f.block("begin",args("s","left","right"));count=f.load(s,f.call("dptr",s,l),8);f.jump("loop",[s,l,r,count,f.const(0)])
    s,l,r,count,i=f.block("loop",args("s","left","right","count","i"));f.branch(f.op("compare.lt",i,count),"sum",[s,l,r,count,i],"bump",[s,l])
    s,l,r,count,i=f.block("sum",args("s","left","right","count","i"))
    word=f.call("half_addsub_f64",f.call("tget",s,l,i),f.call("tget",s,r,i),f.const(1),f.const(0))
    f.call("typed_store",s,f.call("taddr",s,l,i),f.const(8),word);f.jump("loop",[s,l,r,count,f.op("int.add.wrap",i,f.const(1))])
    s,l=f.block("bump",args("s","left"));f.branch(eq(f,f.call("bump_version",s,l),1),"done",[l],"zero",[])
    l,=f.block("done",args("left"));f.ret(l);result(f,"zero",0);add(f)
    f=F("gadd",args("s","gradient","index","word","direct"));s,g,i,w,d=f.start
    f.branch(eq(f,d,1),"store",[s,g,i,w],"sum",[s,g,i,w])
    s,g,i,w=f.block("sum",args("s","gradient","index","word"))
    value=f.call("half_addsub_f64",f.call("tget",s,g,i),w,f.const(1),f.const(0));f.jump("store",[s,g,i,value])
    s,g,i,w=f.block("store",args("s","gradient","index","word"));f.ret(f.call("typed_store",s,f.call("taddr",s,g,i),f.const(8),w));add(f)
    f=F("vjp",args("s","node","seed","left","right"));s,n,g,l,r=f.start;p=f.call("dptr",s,n);count=f.load(s,p,8);inner=f.load(s,p,184)
    f.jump("outer",[s,n,g,l,r,count,inner,f.const(0)])
    s,n,g,l,r,count,inner,i=f.block("outer",args("s","node","seed","left","right","count","inner","i"))
    f.branch(f.op("compare.lt",i,count),"begin",[s,n,g,l,r,count,inner,i],"yes",[])
    s,n,g,l,r,count,inner,i=f.block("begin",args("s","node","seed","left","right","count","inner","i"));dy=f.call("tget",s,g,i);f.jump("inner",[s,n,g,l,r,count,inner,i,dy,f.const(0)])
    s,n,g,l,r,count,inner,i,dy,k=f.block("inner",args("s","node","seed","left","right","count","inner","i","dy","k"))
    f.branch(f.op("compare.lt",k,inner),"indices",[s,n,g,l,r,count,inner,i,dy,k],"outer",[s,n,g,l,r,count,inner,f.op("int.add.wrap",i,f.const(1))])
    s,n,g,l,r,count,inner,i,dy,k=f.block("indices",args("s","node","seed","left","right","count","inner","i","dy","k"))
    ai=f.call("matmul_index",s,n,f.const(0),i,k);bi=f.call("matmul_index",s,n,f.const(1),i,k)
    f.branch(nz(f,l),"left",[s,n,g,l,r,count,inner,i,dy,k,ai,bi],"right_test",[s,n,g,l,r,count,inner,i,dy,k,ai,bi])
    s,n,g,l,r,count,inner,i,dy,k,ai,bi=f.block("left",args("s","node","seed","left","right","count","inner","i","dy","k","ai","bi"))
    value=f.own("saved_get",s,n,f.const(1),bi);f.own("gadd",s,l,ai,f.call("half_mul_f64",dy,value,f.const(0)),f.own("direct_side",s,n,f.const(0)));f.jump("right_test",[s,n,g,l,r,count,inner,i,dy,k,ai,bi])
    s,n,g,l,r,count,inner,i,dy,k,ai,bi=f.block("right_test",args("s","node","seed","left","right","count","inner","i","dy","k","ai","bi"))
    f.branch(nz(f,r),"right",[s,n,g,l,r,count,inner,i,dy,k,ai,bi],"next",[s,n,g,l,r,count,inner,i,dy,k])
    s,n,g,l,r,count,inner,i,dy,k,ai,bi=f.block("right",args("s","node","seed","left","right","count","inner","i","dy","k","ai","bi"))
    value=f.own("saved_get",s,n,f.const(0),ai);f.own("gadd",s,r,bi,f.call("half_mul_f64",dy,value,f.const(0)),f.own("direct_side",s,n,f.const(1)));f.jump("next",[s,n,g,l,r,count,inner,i,dy,k])
    s,n,g,l,r,count,inner,i,dy,k=f.block("next",args("s","node","seed","left","right","count","inner","i","dy","k"));f.jump("inner",[s,n,g,l,r,count,inner,i,dy,f.op("int.add.wrap",k,f.const(1))])
    result(f,"yes",1);add(f)
    f=F("leaf_accumulate",args("s","node","gradient"));s,n,g=f.start;f.branch(nz(f,g),"enabled",[s,n,g],"yes",[])
    s,n,g=f.block("enabled",args("s","node","gradient"));p=f.call("dptr",s,n);f.branch(eq(f,f.load(s,p,32),1),"accumulate",[s,n,g],"yes",[])
    s,n,g=f.block("accumulate",args("s","node","gradient"));f.ret(f.call("f64ad_accumulate",s,n,g));result(f,"yes",1);add(f)
    # A retained clone receives its own native copy. Its identity VJP forwards
    # the original contribution, preserving leaf version/storage semantics.
    f=F("clone_step",args("s","node","gradient","retain"));s,n,g,retain=f.start
    row=f.call("retained_row",s,n)
    f.branch(nz(f,row),"flag",[s,n,g,retain,row],"bad",[s])
    s,n,g,retain,row=f.block("flag",args("s","node","gradient","retain","row"))
    flag=f.op("bit.and",f.call("so_uget",s,f.at(row,56)),f.const(1))
    f.branch(eq(f,flag,1),"copy",[s,n,g,retain],"release",[s,n,retain])
    s,n,g,retain=f.block("copy",args("s","node","gradient","retain"));copy=f.call("f64ad_seed",s,n,g)
    f.branch(nz(f,copy),"accumulate",[s,n,copy,retain],"zero",[])
    s,n,g,retain=f.block("accumulate",args("s","node","gradient","retain"))
    f.branch(eq(f,f.call("f64ad_accumulate",s,n,g),1),"release",[s,n,retain],"zero",[])
    s,n,retain=f.block("release",args("s","node","retain"))
    f.branch(eq(f,retain,0),"drop",[s,n],"parent",[s,n])
    s,n=f.block("drop",args("s","node"))
    f.branch(eq(f,f.call("release_backward_saved",s,n),1),"parent",[s,n],"zero",[])
    s,n=f.block("parent",args("s","node"));f.ret(f.load(s,f.call("dptr",s,n),48))
    result(f,"zero",0);error(f,"bad",9);add(f)
    # Reverse topological cursors carry contribution ownership and arrival order.
    # Unary VJPs allocate exclusive buffers; clone VJPs preserve the input buffer.
    # The first arriving contribution determines InputBuffer's in-place choice.
    f=F("input_backward",args("s","left","right","lg","rg","retain"));s,l,r,lg,rg,retain=f.start
    lo=f.choose(f.op("compare.le",f.load(s,f.call("dptr",s,l)),f.const(2)),f.const(1),f.const(0))
    ro=f.choose(f.op("compare.le",f.load(s,f.call("dptr",s,r)),f.const(2)),f.const(1),f.const(0))
    l=f.choose(nz(f,lg),l,f.const(0));r=f.choose(nz(f,rg),r,f.const(0))
    f.jump("loop",[s,l,r,lg,rg,retain,lo,ro,f.const(2)])
    s,l,r,lg,rg,retain,lo,ro,last=f.block("loop",args("s","left","right","lg","rg","retain","lo","ro","last"))
    f.branch(eq(f,f.op("bit.or",l,r),0),"yes",[],"same",[s,l,r,lg,rg,retain,lo,ro,last])
    s,l,r,lg,rg,retain,lo,ro,last=f.block("same",args("s","left","right","lg","rg","retain","lo","ro","last"))
    f.branch(f.op("compare.eq",l,r),"merge",[s,l,lg,rg,retain,lo,ro,last],"order",[s,l,r,lg,rg,retain,lo,ro])
    s,l,lg,rg,retain,lo,ro,last=f.block("merge",args("s","node","lg","rg","retain","lo","ro","last"))
    right_first=eq(f,last,0);first=f.choose(right_first,rg,lg);second=f.choose(right_first,lg,rg);owned=f.choose(right_first,ro,lo)
    g=f.own("shared_sum",s,l,first,second,owned)
    f.branch(nz(f,g),"loop",[s,l,f.const(0),g,f.const(0),retain,f.const(1),f.const(0),f.const(2)],"zero",[])
    s,l,r,lg,rg,retain,lo,ro=f.block("order",args("s","left","right","lg","rg","retain","lo","ro"))
    left=f.op("compare.gt",l,r);n=f.choose(left,l,r);g=f.choose(left,lg,rg);owned=f.choose(left,lo,ro);side=f.choose(left,f.const(0),f.const(1))
    p=f.call("dptr",s,n);op=f.load(s,p,40)
    f.branch(eq(f,op,0),"leaf",[s,l,r,lg,rg,retain,lo,ro,n,g,side],"edge",[s,l,r,lg,rg,retain,lo,ro,n,g,owned,side,op])
    s,l,r,lg,rg,retain,lo,ro,n,g,side=f.block("leaf",args("s","left","right","lg","rg","retain","lo","ro","node","gradient","side"))
    f.branch(eq(f,f.own("leaf_accumulate",s,n,g),1),"next",[s,l,r,lg,rg,retain,lo,ro,side,f.const(0),f.const(0),f.const(0)],"zero",[])
    s,l,r,lg,rg,retain,lo,ro,n,g,owned,side,op=f.block("edge",args("s","left","right","lg","rg","retain","lo","ro","node","gradient","owned","side","operation"))
    f.branch(eq(f,op,17),"capture",[s,l,r,lg,rg,retain,lo,ro,n,g,side,g,owned],"unary",[s,l,r,lg,rg,retain,lo,ro,n,g,side])
    s,l,r,lg,rg,retain,lo,ro,n,g,side=f.block("unary",args("s","left","right","lg","rg","retain","lo","ro","node","gradient","side"))
    next_gradient=f.call("f64ad_step",s,n,g)
    f.branch(nz(f,next_gradient),"capture",[s,l,r,lg,rg,retain,lo,ro,n,g,side,next_gradient,f.const(1)],"zero",[])
    s,l,r,lg,rg,retain,lo,ro,n,g,side,next_gradient,next_owned=f.block("capture",args("s","left","right","lg","rg","retain","lo","ro","node","gradient","side","next_gradient","next_owned"))
    parent=f.own("clone_step",s,n,g,retain)
    f.branch(nz(f,parent),"next",[s,l,r,lg,rg,retain,lo,ro,side,parent,next_gradient,next_owned],"zero",[])
    s,l,r,lg,rg,retain,lo,ro,side,parent,g,owned=f.block("next",args("s","left","right","lg","rg","retain","lo","ro","side","parent","gradient","owned"))
    left=eq(f,side,0);l=f.choose(left,parent,l);r=f.choose(left,r,parent)
    lg=f.choose(left,g,lg);rg=f.choose(left,rg,g);lo=f.choose(left,owned,lo);ro=f.choose(left,ro,owned)
    f.jump("loop",[s,l,r,lg,rg,retain,lo,ro,side])
    result(f,"yes",1);result(f,"zero",0);add(f)
    f=F("backward",args("s","node","seed","retain"));s,n,g,retain=f.start
    f.branch(eq(f,f.own("preflight",s,n),1),"seed_kind",[s,n,g,retain],"zero",[])
    s,n,g,retain=f.block("seed_kind",args("s","node","seed","retain"));f.branch(eq(f,g,0),"implicit",[s,n,g,retain],"explicit",[s,n,g,retain])
    s,n,g,retain=f.block("implicit",args("s","node","seed","retain"));p=f.call("dptr",s,n);f.branch(eq(f,f.load(s,p,8),1),"allocate_seed",[s,n,g,retain],"shape_error",[s])
    s,n,g,retain=f.block("explicit",args("s","node","seed","retain"));good=ands(f,nz(f,f.call("valid",s,g)),eq(f,f.call("gradient_shape_matches",s,n,g),1))
    f.branch(good,"allocate_seed",[s,n,g,retain],"shape_error",[s])
    s,n,g,retain=f.block("allocate_seed",args("s","node","seed","retain"));seed=f.call("f64ad_seed",s,n,g);f.branch(nz(f,seed),"left_flag",[s,n,seed,retain],"zero",[])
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
    f.branch(eq(f,f.call("f64ad_accumulate",s,n,g),1),"same",[s,n,retain,l,r,lg,rg],"zero",[])
    s,n,retain,l,r,lg,rg=f.block("same",args("s","node","retain","a","b","lg","rg"))
    f.branch(eq(f,f.own("input_backward",s,l,r,lg,rg,retain),1),"release",[s,n,retain],"zero",[])
    s,n,retain=f.block("release",args("s","node","retain"));f.branch(eq(f,retain,0),"drop",[s,n],"yes",[])
    s,n=f.block("drop",args("s","node"));f.ret(f.call("release_backward_saved",s,n))
    result(f,"yes",1);result(f,"zero",0);error(f,"shape_error",2);error(f,"bad",9);add(f)
    # Ordinary low-rank F64 clone must preserve graph edges, even after matmul.
    f=F("clone_saved_empty",args("s","token","node"));s,t,n=f.start
    f.ret(f.choose(eq(f,t,0),f.const(1),f.const(0)));add(f)
    clone("f64ad_node_valid","clone_valid",[
        ('  v283:bool = bool.and(v252,v254)\n','  clone_tag:u64 = const() {"value":17}\n  v283:bool = compare.eq(unary_op,clone_tag)\n'),
        ('"function":"f64ad_saved_valid"','"function":"'+PFX+'clone_saved_empty"')])
    f=F("clone_native",args("s","node"));s,n=f.start;y=f.call("f64ad_seed",s,n,n)
    f.branch(nz(f,y),"record",[s,n,y],"zero",[])
    s,n,y=f.block("record",args("s","node","copy"));yp=f.call("dptr",s,y);f.put(s,yp,32,f.const(1))
    f.ret(f.own("record",s,y,f.const(17),n,f.const(0)));result(f,"zero",0);add(f)
    f=F("clone_dispatch",args("s","node"));s,n=f.start
    f.branch(eq(f,f.call("f64ad_node_valid",s,n),1),"requires",[s,n],"previous",[s,n])
    s,n=f.block("requires",args("s","node"));f.branch(eq(f,f.load(s,f.call("dptr",s,n),32),1),"clone",[s,n],"previous",[s,n])
    s,n=f.block("clone",args("s","node"));f.ret(f.own("clone_native",s,n))
    s,n=f.block("previous",args("s","node"));f.ret(f.call(PFX+"previous_clone",s,n))
    replace("clone",f.done().replace("fn "+PFX+"clone_dispatch(","fn clone("))
    f=F("clone_argument",args("s","opcode","position","handle"));s,op,pos,handle=f.start
    f.branch(ands(f,eq(f,op,18),eq(f,pos,1)),"lookup",[s,op,pos,handle],"previous",[s,op,pos,handle])
    s,op,pos,handle=f.block("lookup",args("s","opcode","position","handle"));n=f.call("rankn_previous_public_node",s,handle)
    f.branch(nz(f,n),"valid",[s,op,pos,handle,n],"zero",[])
    s,op,pos,handle,n=f.block("valid",args("s","opcode","position","handle","node"))
    f.branch(eq(f,f.call("f64ad_node_valid",s,n),1),"done",[n],"previous",[s,op,pos,handle])
    n,=f.block("done",args("node"));f.ret(n)
    s,op,pos,handle=f.block("previous",args("s","opcode","position","handle"));f.ret(f.call(PFX+"previous_matmulrankn2791_previous_argument",s,op,pos,handle))
    result(f,"zero",0)
    replace("matmulrankn2791_previous_argument",f.done().replace("fn "+PFX+"clone_argument(","fn matmulrankn2791_previous_argument("))
    f=F("clone_vjp",args("operation","gradient","word"));op,g,w=f.start
    f.branch(eq(f,op,17),"identity",[g],"previous",[op,g,w])
    g,=f.block("identity",args("gradient"));f.ret(g)
    op,g,w=f.block("previous",args("operation","gradient","word"));f.ret(f.call(PFX+"previous_f64ad_vjp_word",op,g,w))
    replace("f64ad_vjp_word",f.done().replace("fn "+PFX+"clone_vjp(","fn f64ad_vjp_word("))
    f=F("node_dispatch",args("s","node"));s,n=f.start;original=f.call(PFX+"previous_f64ad_node_valid",s,n)
    f.branch(eq(f,original,1),"yes",[],"matmul",[s,n]);s,n=f.block("matmul",args("s","node"));ok=f.op("bool.or",eq(f,f.own("node_valid",s,n),1),eq(f,f.own("clone_valid",s,n),1));f.ret(f.choose(ok,f.const(1),f.const(0)));result(f,"yes",1)
    replace("f64ad_node_valid",f.done().replace("fn "+PFX+"node_dispatch(","fn f64ad_node_valid("))
    x='"function":"f64matmul2781_tensor"';y='"function":"'+PFX+'dispatch"'
    need(old["matmulrankn2791_previous"].count(x)==1,"one lowrank F64 route");replace("matmulrankn2791_previous",old["matmulrankn2791_previous"].replace(x,y))
    x="block unary(unary_s:mutbuf,unary_node:u64,unary_p:u64,unary_operation:u64)\n"
    y='block unary(mm_dispatch_s:mutbuf,mm_dispatch_node:u64,mm_dispatch_p:u64,mm_dispatch_operation:u64)\n'
    y+='  mm_tag:u64 = const() {"value":25}\n  is_mm:bool = compare.eq(mm_dispatch_operation,mm_tag)\n'
    y+='  branch is_mm matmul_check(mm_dispatch_s,mm_dispatch_node) unary_old(mm_dispatch_s,mm_dispatch_node,mm_dispatch_p,mm_dispatch_operation)\n'
    y+='block matmul_check(mm_s:mutbuf,mm_node:u64)\n  mm_ok:u64 = call(mm_s,mm_node) {"function":"'+PFX+'preflight"}\n  ret(mm_ok)\n'
    y+='block unary_old(cl_s:mutbuf,cl_node:u64,cl_p:u64,cl_op:u64)\n'
    y+='  cl_tag:u64 = const() {"value":17}\n  cl_selected:bool = compare.eq(cl_op,cl_tag)\n  branch cl_selected clone_edge(cl_s,cl_p) unary_saved(cl_s,cl_node,cl_p,cl_op)\n'
    y+='block clone_edge(cl_s2:mutbuf,cl_p2:u64)\n  cl_off:u64 = const() {"value":48}\n  cl_at:u64 = int.add.wrap(cl_p2,cl_off)\n  cl_parent:u64 = call(cl_s2,cl_at) {"function":"getw"}\n  jump loop(cl_s2,cl_parent)\n'
    y+='block unary_saved(unary_s:mutbuf,unary_node:u64,unary_p:u64,unary_operation:u64)\n'
    need(old["f64ad_chain_check"].count(x)==1,"one old chain edge");replace("f64ad_chain_check",old["f64ad_chain_check"].replace(x,y))
    x="block edge(edge_s:mutbuf,edge_node:u64,edge_gradient:u64,edge_retain:u64,edge_p:u64)\n"
    y='block edge(mm_dispatch_s:mutbuf,mm_dispatch_node:u64,mm_dispatch_gradient:u64,mm_dispatch_retain:u64,mm_dispatch_p:u64)\n'
    y+='  mm_off:u64 = const() {"value":40}\n  mm_at:u64 = int.add.wrap(mm_dispatch_p,mm_off)\n  mm_op:u64 = call(mm_dispatch_s,mm_at) {"function":"getw"}\n  mm_tag:u64 = const() {"value":25}\n  is_mm:bool = compare.eq(mm_op,mm_tag)\n'
    y+='  branch is_mm matmul_edge(mm_dispatch_s,mm_dispatch_node,mm_dispatch_gradient,mm_dispatch_retain) unary_edge(mm_dispatch_s,mm_dispatch_node,mm_dispatch_gradient,mm_dispatch_retain,mm_dispatch_p)\n'
    y+='block matmul_edge(mm_s:mutbuf,mm_node:u64,mm_gradient:u64,mm_retain:u64)\n  mm_ok:u64 = call(mm_s,mm_node,mm_gradient,mm_retain) {"function":"'+PFX+'backward"}\n  ret(mm_ok)\n'
    y+='block unary_edge(edge_s:mutbuf,edge_node:u64,edge_gradient:u64,edge_retain:u64,edge_p:u64)\n'
    need(old["f64ad_backward"].count(x)==1,"one old backward edge");replace("f64ad_backward",old["f64ad_backward"].replace(x,y))
    x="  v55:bool = bool.and(v54,v48)\n"
    y='  mm_tag:u64 = const() {"value":25}\n  mm_selected:bool = compare.eq(v16,mm_tag)\n  unary_selected:bool = bool.and(v46,v48)\n  clone_tag:u64 = const() {"value":17}\n  clone_selected:bool = compare.eq(v16,clone_tag)\n  matmul_or_clone:bool = bool.or(mm_selected,clone_selected)\n  supported_kind:bool = bool.or(unary_selected,matmul_or_clone)\n  gradient_edge_kind:bool = bool.and(v44,supported_kind)\n  constant_zero:u64 = const() {"value":0}\n  constant_leaf:bool = compare.eq(v16,constant_zero)\n  constant_no_grad:bool = compare.eq(v42,constant_zero)\n  constant_edge_kind:bool = bool.and(constant_leaf,constant_no_grad)\n  owned_kind:bool = bool.or(gradient_edge_kind,constant_edge_kind)\n  v55:bool = bool.and(v52,owned_kind)\n'
    need(old["clonemix2670_previous_tensor_row_release"].count(x)==1,"one F64 release kind");replace("clonemix2670_previous_tensor_row_release",old["clonemix2670_previous_tensor_row_release"].replace(x,y))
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
    # Every emitted basic block must be reachable from its declared entry.
    # This rejects orphaned control-flow left by source rewrites before compilation.
    for function,body in bodies.items():
        blocks=list(re.finditer(r"^block (\w+)\([^\n]*\n([\s\S]*?)(?=^block |^end)",body,re.M))
        edges={}
        for block in blocks:
            jump=re.findall(r"^  jump (\w+)\([^\n]*\)$",block[2],re.M)
            branches=re.findall(r"^  branch \w+ (\w+)\([^\n]*\) (\w+)\([^\n]*\)$",block[2],re.M)
            edges[block[1]]=set(jump)|{target for pair in branches for target in pair}
        entry=re.search(r" entry\((\w+)\)\n",body)
        need(entry is not None and entry[1] in edges,("whole function CFG entry",function))
        reachable=set();pending=[entry[1]]
        while pending:
            block=pending.pop()
            need(block in edges,("whole function CFG target",function,block))
            if block in reachable:continue
            reachable.add(block);pending.extend(edges[block]-reachable)
        need(reachable==set(edges),("whole function reachable blocks",function,sorted(set(edges)-reachable)))
    active=set();done=set()
    def visit(n):
        need(n not in active,("native call cycle",n))
        if n in done:return
        active.add(n)
        for c in calls[n]:visit(c)
        active.remove(n);done.add(n)
    for n in bodies:visit(n)
    a.out.mkdir(parents=True,exist_ok=False)
    (a.out/"aggregate.hepta").write_bytes(emitted.encode())
    delta="\n".join([*replacements.values(),*new.values()]);(a.out/"complete-delta.hepta").write_text(delta)
    report=dict(schema="heptatorch.f64-leaf-matmul-autograd.native-source.v1",status="PASS_COMPLETE_SOURCE_INVERSE",parent=pin(raw),source=pin(emitted),functions=len(bodies),added_functions=len(new),changed_functions=list(replacements),original_unchanged_functions=len(old)-len(replacements),whole_parent_inverse=True,complete_parent_inverse=True,changed_originals=list(replacements),clone_inverses=inverses,whole_changed_original_bodies={n:old[n] for n in replacements},native_call_arity_checked=True,native_call_DAG_checked=True,native_CFG_reachable_checked=True,external_calls={k:sorted(v) for k,v in external.items()},native_executed=False,full_pytorch_rewrite_complete=False,scope="F64 low-rank matmul with exp/log/sigmoid/tanh/clone input DAGs ending in original leaves. SavedTensor preflight precedes gradient mutation; reverse-topological merging carries gradient ownership and arrival order. Other operand graph kinds are explicitly refused. Actual same-image qualification is required.")
    (a.out/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("status","source","functions","added_functions","changed_functions","original_unchanged_functions","whole_parent_inverse")},sort_keys=True),flush=True)
if __name__=="__main__":main()
