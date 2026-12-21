"""Generate a bounded no-grad state-copy entry; no compiler/native execution."""
import argparse
import hashlib
import json
import re
from pathlib import Path


class H:
    def __init__(self, name, args, entry="start"):
        self.name, self.i = name, 0
        self.lines = [f"fn {name}({args}) -> (u64) effects(read,write,trap) entry({entry})",
                      f"block {entry}({args})"]
    def emit(self, op, args=(), typ="u64", attrs=None):
        self.i += 1
        n = f"ls{self.i}"
        suffix = " " + json.dumps(attrs, separators=(",", ":")) if attrs else ""
        self.lines.append(f"  {n}:{typ} = {op}({','.join(args)}){suffix}")
        return n
    def c(self, n): return self.emit("const", attrs={"value":n})
    def call(self, fn, *args): return self.emit("call", args, attrs={"function":fn})
    def get(self, s, p, offset=0, owner=False):
        a = p if not offset else self.emit("int.add.wrap", (p, self.c(offset)))
        return self.call("so_uget" if owner else "getw", s, a)
    def cmp(self, op, a, b): return self.emit("compare."+op, (a,b), "bool")
    def both(self, *xs):
        x=xs[0]
        for y in xs[1:]: x=self.emit("bool.and", (x,y), "bool")
        return x
    def either(self,a,b): return self.emit("bool.or", (a,b), "bool")
    def branch(self, cond, yes, ya, no, na):
        self.lines.append(f"  branch {cond} {yes}({','.join(ya)}) {no}({','.join(na)})")
    def jump(self, label, *args): self.lines.append(f"  jump {label}({','.join(args)})")
    def block(self, label, args):
        self.lines.append(f"block {label}({','.join(n+':'+t for n,t in args)})")
        return [n for n,t in args]
    def ret(self, n): self.lines.append(f"  ret({n})")
    def finish(self): return ("\n".join(self.lines)+"\nend\n").encode()


