#!/usr/bin/env python3
"""Emit native F64 rank0..4 unary graphs and first-order chain backward.

Only source composition is Python. Tensor arithmetic, graph ownership, Saved
Version checks, gradient allocation/accumulation and reclamation run in HIA.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

PARENT_SHA256 = "76a718ad65646b20dc175be2cc4d06cfb8ad72046e9493123446ccb61499e211"
PARENT_BYTES = 7754152
PARENT_FUNCTIONS = 2449
PREFIX = "f64ad_"
WRAPPED = ("typed_descriptor", "leaf_requires_grad", "unary", "backward_execute",
           "gradient_assign", "scalar_previous_dtype_audit", "f64_dtype_audit",
           "scalar_previous_typed_from_wire", "tensor_row_release")

def need(condition, message):
    if not condition:
        raise ValueError(message)


def identity(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def args(*names):
    return [(name, "mutbuf" if name in ("s", "o") else "readbuf" if name == "r" else "u64")
            for name in names]


class Function:
    def __init__(self, suffix, arguments):
        self.name = PREFIX + suffix
        self.arguments = arguments
        self.lines, self.labels, self.edges = [], {}, []
        self.count = 0
        self.start = self.block("start", arguments)

    def block(self, label, arguments):
        need(label not in self.labels, "unique native block " + self.name + ":" + label)
        values = [label + "_" + name for name, _ in arguments]
        need(len(values) <= 16 and len(values) == len(set(values)), "bounded distinct block arguments")
        self.labels[label] = len(values)
        self.lines.append("block " + label + "(" + ",".join(
            value + ":" + kind for value, (_, kind) in zip(values, arguments)) + ")")
        return values

    def emit(self, kind, op, *values, attrs=None):
        self.count += 1
        value = "v" + str(self.count)
        line = "  " + value + ":" + kind + " = " + op + "(" + ",".join(values) + ")"
        if attrs is not None:
            line += " " + json.dumps(attrs, separators=(",", ":"))
        self.lines.append(line)
        return value

    def const(self, value):
        return self.emit("u64", "const", attrs={"value": value})

    def call(self, name, *values):
        return self.emit("u64", "call", *values, attrs={"function": name})

    def own(self, name, *values):
        return self.call(PREFIX + name, *values)

    def op(self, name, *values):
        return self.emit("bool" if name.startswith(("compare.", "bool.")) else "u64", name, *values)

    def choose(self, condition, yes, no):
        return self.emit("u64", "select", condition, yes, no)

    def at(self, pointer, field):
        return pointer if field == 0 else self.op("int.add.wrap", pointer, self.const(field))

    def load(self, state, pointer, field=0):
        return self.call("getw", state, self.at(pointer, field))

    def put(self, state, pointer, field, value):
        return self.call("putw", state, self.at(pointer, field), value)

    def jump(self, label, values=()):
        self.edges.append((label, len(values)))
        self.lines.append("  jump " + label + "(" + ",".join(values) + ")")

    def branch(self, condition, left, lv, right, rv):
        self.edges.extend(((left, len(lv)), (right, len(rv))))
        self.lines.append("  branch " + condition + " " + left + "(" + ",".join(lv)
                          + ") " + right + "(" + ",".join(rv) + ")")

    def ret(self, value):
        self.lines.append("  ret(" + value + ")")

    def done(self):
        for label, count in self.edges:
            need(self.labels.get(label) == count, (self.name, label, count, self.labels.get(label)))
        signature = ",".join(name + ":" + kind
                             for name, (_, kind) in zip(self.start, self.arguments))
        return "fn " + self.name + "(" + signature + ") -> (u64) effects(read,write,trap) entry(start)\n" + \
               "\n".join(self.lines) + "\nend\n"


def result(function, label, value):
    function.block(label, [])
    function.ret(function.const(value))


def error(function, label="bad", status=7):
    state, = function.block(label, args("s"))
    function.ret(function.call("terror", state, function.const(status)))


def generate(parent):
    raw = parent if isinstance(parent, bytes) else parent.encode()
    need(identity(raw) == dict(bytes=PARENT_BYTES, sha256=PARENT_SHA256), "exact complete2449 parent")
    text = raw.decode()
    matches = list(re.finditer(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", text, re.M))
    originals = {m[1]: m[0] for m in matches}
    need(len(matches) == len(originals) == PARENT_FUNCTIONS and PREFIX not in text,
         "all complete parent functions and fresh namespace")
    emitted, derivations = [], []

    def add(f):
        emitted.append(f.done())

    def clone(name, suffix, edits=()):
        old = originals[name]
        changes = [("fn " + name + "(", "fn " + PREFIX + suffix + "(")] + list(edits)
        current, log = old, []
        for before, after in changes:
            count = current.count(before)
            need(count > 0 and before != after and after not in current, "unambiguous native edit: " + name)
            current = current.replace(before, after)
            log.append(dict(before=before, after=after, occurrences=count))
        restored = current
        for edit in reversed(log):
            need(restored.count(edit["after"]) == edit["occurrences"], "whole native inverse occurrence")
            restored = restored.replace(edit["after"], edit["before"])
        need(restored == old, "whole original native inverse: " + name)
        emitted.append(current)
        derivations.append(dict(original_name=name, emitted_name=PREFIX + suffix, edits=log,
            original=identity(old), emitted=identity(current), complete_original_inverse=True))

    # The forward calculation is complete and unchanged except its local AD guard.
    clone("trans64_2448_tensor", "compute", [
        ('  grad_ok:bool = compare.eq(grad,zero)',
         '  ad_limit:u64 = const() {"value":1}\n  grad_ok:bool = compare.le(grad,ad_limit)')])
    clone("gradient_assign", "assign", [
        ('  v62:u64 = const() {"value":0}', '  v62:u64 = const() {"value":4}')])
    # Preserve the complete old history and reference census. A separately
    # validated F64 state passes the former blanket no-F64-gradient check.
    old = 'block b17(v95:mutbuf,v96:u64,v97:u64,v98:u64)\n'
    new = (old + '  f64ad_admitted:u64 = call(v95,v97) {"function":"f64ad_node_valid"}\n'
        '  f64ad_one:u64 = const() {"value":1}\n'
        '  f64ad_ok:bool = compare.eq(f64ad_admitted,f64ad_one)\n'
        '  f64ad_zero:u64 = const() {"value":0}\n'
        '  f64ad_clean:bool = compare.eq(f64ad_zero,f64ad_one)\n'
        '  branch f64ad_ok b18(v95,v96,v97,v98,f64ad_clean) f64ad_legacy(v95,v96,v97,v98)\n'
        'block f64ad_legacy(f64ad_s:mutbuf,f64ad_result:u64,f64ad_index:u64,f64ad_node:u64)\n')
    body = originals["ua2019_scalar_previous_dtype_audit"]
    start = body.index(old); end = body.index('block strict_leaf(', start)
    segment = body[start:end]; tail = segment[len(old):]
    for before, after in [('v95','f64ad_s'),('v96','f64ad_result'),('v97','f64ad_index'),('v98','f64ad_node')]:
        tail = re.sub(r'\b'+before+r'\b', after, tail)
    clone("ua2019_scalar_previous_dtype_audit", "global_dtype_audit", [(segment, new + tail)])

    f = Function("geometry", args("s", "node")); s, node = f.start
    ok = f.call("typed_autograd217_gradient_structure", s, node)
    f.branch(f.op("compare.eq", ok, f.const(1)), "inline", [s,node], "no", [])
    s,node = f.block("inline", args("s","node")); p = f.call("dptr",s,node)
    rank = f.load(s,p); dtype = f.load(s,p,576)
    flags = [f.op("compare.le",rank,f.const(4)), f.op("compare.eq",dtype,f.const(4)),
        f.op("compare.eq",f.load(s,p,64),node), f.op("compare.gt",f.load(s,p,320),f.const(0)),
        f.op("compare.le",f.load(s,p,32),f.const(1)),
        f.op("compare.ne",f.call("so_version_live",s,f.load(s,p,224)),f.const(0))]
    ok=flags[0]
    for flag in flags[1:]:ok=f.op("bool.and",ok,flag)
    f.ret(f.choose(ok,f.const(1),f.const(0)));result(f,"no",0);add(f)

    f = Function("saved_valid", args("s","token","node"));s,token,node=f.start
    row=f.call("so_saved_live",s,token)
    f.branch(f.op("compare.ne",row,f.const(0)),"join",[s,row,node],"no",[])
    s,row,node=f.block("join",args("s","row","node"));p=f.call("dptr",s,node)
    storage=f.load(s,p,216);version=f.load(s,p,224);offset=f.load(s,p,232)
    sr=f.call("so_storage_live",s,storage)
    f.branch(f.op("compare.ne",sr,f.const(0)),"extent",[s,row,storage,version,offset,sr],"no",[])
    s,row,storage,version,offset,sr=f.block("extent",args("s","row","storage","version","offset","sr"))
    length=f.call("so_uget",s,f.at(sr,24))
    remaining=f.choose(f.op("compare.le",offset,length),f.op("int.sub.wrap",length,offset),f.const(0))
    checks=[f.op("compare.eq",f.call("so_uget",s,f.at(row,16)),storage),
        f.op("compare.eq",f.call("so_uget",s,f.at(row,24)),version),
        f.op("compare.eq",f.call("so_uget",s,f.at(row,40)),offset),
        f.op("compare.eq",f.call("so_uget",s,f.at(row,48)),remaining),
        f.op("compare.eq",f.call("so_uget",s,f.at(row,56)),f.const(0)),
        f.op("compare.ne",f.call("so_version_live",s,version),f.const(0))]
    ok=checks[0]
    for flag in checks[1:]:ok=f.op("bool.and",ok,flag)
    f.ret(f.choose(ok,f.const(1),f.const(0)));result(f,"no",0);add(f)

    f=Function("binding_valid",args("s","node"));s,node=f.start;p=f.call("dptr",s,node)
    grad=f.load(s,p,384);inc=f.load(s,p,392);flag=f.load(s,p,360)
    f.branch(f.op("compare.eq",grad,f.const(0)),"absent",[inc,flag],"present",[s,node,grad,inc,flag])
    inc,flag=f.block("absent",args("inc","flag"));words=f.op("bit.or",inc,flag)
    f.ret(f.choose(f.op("compare.eq",words,f.const(0)),f.const(1),f.const(0)))
    s,node,grad,inc,flag=f.block("present",args("s","node","grad","inc","flag"))
    gp=f.call("private_tensor",s,grad,inc)
    ok=f.op("bool.and",f.op("compare.ne",gp,f.const(0)),f.op("compare.eq",flag,f.const(1)))
    ok=f.op("bool.and",ok,f.op("compare.ne",node,grad))
    f.branch(ok,"shape",[s,node,grad,gp],"no",[])
    s,node,grad,gp=f.block("shape",args("s","node","grad","gp"))
    ok=f.op("bool.and",f.op("compare.eq",f.call("gradient_shape_matches",s,node,grad),f.const(1)),
        f.op("compare.gt",f.load(s,gp,400),f.const(0)))
    f.ret(f.choose(ok,f.const(1),f.const(0)));result(f,"no",0);add(f)

    f=Function("node_valid",args("s","node"));s,node=f.start
    ok=f.own("geometry",s,node)
    f.branch(f.op("compare.eq",ok,f.const(1)),"fields",[s,node],"no",[])
    s,node=f.block("fields",args("s","node"));p=f.call("dptr",s,node)
    forbidden=(24,160,168,176,184,248,256,264,272,288,344,352,368,376,408,
               *range(416,576,8),584,592,600,608,616,624,632,640,648,656,664)
    combined=f.const(0)
    for field in forbidden:combined=f.op("bit.or",combined,f.load(s,p,field))
    clean=f.op("compare.eq",combined,f.const(0))
    clean=f.op("bool.and",clean,f.op("compare.le",f.load(s,p,328),f.const(1)))
    clean=f.op("bool.and",clean,f.op("compare.le",f.load(s,p,312),f.load(s,p,208)))
    f.branch(clean,"binding",[s,node,p],"no",[])
    s,node,p=f.block("binding",args("s","node","p"));ok=f.own("binding_valid",s,node)
    f.branch(f.op("compare.eq",ok,f.const(1)),"kind",[s,node,p],"no",[])
    s,node,p=f.block("kind",args("s","node","p"));op=f.load(s,p,40)
    f.branch(f.op("compare.eq",op,f.const(0)),"leaf",[s,p],"unary",[s,node,p,op])
    s,p=f.block("leaf",args("s","p"));combined=f.const(0)
    for field in (48,56,72,80,280,296,328):combined=f.op("bit.or",combined,f.load(s,p,field))
    f.ret(f.choose(f.op("compare.eq",combined,f.const(0)),f.const(1),f.const(0)))
    s,node,p,op=f.block("unary",args("s","node","p","op"));parent=f.load(s,p,48)
    conditions=[f.op("compare.ge",op,f.const(12)),f.op("compare.le",op,f.const(15)),
        f.op("compare.eq",f.load(s,p,32),f.const(1)),f.op("compare.eq",f.load(s,p,56),f.const(0)),
        f.op("compare.eq",f.load(s,p,72),f.const(1)),f.op("compare.eq",f.load(s,p,80),f.const(0)),
        f.op("compare.eq",f.load(s,p,88),f.const(0)),f.op("compare.gt",parent,f.const(0)),
        f.op("compare.lt",parent,node)]
    ok=conditions[0]
    for check in conditions[1:]:ok=f.op("bool.and",ok,check)
    f.branch(ok,"parent",[s,node,p,op,parent],"no",[])
    s,node,p,op,parent=f.block("parent",args("s","node","p","op","parent"))
    ok=f.op("bool.and",f.op("compare.eq",f.own("geometry",s,parent),f.const(1)),
        f.op("compare.eq",f.call("gradient_shape_matches",s,node,parent),f.const(1)))
    f.branch(ok,"saved",[s,node,p,op,parent],"no",[])
    s,node,p,op,parent=f.block("saved",args("s","node","p","op","parent"))
    si=f.load(s,p,280);so=f.load(s,p,296);freed=f.load(s,p,328)
    f.branch(f.op("compare.eq",freed,f.const(1)),"freed",[si,so],"live",[s,node,op,parent,si,so])
    si,so=f.block("freed",args("si","so"));both=f.op("bit.or",si,so)
    f.ret(f.choose(f.op("compare.eq",both,f.const(0)),f.const(1),f.const(0)))
    s,node,op,parent,si,so=f.block("live",args("s","node","op","parent","si","so"))
    log=f.op("compare.eq",op,f.const(13));token=f.choose(log,si,so);other=f.choose(log,so,si);savednode=f.choose(log,parent,node)
    f.branch(f.op("compare.eq",other,f.const(0)),"check_saved",[s,token,savednode],"no",[])
    s,token,savednode=f.block("check_saved",args("s","token","savednode"));f.ret(f.own("saved_valid",s,token,savednode))
    result(f,"no",0);add(f)

    f=Function("audit_node",args("s","node"));s,node=f.start
    valid=f.own("node_valid",s,node)
    f.branch(f.op("compare.eq",valid,f.const(1)),"yes",[],"legacy",[s,node])
    s,node=f.block("legacy",args("s","node"));f.ret(f.call("u1524_rankn_leaf_descriptor_valid",s,node))
    result(f,"yes",1);add(f)

    # Scratch gradients have their own Tensor, Storage and Version. Preserve a
    # dense target layout; use a contiguous gradient for a non-dense target.
    f=Function("empty_like",args("s","node"));s,node=f.start;p=f.call("dptr",s,node)
    y=f.call("typed_descriptor",s,f.load(s,p),f.at(p,96),f.const(0),f.const(1),f.const(4))
    f.branch(f.op("compare.ne",y,f.const(0)),"layout",[s,node,y],"zero",[])
    s,node,y=f.block("layout",args("s","node","y"));dense=f.call("is_dense",s,node)
    f.branch(f.op("compare.ne",dense,f.const(0)),"dense",[s,node,y],"done",[y])
    s,node,y=f.block("dense",args("s","node","y"));ready=f.call("integer_pointwise_layout",s,y,node,node)
    f.branch(f.op("compare.ne",ready,f.const(0)),"done",[y],"zero",[])
    y,=f.block("done",args("y"));f.ret(y);result(f,"zero",0);add(f)

    f=Function("seed",args("s","target","seed"));s,target,seed=f.start
    y=f.own("empty_like",s,target)
    f.branch(f.op("compare.ne",y,f.const(0)),"begin",[s,target,seed,y],"zero",[])
    s,target,seed,y=f.block("begin",args("s","target","seed","y"));p=f.call("dptr",s,target);count=f.load(s,p,8)
    f.jump("loop",[s,seed,y,count,f.const(0)])
    s,seed,y,count,i=f.block("loop",args("s","seed","y","count","i"))
    f.branch(f.op("compare.lt",i,count),"element",[s,seed,y,count,i],"done",[y])
    s,seed,y,count,i=f.block("element",args("s","seed","y","count","i"))
    f.branch(f.op("compare.eq",seed,f.const(0)),"one",[s,seed,y,count,i],"read",[s,seed,y,count,i])
    s,seed,y,count,i=f.block("one",args("s","seed","y","count","i"));f.jump("store",[s,seed,y,count,i,f.const(4607182418800017408)])
    s,seed,y,count,i=f.block("read",args("s","seed","y","count","i"));value=f.call("tget",s,seed,i);f.jump("store",[s,seed,y,count,i,value])
    s,seed,y,count,i,value=f.block("store",args("s","seed","y","count","i","value"))
    address=f.call("taddr",s,y,i);f.call("typed_store",s,address,f.const(8),value)
    f.jump("loop",[s,seed,y,count,f.op("int.add.wrap",i,f.const(1))])
    y,=f.block("done",args("y"));f.ret(y);result(f,"zero",0);add(f)

    # Order follows the actual pinned CPU derivative implementation:
    # exp g*y; log g/x; sigmoid (g*(1-y))*y; tanh g*(1-y*y).
    f=Function("vjp_word",args("operation","gradient","value"));op,g,v=f.start
    f.branch(f.op("compare.eq",op,f.const(12)),"exp",[g,v],"other",[op,g,v])
    g,v=f.block("exp",args("gradient","value"));f.ret(f.call("half_mul_f64",g,v,f.const(0)))
    op,g,v=f.block("other",args("operation","gradient","value"))
    f.branch(f.op("compare.eq",op,f.const(13)),"log",[g,v],"bounded",[op,g,v])
    g,v=f.block("log",args("gradient","value"));f.ret(f.call("half_div_f64",g,v))
    op,g,v=f.block("bounded",args("operation","gradient","value"))
    f.branch(f.op("compare.eq",op,f.const(14)),"sigmoid",[g,v],"tanh",[g,v])
    g,v=f.block("sigmoid",args("gradient","value"));one=f.const(4607182418800017408)
    complement=f.call("half_addsub_f64",one,v,f.const(2),f.const(0))
    first=f.call("half_mul_f64",g,complement,f.const(0));f.ret(f.call("half_mul_f64",first,v,f.const(0)))
    g,v=f.block("tanh",args("gradient","value"));square=f.call("half_mul_f64",v,v,f.const(0))
    complement=f.call("half_addsub_f64",f.const(4607182418800017408),square,f.const(2),f.const(0))
    f.ret(f.call("half_mul_f64",g,complement,f.const(0)));add(f)

    f=Function("step",args("s","node","gradient"));s,node,g=f.start;p=f.call("dptr",s,node)
    parent=f.load(s,p,48);op=f.load(s,p,40);source=f.choose(f.op("compare.eq",op,f.const(13)),parent,node)
    y=f.own("empty_like",s,parent)
    f.branch(f.op("compare.ne",y,f.const(0)),"begin",[s,g,source,y,op,p],"zero",[])
    s,g,source,y,op,p=f.block("begin",args("s","gradient","source","y","operation","p"));count=f.load(s,p,8)
    f.jump("loop",[s,g,source,y,op,count,f.const(0)])
    s,g,source,y,op,count,i=f.block("loop",args("s","gradient","source","y","operation","count","i"))
    f.branch(f.op("compare.lt",i,count),"element",[s,g,source,y,op,count,i],"done",[y])
    s,g,source,y,op,count,i=f.block("element",args("s","gradient","source","y","operation","count","i"))
    incoming=f.call("tget",s,g,i);value=f.call("tget",s,source,i);resultword=f.own("vjp_word",op,incoming,value)
    address=f.call("taddr",s,y,i);f.call("typed_store",s,address,f.const(8),resultword)
    f.jump("loop",[s,g,source,y,op,count,f.op("int.add.wrap",i,f.const(1))])
    y,=f.block("done",args("y"));f.ret(y);result(f,"zero",0);add(f)

    # A retained non-leaf gradient uses out-of-place addition. Published
    # previous gradient objects remain byte-identical with their own Version.
    f=Function("retained_sum",args("s","node","left","right"));s,node,left,right=f.start
    y=f.own("empty_like",s,node)
    f.branch(f.op("compare.ne",y,f.const(0)),"begin",[s,node,left,right,y],"zero",[])
    s,node,left,right,y=f.block("begin",args("s","node","left","right","y"));p=f.call("dptr",s,node)
    f.jump("loop",[s,left,right,y,f.load(s,p,8),f.const(0)])
    s,left,right,y,count,i=f.block("loop",args("s","left","right","y","count","i"))
    f.branch(f.op("compare.lt",i,count),"element",[s,left,right,y,count,i],"done",[y])
    s,left,right,y,count,i=f.block("element",args("s","left","right","y","count","i"))
    a=f.call("tget",s,left,i);b=f.call("tget",s,right,i)
    value=f.call("half_addsub_f64",a,b,f.const(1),f.const(0))
    address=f.call("taddr",s,y,i);f.call("typed_store",s,address,f.const(8),value)
    f.jump("loop",[s,left,right,y,count,f.op("int.add.wrap",i,f.const(1))])
    y,=f.block("done",args("y"));f.ret(y);result(f,"zero",0);add(f)

    f=Function("accumulate",args("s","node","contribution"));s,node,c=f.start
    grad=f.call("gradient_binding",s,node)
    f.branch(f.op("compare.eq",grad,f.const(0)),"first",[s,node,c],"existing",[s,node,c,grad])
    s,node,c=f.block("first",args("s","node","contribution"));f.ret(f.own("assign",s,node,c))
    s,node,c,grad=f.block("existing",args("s","node","contribution","gradient"));p=f.call("dptr",s,node)
    f.branch(f.op("compare.eq",f.load(s,p,40),f.const(0)),"leaf",[s,node,c,grad],"retained",[s,node,c,grad])
    s,node,c,grad=f.block("retained",args("s","node","contribution","gradient"))
    y=f.own("retained_sum",s,node,grad,c)
    f.branch(f.op("compare.ne",y,f.const(0)),"replace",[s,node,y],"zero",[])
    s,node,y=f.block("replace",args("s","node","y"));f.ret(f.own("assign",s,node,y))
    s,node,c,grad=f.block("leaf",args("s","node","contribution","gradient"))
    same=f.call("gradient_shape_matches",s,node,grad);ready=f.call("version_can_bump",s,grad,f.const(1))
    ok=f.op("bool.and",f.op("compare.eq",same,f.const(1)),f.op("compare.eq",ready,f.const(1)))
    f.branch(ok,"begin",[s,node,c,grad],"bad",[s])
    s,node,c,grad=f.block("begin",args("s","node","contribution","gradient"));p=f.call("dptr",s,node);count=f.load(s,p,8)
    f.jump("loop",[s,c,grad,count,f.const(0)])
    s,c,grad,count,i=f.block("loop",args("s","contribution","gradient","count","i"))
    f.branch(f.op("compare.lt",i,count),"element",[s,c,grad,count,i],"done",[s,grad])
    s,c,grad,count,i=f.block("element",args("s","contribution","gradient","count","i"))
    a=f.call("tget",s,grad,i);b=f.call("tget",s,c,i);value=f.call("half_addsub_f64",a,b,f.const(1),f.const(0))
    address=f.call("taddr",s,grad,i);f.call("typed_store",s,address,f.const(8),value)
    f.jump("loop",[s,c,grad,count,f.op("int.add.wrap",i,f.const(1))])
    s,grad=f.block("done",args("s","gradient"));f.ret(f.call("bump_version",s,grad));error(f,"bad",9);result(f,"zero",0);add(f)

    f=Function("chain_check",args("s","node"));s,node=f.start;f.jump("loop",[s,node])
    s,node=f.block("loop",args("s","node"));ok=f.own("node_valid",s,node)
    f.branch(f.op("compare.eq",ok,f.const(1)),"kind",[s,node],"bad",[s])
    s,node=f.block("kind",args("s","node"));p=f.call("dptr",s,node);op=f.load(s,p,40)
    f.branch(f.op("compare.eq",op,f.const(0)),"yes",[],"unary",[s,node,p,op])
    s,node,p,op=f.block("unary",args("s","node","p","operation"))
    f.branch(f.op("compare.eq",f.load(s,p,328),f.const(0)),"saved",[s,p,op],"freed",[s])
    s,p,op=f.block("saved",args("s","p","operation"));parent=f.load(s,p,48)
    token=f.choose(f.op("compare.eq",op,f.const(13)),f.load(s,p,280),f.load(s,p,296))
    valid=f.call("graph_saved_check",s,token)
    f.branch(f.op("compare.eq",valid,f.const(1)),"loop",[s,parent],"zero",[])
    result(f,"yes",1);result(f,"zero",0);error(f,"freed",5);error(f,"bad",7);add(f)

    f=Function("backward",args("s","node","seed","retain"));s,node,seed,retain=f.start
    ok=f.own("node_valid",s,node)
    f.branch(f.op("compare.eq",ok,f.const(1)),"requires",[s,node,seed,retain],"unsupported",[s])
    s,node,seed,retain=f.block("requires",args("s","node","seed","retain"));p=f.call("dptr",s,node)
    f.branch(f.op("compare.eq",f.load(s,p,32),f.const(1)),"seed_kind",[s,node,seed,retain,p],"no_grad",[s])
    s,node,seed,retain,p=f.block("seed_kind",args("s","node","seed","retain","p"))
    f.branch(f.op("compare.eq",seed,f.const(0)),"implicit",[s,node,seed,retain,p],"explicit",[s,node,seed,retain])
    s,node,seed,retain,p=f.block("implicit",args("s","node","seed","retain","p"))
    f.branch(f.op("compare.eq",f.load(s,p,8),f.const(1)),"preflight",[s,node,seed,retain],"shape",[s])
    s,node,seed,retain=f.block("explicit",args("s","node","seed","retain"))
    ok=f.call("valid",s,seed);same=f.call("gradient_shape_matches",s,node,seed)
    f.branch(f.op("bool.and",f.op("compare.ne",ok,f.const(0)),f.op("compare.eq",same,f.const(1))),
        "preflight",[s,node,seed,retain],"shape",[s])
    s,node,seed,retain=f.block("preflight",args("s","node","seed","retain"));ready=f.own("chain_check",s,node)
    f.branch(f.op("compare.eq",ready,f.const(1)),"allocate",[s,node,seed,retain],"zero",[])
    s,node,seed,retain=f.block("allocate",args("s","node","seed","retain"));g=f.own("seed",s,node,seed)
    f.branch(f.op("compare.ne",g,f.const(0)),"loop",[s,node,g,retain],"zero",[])
    s,node,g,retain=f.block("loop",args("s","node","gradient","retain"));p=f.call("dptr",s,node);op=f.load(s,p,40)
    f.branch(f.op("compare.eq",op,f.const(0)),"leaf",[s,node,g,p],"edge",[s,node,g,retain,p])
    s,node,g,p=f.block("leaf",args("s","node","gradient","p"))
    f.branch(f.op("compare.eq",f.load(s,p,32),f.const(1)),"leaf_accumulate",[s,node,g],"yes",[])
    s,node,g=f.block("leaf_accumulate",args("s","node","gradient"));f.ret(f.own("accumulate",s,node,g))
    s,node,g,retain,p=f.block("edge",args("s","node","gradient","retain","p"));parent=f.load(s,p,48)
    ng=f.own("step",s,node,g)
    f.branch(f.op("compare.ne",ng,f.const(0)),"retained",[s,node,g,retain,parent,ng],"zero",[])
    s,node,g,retain,parent,ng=f.block("retained",args("s","node","gradient","retain","parent","nextgrad"))
    row=f.call("retained_row",s,node)
    f.branch(f.op("compare.ne",row,f.const(0)),"retained_flag",[s,node,g,retain,parent,ng,row],"bad",[s])
    s,node,g,retain,parent,ng,row=f.block("retained_flag",args("s","node","gradient","retain","parent","nextgrad","row"))
    flag=f.call("so_uget",s,f.at(row,56))
    f.branch(f.op("compare.eq",flag,f.const(1)),"retained_accumulate",[s,node,g,retain,parent,ng],"release",[s,node,retain,parent,ng])
    s,node,g,retain,parent,ng=f.block("retained_accumulate",args("s","node","gradient","retain","parent","nextgrad"))
    okay=f.own("accumulate",s,node,g)
    f.branch(f.op("compare.eq",okay,f.const(1)),"release",[s,node,retain,parent,ng],"zero",[])
    s,node,retain,parent,ng=f.block("release",args("s","node","retain","parent","nextgrad"))
    f.branch(f.op("compare.eq",retain,f.const(0)),"drop_saved",[s,node,retain,parent,ng],"loop",[s,parent,ng,retain])
    s,node,retain,parent,ng=f.block("drop_saved",args("s","node","retain","parent","nextgrad"));okay=f.call("release_backward_saved",s,node)
    f.branch(f.op("compare.eq",okay,f.const(1)),"loop",[s,parent,ng,retain],"zero",[])
    result(f,"yes",1);result(f,"zero",0);error(f,"unsupported",7);error(f,"no_grad",5);error(f,"shape",2);error(f,"bad",9);add(f)

    wrappers={}
    def wrap(name,f):
        body=f.done().replace("fn "+f.name+"(","fn "+name+"(",1)
        wrappers[name]=body

    f=Function("typed_descriptor",args("s","rank","shape","requires","own","dtype"));s,rank,shape,req,own,dtype=f.start
    active=f.op("bool.and",f.op("compare.eq",dtype,f.const(4)),f.op("compare.eq",req,f.const(1)))
    f.branch(active,"f64",[s,rank,shape,req,own,dtype],"legacy",[s,rank,shape,req,own,dtype])
    s,rank,shape,req,own,dtype=f.block("f64",args("s","rank","shape","requires","own","dtype"))
    f.branch(f.op("compare.eq",own,f.const(1)),"allocate",[s,rank,shape,own,dtype],"bad",[s])
    s,rank,shape,own,dtype=f.block("allocate",args("s","rank","shape","own","dtype"))
    y=f.call(PREFIX+"previous_typed_descriptor",s,rank,shape,f.const(0),own,dtype)
    f.branch(f.op("compare.ne",y,f.const(0)),"enable",[s,y],"zero",[])
    s,y=f.block("enable",args("s","y"));p=f.call("dptr",s,y);f.put(s,p,32,f.const(1));f.ret(y)
    s,rank,shape,req,own,dtype=f.block("legacy",args("s","rank","shape","requires","own","dtype"))
    f.ret(f.call(PREFIX+"previous_typed_descriptor",s,rank,shape,req,own,dtype))
    result(f,"zero",0);error(f,"bad",7);wrap("typed_descriptor",f)

    f=Function("leaf_requires_grad",args("s","handle","flag"));s,handle,flag=f.start
    node=f.call("public_node",s,handle)
    f.branch(f.op("compare.ne",node,f.const(0)),"type",[s,handle,flag,node],"zero",[])
    s,handle,flag,node=f.block("type",args("s","handle","flag","node"));dtype=f.call("tensor_dtype",s,node)
    f.branch(f.op("compare.eq",dtype,f.const(4)),"check",[s,handle,flag,node],"legacy",[s,handle,flag])
    s,handle,flag,node=f.block("check",args("s","handle","flag","node"))
    f.branch(f.op("compare.le",flag,f.const(1)),"admit",[s,handle,flag,node],"bad_flag",[s])
    s,handle,flag,node=f.block("admit",args("s","handle","flag","node"));ok=f.own("node_valid",s,node)
    f.branch(f.op("compare.eq",ok,f.const(1)),"kind",[s,handle,flag,node],"bad",[s])
    s,handle,flag,node=f.block("kind",args("s","handle","flag","node"));p=f.call("dptr",s,node);op=f.load(s,p,40)
    f.branch(f.op("compare.eq",op,f.const(0)),"enable",[s,handle,flag,p],"nonleaf",[s,handle,flag])
    s,handle,flag,p=f.block("enable",args("s","handle","flag","p"));f.put(s,p,32,flag);f.ret(handle)
    s,handle,flag=f.block("nonleaf",args("s","handle","flag"));f.branch(f.op("compare.eq",flag,f.const(1)),"done",[handle],"bad",[s])
    handle,=f.block("done",args("handle"));f.ret(handle)
    s,handle,flag=f.block("legacy",args("s","handle","flag"));f.ret(f.call(PREFIX+"previous_leaf_requires_grad",s,handle,flag))
    result(f,"zero",0);error(f,"bad",5);error(f,"bad_flag",7);wrap("leaf_requires_grad",f)

    f=Function("unary",args("s","operation","node"));s,op,node=f.start;ok=f.call("valid",s,node)
    f.branch(f.op("compare.ne",ok,f.const(0)),"type",[s,op,node],"zero",[])
    s,op,node=f.block("type",args("s","operation","node"));p=f.call("dptr",s,node)
    conditions=[f.op("compare.eq",f.load(s,p,576),f.const(4)),f.op("compare.eq",f.load(s,p,32),f.const(1)),
        f.op("compare.ge",op,f.const(12)),f.op("compare.le",op,f.const(15))]
    active=conditions[0]
    for c in conditions[1:]:active=f.op("bool.and",active,c)
    f.branch(active,"admit",[s,op,node],"legacy",[s,op,node])
    s,op,node=f.block("admit",args("s","operation","node"));ok=f.own("node_valid",s,node)
    f.branch(f.op("compare.eq",ok,f.const(1)),"compute",[s,op,node],"bad",[s])
    s,op,node=f.block("compute",args("s","operation","node"));y=f.own("compute",s,node,op)
    f.branch(f.op("compare.ne",y,f.const(0)),"record",[s,op,node,y],"zero",[])
    s,op,node,y=f.block("record",args("s","operation","node","y"));p=f.call("dptr",s,y);f.put(s,p,32,f.const(1))
    f.ret(f.call("record",s,y,op,node,f.const(0)))
    s,op,node=f.block("legacy",args("s","operation","node"));f.ret(f.call(PREFIX+"previous_unary",s,op,node))
    result(f,"zero",0);error(f,"bad",7);wrap("unary",f)

    for name,suffix,arguments in (("backward_execute","backward",("s","node","seed","retain")),
                                  ("gradient_assign","assign",("s","node","gradient"))):
        f=Function(name,args(*arguments));values=f.start;s,node=values[:2];ok=f.call("valid",s,node)
        f.branch(f.op("compare.ne",ok,f.const(0)),"classify",values,"zero",[])
        values=f.block("classify",args(*arguments));s,node=values[:2];dtype=f.call("tensor_dtype",s,node)
        f.branch(f.op("compare.eq",dtype,f.const(4)),"native",values,"legacy",values)
        values=f.block("native",args(*arguments))
        if name=="backward_execute":
            s=values[0];floor=f.call("getw",s,f.const(8));done=f.own(suffix,*values)
            f.branch(f.op("compare.eq",done,f.const(1)),"finish",[s,floor],"zero",[])
            s,floor=f.block("finish",args("s","floor"));f.ret(f.call("finish_command",s,floor))
        else:
            f.ret(f.own(suffix,*values))
        values=f.block("legacy",args(*arguments));f.ret(f.call(PREFIX+"previous_"+name,*values))
        result(f,"zero",0);wrap(name,f)

    f=Function("scalar_previous_dtype_audit",args("s"));s,=f.start;family=f.call("ua_family",s)
    original=f.op("bool.or",f.op("compare.eq",family,f.const(217)),f.op("compare.eq",family,f.const(220)))
    f.branch(original,"legacy",[s],"current",[s])
    s,=f.block("legacy",args("s"));f.ret(f.call(PREFIX+"previous_scalar_previous_dtype_audit",s))
    s,=f.block("current",args("s"));f.ret(f.own("global_dtype_audit",s));wrap("scalar_previous_dtype_audit",f)
    original=originals["f64_dtype_audit"]
    before='"function":"u1524_rankn_leaf_descriptor_valid"';after='"function":"f64ad_audit_node"'
    need(original.count(before)==1 and after not in original,"one complete F64 audit specialization")
    wrappers["f64_dtype_audit"]=original.replace(before,after)

    # Factory97 has its own independent dtype/requires guard. Preserve the
    # complete parser, shape/bounds checks and payload bytes; only F64 joins
    # F32 as an explicitly supported differentiable scalar-family dtype.
    original=originals["scalar_previous_typed_from_wire"]
    before='  v121:bool = bool.and(v119,v120)'
    after=('  f64ad_four:u64 = const() {"value":4}\n'
           '  f64ad_non_f64:bool = compare.ne(v110,f64ad_four)\n'
           '  f64ad_non_float:bool = bool.and(v119,f64ad_non_f64)\n'
           '  v121:bool = bool.and(f64ad_non_float,v120)')
    need(original.count(before)==1 and after not in original,"one complete typed wire AD guard")
    wrappers["scalar_previous_typed_from_wire"]=original.replace(before,after)
    need(wrappers["scalar_previous_typed_from_wire"].replace(after,before)==original,
         "whole typed wire source inverse")

    # A published unary may be dropped while a live child still owns its
    # graph edge. Keep its complete Tensor row and data until the last edge
    # is released; all other families and eventual zero-reference destruction
    # use the unchanged inherited implementation.
    f=Function("tensor_row_release",args("s","node"));s,node=f.start
    family=f.call("ua_family",s)
    original=f.op("bool.or",f.op("compare.eq",family,f.const(217)),f.op("compare.eq",family,f.const(220)))
    f.branch(original,"legacy",[s,node],"bounded",[s,node])
    s,node=f.block("bounded",args("s","node"));limit=f.call("getw",s,f.const(8))
    okay=f.op("bool.and",f.op("compare.gt",node,f.const(0)),f.op("compare.lt",node,limit))
    f.branch(okay,"classify",[s,node],"legacy",[s,node])
    s,node=f.block("classify",args("s","node"));p=f.call("dptr",s,node);operation=f.load(s,p,40)
    flags=[f.op("compare.eq",f.load(s,p,576),f.const(4)),f.op("compare.le",f.load(s,p),f.const(4)),
           f.op("compare.eq",f.load(s,p,304),f.const(1)),f.op("compare.eq",f.load(s,p,240),f.const(1)),
           f.op("compare.gt",f.load(s,p,208),f.const(0)),f.op("compare.eq",f.load(s,p,32),f.const(1)),
           f.op("compare.ge",operation,f.const(12)),f.op("compare.le",operation,f.const(15))]
    okay=flags[0]
    for flag in flags[1:]:okay=f.op("bool.and",okay,flag)
    f.branch(okay,"validate",[s,node],"legacy",[s,node])
    s,node=f.block("validate",args("s","node"));whole=f.own("node_valid",s,node)
    f.branch(f.op("compare.eq",whole,f.const(1)),"incoming",[s,node],"bad",[s])
    s,node=f.block("incoming",args("s","node"));whole=f.call("stridedchain2414_incoming_valid",s,node)
    f.branch(f.op("compare.eq",whole,f.const(1)),"retained",[],"bad",[s])
    result(f,"retained",1);error(f,"bad",9)
    s,node=f.block("legacy",args("s","node"));f.ret(f.call(PREFIX+"previous_tensor_row_release",s,node))
    wrap("tensor_row_release",f)

    need(set(wrappers)==set(WRAPPED),"complete wrapper census")
    suffix="".join(emitted);source=text;changes=[]
    for name in WRAPPED:
        original=originals[name];wrapper=wrappers[name]
        previous=original.replace("fn "+name+"(","fn "+PREFIX+"previous_"+name+"(",1)
        need(source.count(original)==1,"one complete parent function")
        source=source.replace(original,wrapper,1);suffix+=previous
        changes.append(dict(name=name,original=identity(original),wrapper=identity(wrapper),alias=identity(previous)))
    source+=suffix;restored=source[:-len(suffix)]
    for name in reversed(WRAPPED):
        need(restored.count(wrappers[name])==1,"complete wrapper occurrence")
        restored=restored.replace(wrappers[name],originals[name],1)
    need(restored==text,"whole2449 source inverse")
    bodies={m[1]:m[0] for m in re.finditer(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",source,re.M)}
    expected=len(originals)+len(emitted)+len(WRAPPED)
    need(len(bodies)==expected,"complete successor population")
    need([name for name in originals if originals[name]!=bodies[name]]==[name for name in originals if name in WRAPPED],
         "every other inherited function remains byte-identical")
    need(all(bodies[name]==originals[name] for name in originals if name.startswith("trans64_2448_") or name.startswith("rankn_f64_")),
         "all inherited noAD F64 kernels remain byte-identical")
    kernels="".join(wrappers.values())+suffix
    proof=dict(schema="heptatorch.f64-unary-autograd.source.v1",status="PASS_COMPLETE_SOURCE_INVERSE",
        parent=identity(raw),source=identity(source),kernels=identity(kernels),parent_functions=PARENT_FUNCTIONS,functions=expected,
        changed_parent_functions=list(WRAPPED),added_functions=[n for n in bodies if n not in originals],
        complete_parent_inverse=True,cloned_function_inverses=derivations,wrapped_functions=changes,
        ordinary_protocols=[3,57,90,91,92,93,94,97],operations=[12,13,14,15],dtype=4,rank_bounds=[0,4],
        first_order_chain_backward=True,requires_grad_and_saved_graph_in_native=True,
        forward_noad_kernels_unchanged=True,host_numerical_arithmetic=False,native_executed=False,
        full_pytorch_rewrite_complete=False)
    return source.encode(),kernels.encode(),proof


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();source,kernels,proof=generate(a.parent.read_bytes());a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"aggregate.hepta").write_bytes(source);(a.output/"kernels.hepta").write_bytes(kernels)
    (a.output/"emission.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:proof[k] for k in ("status","functions","source","complete_parent_inverse")}))


if __name__=="__main__":main()


