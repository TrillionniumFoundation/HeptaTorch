"""Native HIA provenance and bounded geometry contracts for mixed Add224."""
PREFIX="cross224_"
MAGIC_ADD=0x4849414341323234

def emit(F):
    out=[]
    f=F(PREFIX+"chain_leaf",["mutbuf","u64"]);s,n=f.args
    f.ret(f.call("tb221_source_leaf",s,n,f.c(0)));out.append(f.finish())

    f=F(PREFIX+"view_local",["mutbuf","u64"]);s,n=f.args
    m=f.call("tb221_view_meta",s,n)
    f.ret(f.val("u64","select",f.cmp("ne",m,f.c(0)),f.c(1),f.c(0)));out.append(f.finish())

    f=F(PREFIX+"leaves_compatible",["mutbuf","u64","u64"]);s,a,b=f.args
    f.br(f.cmp("eq",a,b),"yes",[],"distinct",[s,a,b])
    s,a,b=f.block("distinct",["mutbuf","u64","u64"])
    pa=f.call("dptr",s,a);pb=f.call("dptr",s,b)
    good=f.both(f.cmp("ne",f.get(s,pa,216),f.get(s,pb,216)),
                f.cmp("ne",f.get(s,pa,224),f.get(s,pb,224)))
    f.ret(f.val("u64","select",good,f.c(1),f.c(0)));out.append(f.finish())

    f=F(PREFIX+"add_common",["mutbuf","u64"]);s,n=f.args
    good=f.call("tad218_common",s,n)
    s,n=f.req(f.cmp("eq",good,f.c(1)),[s,n])
    f.ret(f.call("cross217220_exact_storage",s,n));out.append(f.finish())

    f=F(PREFIX+"add_metadata",["mutbuf","u64"]);s,n=f.args
    s,n=f.req(f.both(f.cmp("gt",n,f.c(0)),f.cmp("lt",n,f.get(s,f.c(8)))),[s,n])
    p=f.call("dptr",s,n)
    s,n,p=f.req(f.both(f.cmp("eq",f.get(s,p,304),f.c(1)),f.cmp("eq",f.get(s,p,40),f.c(1))),[s,n,p])
    m=f.call("private_hold",s,f.get(s,p,272),f.c(64))
    s,n,p,m=f.req(f.cmp("ne",m,f.c(0)),[s,n,p,m])
    left=f.get(s,p,48);right=f.get(s,p,56);limit=f.get(s,f.c(8))
    good=f.both(f.cmp("gt",left,f.c(0)),f.cmp("lt",left,limit),
                f.cmp("gt",right,f.c(0)),f.cmp("lt",right,limit))
    s,n,p,m,left,right=f.req(good,[s,n,p,m,left,right])
    lp=f.call("dptr",s,left);rp=f.call("dptr",s,right)
    good=f.both(f.cmp("eq",f.get(s,m),f.c(MAGIC_ADD)),f.cmp("eq",f.get(s,m,8),f.c(1)),
                f.cmp("eq",f.get(s,m,16),n),f.cmp("eq",f.get(s,m,24),f.get(s,p,320)),
                f.cmp("eq",f.get(s,m,32),left),f.cmp("eq",f.get(s,m,40),f.get(s,lp,320)),
                f.cmp("eq",f.get(s,m,48),right),f.cmp("eq",f.get(s,m,56),f.get(s,rp,320)))
    f.ret(f.val("u64","select",good,m,f.c(0)));out.append(f.finish())

    f=F(PREFIX+"attach_add",["mutbuf","u64","u64","u64"]);s,n,left,right=f.args
    p=f.call("dptr",s,n)
    s,n,left,right,p=f.req(f.cmp("eq",f.get(s,p,272),f.c(0)),[s,n,left,right,p],"error9",[s])
    m=f.call("alloc",s,f.c(64));hold=f.get(s,f.c(80))
    good=f.both(f.cmp("ne",m,f.c(0)),f.cmp("eq",f.get(s,f.c(0)),f.c(0)))
    s,n,left,right,p,m,hold=f.req(good,[s,n,left,right,p,m,hold])
    lp=f.call("dptr",s,left);rp=f.call("dptr",s,right)
    for offset,value in ((0,f.c(MAGIC_ADD)),(8,f.c(1)),(16,n),(24,f.get(s,p,320)),
                         (32,left),(40,f.get(s,lp,320)),(48,right),(56,f.get(s,rp,320))):
        f.put(s,m,offset,value)
    f.put(s,p,272,hold)
    valid=f.call(PREFIX+"add_leaf",s,n)
    s,n=f.req(f.cmp("ne",valid,f.c(0)),[s,n],"error9",[s])
    f.ret(n);out.append(f.finish())

    f=F(PREFIX+"input_leaf",["mutbuf","u64"]);s,n=f.args
    leaf=f.call("tb221_chain_leaf",s,n,f.c(1))
    s,n,leaf=f.req(f.cmp("ne",leaf,f.c(0)),[s,n,leaf])
    good=f.call("cross217220_leaf_contract",s,leaf)
    s,leaf=f.req(f.cmp("eq",good,f.c(1)),[s,leaf])
    f.ret(leaf);out.append(f.finish())

    f=F(PREFIX+"seed_disjoint",["mutbuf","u64","u64"]);s,seed,leaf=f.args
    p=f.call("dptr",s,seed);lp=f.call("dptr",s,leaf)
    seed_storage=f.get(s,p,216)
    s,seed,leaf,lp,seed_storage=f.req(f.cmp("ne",seed_storage,f.get(s,lp,216)),[s,seed,leaf,lp,seed_storage])
    g=f.get(s,lp,384)
    f.br(f.cmp("eq",g,f.c(0)),"yes",[],"bound",[s,g,seed_storage])
    s,g,seed_storage=f.block("bound",["mutbuf","u64","u64"]);gp=f.call("dptr",s,g)
    f.ret(f.val("u64","select",f.cmp("ne",seed_storage,f.get(s,gp,216)),f.c(1),f.c(0)));out.append(f.finish())

    return out