def admit():
    h=H("loadstate_copy_admit_v1", "s:mutbuf,dst:u64,src:u64")
    # Caller has already resolved both complete live public handles.
    # Bound rank/dtype before legacy valid() can report its unrelated rank>4 status.
    s,d,t="s","dst","src"
    p=h.call("dptr",s,d);q=h.call("dptr",s,t);z=h.c(0);four=h.c(4);limit=h.c(256);one=h.c(1)
    r=h.get(s,p);sr=h.get(s,q);dt=h.get(s,p,576);st=h.get(s,q,576)
    dc=h.get(s,p,8);sc=h.get(s,q,8)
    float_dt=h.either(h.cmp("eq",dt,z),h.cmp("eq",dt,four))
    kind=h.get(s,p,40);view=h.get(s,p,408);flags=h.get(s,p,664);source_flags=h.get(s,q,664)
    req=h.get(s,p,32);sreq=h.get(s,q,32)
    domain=h.both(h.cmp("le",r,four),h.cmp("le",sr,four),float_dt,h.cmp("eq",dt,st),
                  h.cmp("le",dc,limit),h.cmp("le",sc,limit),h.cmp("eq",kind,z),
                  h.cmp("eq",view,z),h.cmp("eq",flags,z),h.cmp("ne",source_flags,h.c(5)),
                  h.cmp("le",req,one),h.cmp("le",sreq,one))
    h.branch(domain,"validate",[s,d,t,p,q,r,sr,dc,sc,dt],"unsupported",[s])
    s,d,t,p,q,r,sr,dc,sc,dt=h.block("validate",[("vls","mutbuf"),("vld","u64"),("vlt","u64"),("vlp","u64"),("vlq","u64"),("vlr","u64"),("vlsr","u64"),("vlc","u64"),("vlsc","u64"),("vldt","u64")])
    a=h.call("valid",s,d);b=h.call("valid",s,t);one=h.c(1)
    ok=h.both(h.cmp("eq",a,one),h.cmp("eq",b,one))
    h.branch(ok,"geometry",[s,d,t,p,q,r,sr,dc,sc,dt],"failed",[])
    s,d,t,p,q,r,sr,dc,sc,dt=h.block("geometry",[("gs","mutbuf"),("gd","u64"),("gt","u64"),("gp","u64"),("gq","u64"),("gr","u64"),("gsr","u64"),("gc","u64"),("gsc","u64"),("gdt","u64")])
    one=h.c(1);zero=h.c(0)
    dg=h.call("rankn_views_geometry_valid",s,d);sg=h.call("rankn_views_geometry_valid",s,t)
    contig=h.call("is_contiguous",s,d);sv=h.call("version_can_bump",s,t,zero)
    legal=h.both(h.cmp("eq",dg,one),h.cmp("eq",sg,one),h.cmp("eq",contig,one),h.cmp("eq",sv,one))
    h.branch(legal,"shape_header",[s,p,q,r,sr,dc,sc,dt],"unsupported",[s])
    s,p,q,r,sr,dc,sc,dt=h.block("shape_header",[("hs","mutbuf"),("hp","u64"),("hq","u64"),("hr","u64"),("hsr","u64"),("hc","u64"),("hsc","u64"),("hdt","u64")])
    same=h.both(h.cmp("eq",r,sr),h.cmp("eq",dc,sc))
    h.branch(same,"alias",[s,p,q,r,dt],"shape_error",[s])
    s,p,q,r,dt=h.block("alias",[("as","mutbuf"),("ap","u64"),("aq","u64"),("ar","u64"),("adt","u64")])
    ds=h.get(s,p,216);ss=h.get(s,q,216);same_store=h.cmp("eq",ds,ss)
    dp=h.get(s,p,16);sp=h.get(s,q,16);same_ptr=h.cmp("eq",dp,sp)
    distinct=h.cmp("ne",ds,ss);alias_ok=h.either(distinct,same_ptr)
    zero=h.c(0);width=h.emit("select",(h.cmp("eq",dt,zero),h.c(4),h.c(8)))
    h.branch(alias_ok,"axis",[s,p,q,r,zero,width,same_store],"unsupported",[s])
    s,p,q,r,i,w,alias=h.block("axis",[("xs","mutbuf"),("xp","u64"),("xq","u64"),("xr","u64"),("xi","u64"),("xw","u64"),("xa","bool")])
    h.branch(h.cmp("lt",i,r),"dimension",[s,p,q,r,i,w,alias],"success",[w])
    s,p,q,r,i,w,alias=h.block("dimension",[("ys","mutbuf"),("yp","u64"),("yq","u64"),("yr","u64"),("yi","u64"),("yw","u64"),("ya","bool")])
    rel=h.emit("int.mul.wrap",(i,h.c(8)));pa=h.emit("int.add.wrap",(p,rel));qa=h.emit("int.add.wrap",(q,rel))
    a=h.get(s,pa,96);b=h.get(s,qa,96)
    h.branch(h.cmp("eq",a,b),"stride",[s,p,q,r,i,w,alias,pa,qa],"shape_error",[s])
    s,p,q,r,i,w,alias,pa,qa=h.block("stride",[("ts","mutbuf"),("tp","u64"),("tq","u64"),("tr","u64"),("ti","u64"),("tw","u64"),("ta","bool"),("tpa","u64"),("tqa","u64")])
    a=h.get(s,pa,128);b=h.get(s,qa,128);same=h.cmp("eq",a,b)
    notalias=h.emit("bool.not",(alias,),"bool");ok=h.either(notalias,same)
    ni=h.emit("int.add.wrap",(i,h.c(1)))
    h.branch(ok,"axis",[s,p,q,r,ni,w,alias],"unsupported",[s])
    w,=h.block("success",[("result_width","u64")]);h.ret(w)
    s,=h.block("shape_error",[("shape_s","mutbuf")]);h.ret(h.call("terror",s,h.c(2)))
    s,=h.block("unsupported",[("bad_s","mutbuf")]);h.ret(h.call("terror",s,h.c(5)))
    h.block("failed",[]);h.ret(h.c(0))
    return h.finish()


