#!/usr/bin/env python3
"""Native corrections for the three reproduced F64 Saved105 failure classes.

Only exact new F64 elementary graph roots use the private corrected backward.
Every historical backward/accumulation/release body remains as a whole alias.
"""
import hashlib
import importlib.util
from pathlib import Path
import re

PARENT = dict(bytes=9197173, sha256="a7a5169c2285ad407f4c327297cb9f859de9e17dcc748fdca02757ff9756b9fd")
PARENT_FUNCTIONS = 2805
PREFIX = "f64savedfix_"
WRAPPED = ("f64ad_backward", "tensor_row_release")
DSL = "tools/current_runtime/f64_unary_autograd_v1/emit.py"
DSL_IDENTITY = dict(bytes=37691, sha256="67ac190c307b1cd251f3739571d533bfbe50aac197fd1066718297449f8e1aa1")
FUNCTION = re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", re.M)

def need(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def functions(raw):
    rows = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in rows}
    need(len(rows) == len(result) == len(re.findall(rb"^fn ", raw, re.M)),
         "whole unique function census")
    return result

def generate(parent, repository):
    need(identity(parent) == PARENT, "entire exact actual2805 parent")
    old = functions(parent)
    need(len(old) == PARENT_FUNCTIONS and PREFIX.encode() not in parent, "old census and fresh namespace")
    path = Path(repository).resolve(strict=True) / DSL
    raw_dsl = path.read_bytes()
    need(identity(raw_dsl) == DSL_IDENTITY, "entire fixed native DSL")
    spec = importlib.util.spec_from_file_location("f64savedfix_original_DSL", path)
    dsl = importlib.util.module_from_spec(spec); spec.loader.exec_module(dsl)
    dsl.PREFIX = PREFIX
    F, A = dsl.Function, dsl.args
    added, replacements, derivations = {}, {}, []

    def all_of(f, checks):
        answer = checks[0]
        for check in checks[1:]:
            answer = f.op("bool.and", answer, check)
        return answer

    def add(f, public=None):
        body = f.done().encode()
        if public is None:
            need(f.name not in old and f.name not in added, "one fresh complete helper")
            added[f.name] = body
        else:
            need(public in WRAPPED and public not in replacements, "one declared replacement")
            replacements[public] = body.replace(("fn " + f.name + "(").encode(),
                                                ("fn " + public + "(").encode(), 1)

    def derive(name, new_name, edits):
        original = old[name].decode()
        current = original
        changes = ([] if name == new_name else [
            ("fn " + name + "(", "fn " + new_name + "(", 1)]) + list(edits)
        for before, after, count in changes:
            need(before != after and current.count(before) == count and after not in current,
                 "exact entire-body edit: " + name)
            current = current.replace(before, after)
        inverse = current
        for before, after, count in reversed(changes):
            need(inverse.count(after) == count, "whole inverse occurrence: " + name)
            inverse = inverse.replace(after, before)
        need(inverse == original, "every original body byte restored: " + name)
        derivations.append(dict(original_name=name, emitted_name=new_name,
            original=identity(original), emitted=identity(current),
            edits=[dict(before=a,after=b,occurrences=n) for a,b,n in changes],
            complete_original_inverse=True))
        if name == new_name:
            need(name in WRAPPED and name not in replacements, "one public derivation")
            replacements[name] = current.encode()
        else:
            need(new_name not in old and new_name not in added, "one private complete derivation")
            added[new_name] = current.encode()

    # Torch retain_grad performs a fresh old_grad + incoming_grad operation.
    # The complete original native add kernel determines shape/strides from
    # those two actual operands, not from the forward node whose grad is held.
    # Both operands are independently validated noAD F64 gradients by the
    # unchanged full backward and gradient-binding contracts.
    f = F("retained_sum", A("s", "node", "left", "right"))
    s,node,left,right = f.start
    f.ret(f.call("half_addsub_tensor", s, f.const(1), left, right))
    add(f)

    # The old loop's NaN selector used old-gradient first. The fixed F64 add
    # kernel (and the pinned Torch add scalar/vector expression) selects the
    # incoming addend first. This is a private full derivation: public old
    # accumulation and all old callers remain byte unchanged.
    derive("f64inplacead_previous_f64ad_accumulate", PREFIX + "accumulate_body", [
        ('{"function":"f64ad_retained_sum"}', '{"function":"f64savedfix_retained_sum"}', 1),
        ('  v32:u64 = const() {"value":0}\n', '  v32:u64 = const() {"value":1}\n', 1),
    ])
    # Preserve the previously qualified first retain_grad clone (independent
    # contiguous Storage, fresh Version0) and its complete allocation failure.
    derive("f64ad_accumulate", PREFIX + "accumulate", [
        ('{"function":"f64inplacead_previous_f64ad_accumulate"}',
         '{"function":"f64savedfix_accumulate_body"}', 1),
    ])
    derive("f64clone_previous_f64ad_backward", PREFIX + "backward", [
        ('{"function":"f64ad_accumulate"}', '{"function":"f64savedfix_accumulate"}', 2),
    ])
    before = ("  branch v9 copy(classify_s,classify_node,classify_seed,classify_retain) "
              "legacy(classify_s,classify_node,classify_seed,classify_retain)\n")
    after = ("  branch v9 copy(classify_s,classify_node,classify_seed,classify_retain) "
             "f64savedfix_classify(classify_s,classify_node,classify_seed,classify_retain,v7)\n"
             "block f64savedfix_classify(fs_s:mutbuf,fs_node:u64,fs_seed:u64,fs_retain:u64,fs_op:u64)\n"
             '  fs_three:u64 = const() {"value":3}\n'
             '  fs_six:u64 = const() {"value":6}\n'
             '  fs_square:u64 = const() {"value":51}\n'
             "  fs_mul:bool = compare.eq(fs_op,fs_three)\n"
             "  fs_neg:bool = compare.eq(fs_op,fs_six)\n"
             "  fs_sq:bool = compare.eq(fs_op,fs_square)\n"
             "  fs_first:bool = bool.or(fs_mul,fs_neg)\n"
             "  fs_selected:bool = bool.or(fs_first,fs_sq)\n"
             "  branch fs_selected f64savedfix_backward(fs_s,fs_node,fs_seed,fs_retain) "
             "legacy(fs_s,fs_node,fs_seed,fs_retain)\n"
             "block f64savedfix_backward(fb_s:mutbuf,fb_node:u64,fb_seed:u64,fb_retain:u64)\n"
             '  fb_result:u64 = call(fb_s,fb_node,fb_seed,fb_retain) {"function":"f64savedfix_backward"}\n'
             "  ret(fb_result)\n")
    derive("f64ad_backward", "f64ad_backward", [(before, after, 1)])

    # A public noAD scalar may remain a real graph parent. Select only a
    # complete private F64 scalar with no gradient binding/reference, whose
    # entire incoming edge census consists of valid NEW multiplication right
    # edges. This excludes old noAD uses and every unknown graph/domain.
    f = F("constant_retain", A("s", "node"))
    s,node = f.start
    family = f.call("ua_family", s)
    family_ok = all_of(f, [f.op("compare.ne", family, f.const(217)),
                          f.op("compare.ne", family, f.const(220))])
    f.branch(family_ok, "bounds", [s,node], "no", [])
    s,node = f.block("bounds", A("s","node"))
    bound = f.call("getw", s, f.const(8))
    f.branch(all_of(f,[f.op("compare.gt",node,f.const(0)),f.op("compare.lt",node,bound)]),
             "fields",[s,node,bound],"no",[])
    s,node,bound = f.block("fields", A("s","node","bound"))
    p = f.call("dptr",s,node)
    incoming = f.load(s,p,208)
    checks = [f.op("compare.eq",f.load(s,p,576),f.const(4)),
              f.op("compare.eq",f.load(s,p),f.const(0)),
              f.op("compare.eq",f.load(s,p,8),f.const(1)),
              f.op("compare.eq",f.load(s,p,32),f.const(0)),
              f.op("compare.eq",f.load(s,p,40),f.const(0)),
              f.op("compare.eq",f.load(s,p,200),f.const(0)),
              f.op("compare.eq",f.load(s,p,240),f.const(1)),
              f.op("compare.eq",f.load(s,p,304),f.const(1)),
              f.op("compare.eq",f.load(s,p,312),f.const(0)),
              f.op("compare.gt",incoming,f.const(0))]
    f.branch(all_of(f,checks),"constant",[s,node,bound,incoming],"no",[])
    s,node,bound,incoming = f.block("constant",A("s","node","bound","incoming"))
    good = f.call("f64inplacead_constant_valid",s,node)
    f.branch(f.op("compare.eq",good,f.const(1)),"census",[s,node,bound,incoming],"no",[])
    s,node,bound,incoming = f.block("census",A("s","node","bound","incoming"))
    good = f.call("stridedchain2414_incoming_valid",s,node)
    f.branch(f.op("compare.eq",good,f.const(1)),"begin",[s,node,bound,incoming],"no",[])
    s,node,bound,incoming = f.block("begin",A("s","node","bound","incoming"))
    f.jump("scan",[s,node,bound,incoming,f.const(1),f.const(0)])
    s,node,bound,incoming,index,total = f.block("scan",A("s","node","bound","incoming","index","total"))
    f.branch(f.op("compare.lt",index,bound),"inspect",[s,node,bound,incoming,index,total],
             "done",[incoming,total])
    s,node,bound,incoming,index,total = f.block("inspect",A("s","node","bound","incoming","index","total"))
    q = f.call("dptr",s,index)
    selected = all_of(f,[f.op("compare.eq",f.load(s,q,304),f.const(1)),
                        f.op("compare.eq",f.load(s,q,32),f.const(1)),
                        f.op("compare.eq",f.load(s,q,576),f.const(4)),
                        f.op("compare.eq",f.load(s,q,40),f.const(3)),
                        f.op("compare.eq",f.load(s,q,56),node)])
    f.branch(selected,"validate",[s,node,bound,incoming,index,total],
             "next",[s,node,bound,incoming,index,total])
    s,node,bound,incoming,index,total = f.block("validate",A("s","node","bound","incoming","index","total"))
    good = f.call("f64inplacead_node_valid",s,index)
    f.branch(f.op("compare.eq",good,f.const(1)),"count",[s,node,bound,incoming,index,total],"no",[])
    s,node,bound,incoming,index,total = f.block("count",A("s","node","bound","incoming","index","total"))
    total = f.op("int.add.wrap",total,f.const(1))
    f.branch(f.op("compare.le",total,incoming),"next",[s,node,bound,incoming,index,total],"no",[])
    s,node,bound,incoming,index,total = f.block("next",A("s","node","bound","incoming","index","total"))
    f.jump("scan",[s,node,bound,incoming,f.op("int.add.wrap",index,f.const(1)),total])
    incoming,total = f.block("done",A("incoming","total"))
    f.ret(f.choose(f.op("compare.eq",incoming,total),f.const(1),f.const(0)))
    f.block("no",[]);f.ret(f.const(0));add(f)

    f = F("wrap_tensor_row_release",A("s","node"));s,node=f.start
    retain = f.own("constant_retain",s,node)
    f.branch(f.op("compare.eq",retain,f.const(1)),"retained",[],"previous",[s,node])
    f.block("retained",[]);f.ret(f.const(1))
    s,node=f.block("previous",A("s","node"))
    f.ret(f.call(PREFIX+"previous_tensor_row_release",s,node))
    add(f,"tensor_row_release")

    need(set(replacements)==set(WRAPPED),"entire declared replacement inventory")
    for name in WRAPPED:
        alias=PREFIX+"previous_"+name
        need(alias not in old and alias not in added,"unused whole original alias")
        added[alias]=old[name].replace(("fn "+name+"(").encode(),("fn "+alias+"(").encode(),1)
    source=parent
    for name in WRAPPED:
        need(source.count(old[name])==1,"one complete parent body")
        source=source.replace(old[name],replacements[name],1)
    order=sorted(added)
    suffix=b"".join(added[n] for n in order)
    source+=suffix
    inverse=source[:-len(suffix)]
    for name in reversed(WRAPPED):
        alias=PREFIX+"previous_"+name
        original=added[alias].replace(("fn "+alias+"(").encode(),("fn "+name+"(").encode(),1)
        need(original==old[name],"complete declaration-only parent alias")
        inverse=inverse.replace(replacements[name],original,1)
    need(inverse==parent,"every complete original parent byte restored")
    new=functions(source)
    need(len(new)==len(old)+len(added),"exact successor census")
    need(all(new[n]==v for n,v in old.items() if n not in WRAPPED),"all other old function bodies unchanged")
    need(path.read_bytes()==raw_dsl,"entire native DSL unchanged")
    kernels=b"".join(replacements[n] for n in WRAPPED)+suffix
    return source,kernels,dict(schema="heptatorch.f64-saved-fix.emission.v1",
        parent=PARENT,source=identity(source),kernels=identity(kernels),functions=len(new),
        changed_functions=list(WRAPPED),added_functions=order,
        original_bodies={n:identity(old[n]) for n in WRAPPED},
        replacement_bodies={n:identity(replacements[n]) for n in WRAPPED},
        complete_parent_inverse=True,all_other_original_functions_unchanged=True,
        complete_native_derivations=derivations,original_DSL=dict(path=DSL,**DSL_IDENTITY),
        scope=dict(dtype="F64",rank_min=0,rank_max=4,max_elements=256,
            root_operations=[3,6,51],public_old_accumulate_unchanged=True,
            first_retained_gradient_clone_unchanged=True,
            repeated_retained_sum="complete old half_addsub_tensor on old gradient and incoming gradient",
            repeated_leaf_sum="complete old loop with incoming addend NaN priority",
            released_constant="complete private noAD scalar; all incoming edges are fully validated new mul-right edges",
            other_root_and_release_domains="complete original bodies"),
        native_executed=False,runtime_qualified=False)