def apply():
    h=H("loadstate_copy_v1","s:mutbuf,dst:u64,src:u64")
    w=h.call("loadstate_copy_admit_v1","s","dst","src");zero=h.c(0)
    h.branch(h.cmp("ne",w,zero),"version",["s","dst","src",w],"failed",[])
    s,d,t,w=h.block("version",[("vs","mutbuf"),("vd","u64"),("vt","u64"),("vw","u64")])
    ok=h.call("version_can_bump",s,d,h.c(1));p=h.call("dptr",s,d);count=h.get(s,p,8);zero=h.c(0)
    h.branch(h.cmp("ne",ok,zero),"preflight",[s,d,t,w,count,zero],"failed",[])
    s,d,t,w,n,i=h.block("preflight",[("ps","mutbuf"),("pd","u64"),("pt","u64"),("pw","u64"),("pn","u64"),("pi","u64")])
    h.branch(h.cmp("lt",i,n),"addresses",[s,d,t,w,n,i],"write_begin",[s,d,t,w,n])
    s,d,t,w,n,i=h.block("addresses",[("as","mutbuf"),("ad","u64"),("at","u64"),("aw","u64"),("an","u64"),("ai","u64")])
    h.call("u1524_rankn_fill_address",s,d,i);h.call("u1524_rankn_fill_address",s,t,i)
    zero=h.c(0);status=h.call("getw",s,zero);next_i=h.emit("int.add.wrap",(i,h.c(1)))
    h.branch(h.cmp("eq",status,zero),"preflight",[s,d,t,w,n,next_i],"failed",[])
    s,d,t,w,n=h.block("write_begin",[("bs","mutbuf"),("bd","u64"),("bt","u64"),("bw","u64"),("bn","u64")])
    h.jump("write_loop",s,d,t,w,n,h.c(0))
    s,d,t,w,n,i=h.block("write_loop",[("ws","mutbuf"),("wd","u64"),("wt","u64"),("ww","u64"),("wn","u64"),("wi","u64")])
    h.branch(h.cmp("lt",i,n),"write_element",[s,d,t,w,n,i],"commit",[s,d])
    s,d,t,w,n,i=h.block("write_element",[("es","mutbuf"),("ed","u64"),("et","u64"),("ew","u64"),("en","u64"),("ei","u64")])
    # Geometry/addresses were checked in full before the first store. Data
    # writes cannot change descriptor geometry, and overlap is exact-or-none.
    da=h.call("taddr",s,d,i);sa=h.call("taddr",s,t,i);word=h.call("typed_load",s,sa,w)
    h.call("typed_store",s,da,w,word);ni=h.emit("int.add.wrap",(i,h.c(1)))
    h.jump("write_loop",s,d,t,w,n,ni)
    s,d=h.block("commit",[("cs","mutbuf"),("cd","u64")]);h.ret(h.call("bump_version",s,d))
    h.block("failed",[]);h.ret(h.c(0))
    return h.finish()


def command():
    h=H("loadstate_copy_command_v1","r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64")
    op=h.call("getr","r","rec");h.branch(h.cmp("eq",op,h.c(3)),"kind",["r","o","s","rec","at"],"absent",[])
    r,o,s,rec,at=h.block("kind",[("kr","readbuf"),("ko","mutbuf"),("ks","mutbuf"),("kc","u64"),("ka","u64")])
    kind=h.call("getr",r,h.emit("int.add.wrap",(rec,h.c(8))))
    h.branch(h.cmp("eq",kind,h.c(60126)),"reserved",[r,o,s,rec,at],"absent",[])
    r,o,s,rec,at=h.block("reserved",[("rr","readbuf"),("ro","mutbuf"),("rs","mutbuf"),("rc","u64"),("ra","u64")])
    value=h.c(0)
    for off in [32,40,48,56]:
        word=h.call("getr",r,h.emit("int.add.wrap",(rec,h.c(off))));value=h.emit("bit.or",(value,word))
    h.branch(h.cmp("eq",value,h.c(0)),"destination",[r,o,s,rec,at],"format_error",[o,s,at])
    r,o,s,rec,at=h.block("destination",[("dr","readbuf"),("do","mutbuf"),("ds","mutbuf"),("dc","u64"),("da","u64")])
    handle=h.call("getr",r,h.emit("int.add.wrap",(rec,h.c(16))))
    dst=h.call("rankn_previous_public_node",s,handle);z=h.c(0)
    h.branch(h.cmp("ne",dst,z),"source",[r,o,s,rec,at,dst],"reply",[o,s,at,z])
    r,o,s,rec,at,d=h.block("source",[("sr","readbuf"),("so","mutbuf"),("ss","mutbuf"),("sc","u64"),("sa","u64"),("sd","u64")])
    handle=h.call("getr",r,h.emit("int.add.wrap",(rec,h.c(24))))
    src=h.call("rankn_previous_public_node",s,handle);z=h.c(0)
    h.branch(h.cmp("ne",src,z),"copy",[o,s,at,d,src],"reply",[o,s,at,z])
    o,s,at,d,t=h.block("copy",[("co","mutbuf"),("cs","mutbuf"),("ca","u64"),("cd","u64"),("ct","u64")])
    ok=h.call("loadstate_copy_v1",s,d,t);z=h.c(0)
    h.branch(h.cmp("ne",ok,z),"handle",[o,s,at,d],"reply",[o,s,at,z])
    o,s,at,d=h.block("handle",[("ho","mutbuf"),("hs","mutbuf"),("ha","u64"),("hd","u64")])
    p=h.call("dptr",s,d);value=h.get(s,p,192);h.jump("reply",o,s,at,value)
    o,s,at=h.block("format_error",[("fo","mutbuf"),("fs","mutbuf"),("fa","u64")])
    err=h.call("terror",s,h.c(7));h.jump("reply",o,s,at,err)
    o,s,at,value=h.block("reply",[("po","mutbuf"),("ps","mutbuf"),("pa","u64"),("pv","u64")])
    h.ret(h.call("native_softmin_protocol_reply",s,o,at,h.c(3),value,h.c(0)))
    h.block("absent",[]);h.ret(h.c(0))
    return h.finish()


def main():
    a=argparse.ArgumentParser();a.add_argument('--basis',type=Path,required=True);a.add_argument('--output',type=Path,required=True);args=a.parse_args()
    out=args.output;out.mkdir(parents=True,exist_ok=False)
    runtime=(args.basis/'tools/current_runtime/source/runtime.hepta').read_bytes()
    assert hashlib.sha256(runtime).hexdigest()=='6120f4f22f1cf22a50db53d165390e4193597d3645408caf6bfcdf6dc7672066'
    matches=list(re.finditer(rb'^fn ([A-Za-z0-9_]+)\(',runtime,re.M))
    bodies={m[1].decode():runtime[m.start():matches[i+1].start() if i+1<len(matches) else len(runtime)] for i,m in enumerate(matches)}
    original=bodies['command'];assert original.startswith(b'fn command(cpc_r:readbuf,')
    before_header,old_blocks=original.split(b'\n',1)
    prefix='''fn command(lsr:readbuf,lso:mutbuf,lss:mutbuf,lsrec:u64,lsat:u64,lsfloor:u64) -> (u64) effects(read,write,trap) entry(loadstate_command)
block loadstate_command(lsr:readbuf,lso:mutbuf,lss:mutbuf,lsrec:u64,lsat:u64,lsfloor:u64)
  loadstate_reply:u64 = call(lsr,lso,lss,lsrec,lsat) {"function":"loadstate_copy_command_v1"}
  loadstate_zero:u64 = const() {"value":0}
  loadstate_selected:bool = compare.ne(loadstate_reply,loadstate_zero)
  branch loadstate_selected loadstate_return(loadstate_reply) component_command(lsr,lso,lss,lsrec,lsat,lsfloor)
block loadstate_return(lsresult:u64)
  ret(lsresult)
'''.encode()
    guard=bodies['complex_command_refusal_v1'];assert guard.startswith(b'fn complex_command_refusal_v1(cpr_r:readbuf,')
    guard_after='fn complex_command_refusal_v1(lcr:readbuf,lco:mutbuf,lcs:mutbuf,lcc:u64,lca:u64) -> (u64) effects(read,write,trap) entry(loadstate_refusal_opcode)\nblock loadstate_refusal_opcode(lcr:readbuf,lco:mutbuf,lcs:mutbuf,lcc:u64,lca:u64)\n  lc_opcode:u64 = call(lcr,lcc) {"function":"getr"}\n  lc_three:u64 = const() {"value":3}\n  lc_unary:bool = compare.eq(lc_opcode,lc_three)\n  branch lc_unary loadstate_refusal_kind(lcr,lco,lcs,lcc,lca) component_opcode(lcr,lco,lcs,lcc,lca)\nblock loadstate_refusal_kind(lkr:readbuf,lko:mutbuf,lks:mutbuf,lkc:u64,lka:u64)\n  lc_eight:u64 = const() {"value":8}\n  lc_kind_at:u64 = int.add.wrap(lkc,lc_eight)\n  lc_kind:u64 = call(lkr,lc_kind_at) {"function":"getr"}\n  lc_expected:u64 = const() {"value":60126}\n  lc_selected:bool = compare.eq(lc_kind,lc_expected)\n  branch lc_selected loadstate_refusal_allow() component_opcode(lkr,lko,lks,lkc,lka)\nblock loadstate_refusal_allow()\n  lc_allow:u64 = const() {"value":0}\n  ret(lc_allow)\n'.encode()+guard.split(b'\n',1)[1]
    additions={'loadstate_copy_admit_v1':admit(),'loadstate_copy_v1':apply(),'loadstate_copy_command_v1':command()}
    assert all(n not in bodies for n in additions)
    assert b'"value":60126}' not in runtime
    request={'schema':'heptatorch.loadstate-copy.source-request.v1','basis_source_sha256':hashlib.sha256(runtime).hexdigest(),
             'basis_manifest_sha256':hashlib.sha256((args.basis/'tools/current_runtime/source/manifest.json').read_bytes()).hexdigest(),
             'changed':{'command':{'before':original.decode(),'after':(prefix+old_blocks).decode()},'complex_command_refusal_v1':{'before':guard.decode(),'after':guard_after.decode()}},
             'added':{n:{'unit':'scan3920v1_27','body':b.decode()} for n,b in additions.items()},
             'abi':{'opcode':3,'kind':60126,'fields':['opcode','kind','destination','source',0,0,0,0]},
             'compiler_executed':False,'native_executed':False,'default_changed':False}
    for kind,items in [('before',{'command':original,'complex_command_refusal_v1':guard}),('after',{'command':prefix+old_blocks,'complex_command_refusal_v1':guard_after}),('added',additions)]:
        (out/kind).mkdir()
        for n,b in items.items(): (out/kind/(n+'.hepta')).write_bytes(b)
    (out/'request.json').write_text(json.dumps(request,sort_keys=True,indent=2)+'\n')
    print(json.dumps({'status':'GENERATED_SOURCE_ONLY','changed':list(request['changed']),'added':list(additions),'abi':request['abi']}))


if __name__=='__main__': main()
