#!/usr/bin/env python3
"""Emit native F64 same-shape add/multiply with two differentiable direct leaves.

All arithmetic, Saved checks, gradient copies and ownership execute in HIA.
This emitter preserves every byte of its exact 3147 parent through a full inverse.
The scope is deliberately separate from broadcast and general graph composition.
"""
import hashlib
import importlib.util
from pathlib import Path
import re

PARENT = {"bytes": 10297811, "sha256": "3fa8d7224fb9223b925b8fc4c35cac1fdf33bb5e93d69dfb169f5f6557b93ef0"}
PARENT_FUNCTIONS = 3147
PREFIX = "f64binaryad_"
WRAPPED = ("binary", "f64ad_node_valid", "f64ad_backward",
           "tensor_row_release", "dtype_original_graph_node_release")
DSL = "tools/current_runtime/f64_unary_autograd_v1/emit.py"
DSL_IDENTITY = {"bytes": 37691, "sha256": "67ac190c307b1cd251f3739571d533bfbe50aac197fd1066718297449f8e1aa1"}
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION = re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", re.M)

def need(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def functions(raw):
    need(raw.startswith(HEADER), "exact original program header")
    result, cursor = {}, len(HEADER)
    for match in FUNCTION.finditer(raw):
        need(match.start() == cursor, "every source byte belongs to header or complete function")
        name = match[1].decode()
        need(name not in result, "unique complete function " + name)
        result[name] = match[0]
        cursor = match.end()
    need(cursor == len(raw), "complete source EOF")
    return result

def generate(parent, repository):
    need(identity(parent) == PARENT, "exact complete actual 3147 parent")
    old = functions(parent)
    need(len(old) == PARENT_FUNCTIONS and PREFIX.encode() not in parent, "fixed parent census; fresh prefix")
    dsl_path = Path(repository).resolve(strict=True) / DSL
    dsl_raw = dsl_path.read_bytes()
    need(identity(dsl_raw) == DSL_IDENTITY, "whole original native DSL")
    spec = importlib.util.spec_from_file_location("f64binaryad_original_native_DSL", dsl_path)
    dsl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dsl)
    dsl.PREFIX = PREFIX
    F, A = dsl.Function, dsl.args
    added, replacements, derivations = {}, {}, []

    def add(f, public=None):
        body = f.done().encode()
        if public is None:
            need(f.name not in old and f.name not in added, "fresh complete helper")
            added[f.name] = body
        else:
            need(public in WRAPPED and public not in replacements, "declared whole wrapper")
            replacements[public] = body.replace(("fn " + f.name + "(").encode(),
                                                ("fn " + public + "(").encode(), 1)

    def derive(name, suffix, changes):
        original = old[name].decode()
        emitted_name = PREFIX + suffix
        steps = [{"before": "fn " + name + "(", "after": "fn " + emitted_name + "(", "occurrences": 1}]
        steps += [{"before": a, "after": b, "occurrences": n} for a,b,n in changes]
        body = original
        for step in steps:
            a,b,n = step["before"],step["after"],step["occurrences"]
            need(a != b and body.count(a) == n and b not in body, "exact private edit " + name)
            body = body.replace(a,b)
        restored = body
        for step in reversed(steps):
            need(restored.count(step["after"]) == step["occurrences"], "exact private inverse occurrence")
            restored = restored.replace(step["after"],step["before"])
        need(restored == original, "entire private function inverse " + name)
        need(emitted_name not in old and emitted_name not in added, "fresh private derivation")
        added[emitted_name] = body.encode()
        derivations.append({"original_name": name, "emitted_name": emitted_name, "edits": steps,
                            "original": identity(original), "emitted": identity(body),
                            "complete_original_inverse": True})

    def all_of(f, checks):
        out = checks[0]
        for x in checks[1:]:
            out = f.op("bool.and",out,x)
        return out

    def any_of(f, checks):
        out = checks[0]
        for x in checks[1:]:
            out = f.op("bool.or",out,x)
        return out

    def result(f,label,value):
        f.block(label,[])
        f.ret(f.const(value))

    def error(f,label,status):
        s, = f.block(label,A("s"))
        f.ret(f.call("terror",s,f.const(status)))

    # Whole numeric kernels retain the original pointwise ordering, layouts,
    # finite arithmetic and special-bit rules. Only the private guard admits
    # already checked requires_grad values 0/1; the public noAD kernels do not change.
    for original, suffix in (("half_addsub_tensor","add_tensor"), ("half_mul_tensor","multiply_tensor")):
        derive(original,suffix,[
            ("  needs_grad2:bool = compare.ne(grad2,zero2)\n",
             '  f64binaryad_limit:u64 = const() {"value":1}\n'
             "  needs_grad2:bool = compare.gt(grad2,f64binaryad_limit)\n",1)])

    # A full owned F64 node with two direct-leaf parents. The right history
    # edge is explicitly one, rather than inheriting the old scalar-noAD zero.
    f = F("node_valid",A("s","node")); s,node = f.start
    good = f.call("f64ad_geometry",s,node)
    f.branch(f.op("compare.eq",good,f.const(1)),"fields",[s,node],"no",[])
    s,node = f.block("fields",A("s","node")); p = f.call("dptr",s,node)
    forbidden = (24,88,160,168,176,184,232,248,256,264,272,296,
                 344,352,368,376,408,*range(416,576,8),
                 584,592,600,608,616,624,632,640,648,656,664)
    bits = f.const(0)
    for field in forbidden:
        bits = f.op("bit.or",bits,f.load(s,p,field))
    left,right,op = f.load(s,p,48),f.load(s,p,56),f.load(s,p,40)
    checks = [f.op("compare.eq",bits,f.const(0)),
              any_of(f,[f.op("compare.eq",op,f.const(v)) for v in (1,3)]),
              f.op("compare.eq",f.load(s,p,32),f.const(1)),
              f.op("compare.eq",f.load(s,p,72),f.const(1)),
              f.op("compare.eq",f.load(s,p,80),f.const(1)),
              f.op("compare.le",f.load(s,p,8),f.const(256)),
              f.op("compare.le",f.load(s,p,328),f.const(1)),
              f.op("compare.le",f.load(s,p,312),f.load(s,p,208)),
              f.op("compare.gt",left,f.const(0)), f.op("compare.lt",left,node),
              f.op("compare.gt",right,f.const(0)), f.op("compare.lt",right,node)]
    f.branch(all_of(f,checks),"binding",[s,node,p,left,right,op],"no",[])
    s,node,p,left,right,op = f.block("binding",A("s","node","p","left","right","op"))
    good = f.call("f64ad_binding_valid",s,node)
    f.branch(f.op("compare.eq",good,f.const(1)),"left",[s,node,p,left,right,op],"no",[])
    s,node,p,left,right,op = f.block("left",A("s","node","p","left","right","op"))
    good = f.call("f64inplacead_leaf_valid",s,left)
    f.branch(f.op("compare.eq",good,f.const(1)),"right",[s,node,p,left,right,op],"no",[])
    s,node,p,left,right,op = f.block("right",A("s","node","p","left","right","op"))
    good = f.call("f64inplacead_leaf_valid",s,right)
    f.branch(f.op("compare.eq",good,f.const(1)),"shape",[s,node,p,left,right,op],"no",[])
    s,node,p,left,right,op = f.block("shape",A("s","node","p","left","right","op"))
    lp,rp = f.call("dptr",s,left),f.call("dptr",s,right)
    checks = [f.op("compare.eq",f.call("gradient_shape_matches",s,node,left),f.const(1)),
              f.op("compare.eq",f.call("gradient_shape_matches",s,node,right),f.const(1)),
              f.op("compare.ne",f.load(s,p,216),f.load(s,lp,216)),
              f.op("compare.ne",f.load(s,p,216),f.load(s,rp,216)),
              f.op("compare.ne",f.load(s,p,224),f.load(s,lp,224)),
              f.op("compare.ne",f.load(s,p,224),f.load(s,rp,224))]
    f.branch(all_of(f,checks),"saved",[s,p,left,right,op],"no",[])
    s,p,left,right,op = f.block("saved",A("s","p","left","right","op"))
    a,b,freed = f.load(s,p,280),f.load(s,p,288),f.load(s,p,328)
    f.branch(f.op("compare.eq",op,f.const(1)),"add",[a,b,freed],"mul",[s,left,right,a,b,freed])
    a,b,freed = f.block("add",A("a","b","freed"))
    bits = f.op("bit.or",f.op("bit.or",a,b),freed)
    f.ret(f.choose(f.op("compare.eq",bits,f.const(0)),f.const(1),f.const(0)))
    s,left,right,a,b,freed = f.block("mul",A("s","left","right","a","b","freed"))
    f.branch(f.op("compare.eq",freed,f.const(1)),"freed",[a,b],"left_saved",[s,left,right,a,b])
    a,b = f.block("freed",A("a","b"))
    f.ret(f.choose(f.op("compare.eq",f.op("bit.or",a,b),f.const(0)),f.const(1),f.const(0)))
    s,left,right,a,b = f.block("left_saved",A("s","left","right","a","b"))
    good = f.call("f64ad_saved_valid",s,a,left)
    f.branch(f.op("compare.eq",good,f.const(1)),"right_saved",[s,right,b],"no",[])
    s,right,b = f.block("right_saved",A("s","right","b"))
    f.ret(f.call("f64ad_saved_valid",s,b,right))
    result(f,"no",0); add(f)

    # Structural Saved validity is separate from captured/current Version
    # equality, so a modified leaf remains observable while backward refuses it.
    f = F("saved_check",A("s","node")); s,node = f.start
    good = f.own("node_valid",s,node)
    f.branch(f.op("compare.eq",good,f.const(1)),"kind",[s,node],"bad",[s])
    s,node = f.block("kind",A("s","node")); p = f.call("dptr",s,node)
    f.branch(f.op("compare.eq",f.load(s,p,40),f.const(1)),"yes",[],"live",[s,p])
    s,p = f.block("live",A("s","p"))
    f.branch(f.op("compare.eq",f.load(s,p,328),f.const(0)),"left",[s,p],"freed",[s])
    s,p = f.block("left",A("s","p"))
    good = f.call("graph_saved_check",s,f.load(s,p,280))
    f.branch(f.op("compare.eq",good,f.const(1)),"right",[s,p],"zero",[])
    s,p = f.block("right",A("s","p"))
    f.ret(f.call("graph_saved_check",s,f.load(s,p,288)))
    result(f,"yes",1); result(f,"zero",0); error(f,"bad",7); error(f,"freed",5); add(f)

    # A private sum of two freshly computed contributions implements the real
    # engine's shared-parent in-place accumulation. Its Version advances once
    # even for an empty tensor. External seed data is never mutated.
    f = F("sum_computed",A("s","left","right")); s,left,right = f.start
    checks = [f.op("compare.eq",f.call("gradient_shape_matches",s,left,right),f.const(1)),
              f.op("compare.eq",f.call("version_can_bump",s,left,f.const(1)),f.const(1))]
    f.branch(all_of(f,checks),"begin",[s,left,right],"bad",[s])
    s,left,right = f.block("begin",A("s","left","right"))
    p = f.call("dptr",s,left); count = f.load(s,p,8)
    f.jump("loop",[s,left,right,count,f.const(0)])
    s,left,right,count,i = f.block("loop",A("s","left","right","count","i"))
    f.branch(f.op("compare.lt",i,count),"value",[s,left,right,count,i],"bump",[s,left])
    s,left,right,count,i = f.block("value",A("s","left","right","count","i"))
    a,b = f.call("tget",s,left,i),f.call("tget",s,right,i)
    word = f.call("half_addsub_f64",a,b,f.const(1),f.const(1))
    address = f.call("taddr",s,left,i)
    good = f.call("typed_store",s,address,f.const(8),word)
    f.branch(f.op("compare.eq",good,f.const(1)),"next",[s,left,right,count,i],"zero",[])
    s,left,right,count,i = f.block("next",A("s","left","right","count","i"))
    f.jump("loop",[s,left,right,count,f.op("int.add.wrap",i,f.const(1))])
    s,left = f.block("bump",A("s","left"))
    good = f.call("bump_version",s,left)
    f.branch(f.op("compare.eq",good,f.const(1)),"done",[left],"zero",[])
    left, = f.block("done",A("left")); f.ret(left)
    error(f,"bad",9); result(f,"zero",0); add(f)

    # Retained nonleaf gradients are independent contiguous first copies. Later
    # updates use the whole original private retained sum/gradient binding path.
    f = F("retain",A("s","node","gradient")); s,node,gradient = f.start
    row = f.call("retained_row",s,node)
    f.branch(f.op("compare.ne",row,f.const(0)),"flag",[s,node,gradient,row],"bad",[s])
    s,node,gradient,row = f.block("flag",A("s","node","gradient","row"))
    enabled = f.call("so_uget",s,f.at(row,56))
    f.branch(f.op("compare.eq",enabled,f.const(1)),"binding",[s,node,gradient],"yes",[])
    s,node,gradient = f.block("binding",A("s","node","gradient"))
    bound = f.call("gradient_binding",s,node)
    f.branch(f.op("compare.eq",bound,f.const(0)),"copy",[s,node,gradient],"accumulate",[s,node,gradient])
    s,node,gradient = f.block("copy",A("s","node","gradient"))
    copied = f.call("f64inplacead_gradient_copy",s,node,gradient,f.const(2))
    f.branch(f.op("compare.ne",copied,f.const(0)),"accumulate",[s,node,copied],"zero",[])
    s,node,gradient = f.block("accumulate",A("s","node","gradient"))
    f.ret(f.call("f64savedfix_accumulate_body",s,node,gradient))
    result(f,"yes",1); result(f,"zero",0); error(f,"bad",9); add(f)

    # Distinct add edges receive independent copies on their first leaf update.
    # Dense copies use copy_ semantics (Version one), including empty tensors;
    # later updates preserve the original bound gradient and bump it only once.
    f = F("add_leaf",A("s","leaf","gradient")); s,leaf,gradient = f.start
    bound = f.call("gradient_binding",s,leaf)
    f.branch(f.op("compare.eq",bound,f.const(0)),"copy",[s,leaf,gradient],"accumulate",[s,leaf,gradient])
    s,leaf,gradient = f.block("copy",A("s","leaf","gradient"))
    copied = f.call("f64inplacead_gradient_copy",s,leaf,gradient,f.const(1))
    f.branch(f.op("compare.ne",copied,f.const(0)),"accumulate",[s,leaf,copied],"zero",[])
    s,leaf,gradient = f.block("accumulate",A("s","leaf","gradient"))
    f.ret(f.call("f64savedfix_accumulate_body",s,leaf,gradient))
    result(f,"zero",0); add(f)

    f = F("computed_leaf",A("s","leaf","gradient")); s,leaf,gradient = f.start
    formatted = f.call("f64inplacead_gradient_layout",s,leaf,gradient)
    f.branch(f.op("compare.ne",formatted,f.const(0)),"accumulate",[s,leaf,formatted],"zero",[])
    s,leaf,gradient = f.block("accumulate",A("s","leaf","gradient"))
    f.ret(f.call("f64savedfix_accumulate_body",s,leaf,gradient))
    result(f,"zero",0); add(f)

    f = F("backward",A("s","node","seed","retain")); s,node,seed,retain = f.start
    good = f.own("node_valid",s,node)
    f.branch(f.op("compare.eq",good,f.const(1)),"seed_kind",[s,node,seed,retain],"bad",[s])
    s,node,seed,retain = f.block("seed_kind",A("s","node","seed","retain"))
    f.branch(f.op("compare.eq",seed,f.const(0)),"implicit",[s,node,seed,retain],"explicit",[s,node,seed,retain])
    s,node,seed,retain = f.block("implicit",A("s","node","seed","retain")); p = f.call("dptr",s,node)
    f.branch(f.op("compare.eq",f.load(s,p,8),f.const(1)),"preflight",[s,node,seed,retain],"shape",[s])
    s,node,seed,retain = f.block("explicit",A("s","node","seed","retain"))
    valid = f.call("valid",s,seed); shape = f.call("gradient_shape_matches",s,node,seed)
    f.branch(all_of(f,[f.op("compare.ne",valid,f.const(0)),f.op("compare.eq",shape,f.const(1))]),
             "preflight",[s,node,seed,retain],"shape",[s])
    s,node,seed,retain = f.block("preflight",A("s","node","seed","retain"))
    good = f.own("saved_check",s,node)
    f.branch(f.op("compare.eq",good,f.const(1)),"seed",[s,node,seed,retain],"zero",[])
    s,node,seed,retain = f.block("seed",A("s","node","seed","retain"))
    f.branch(f.op("compare.eq",seed,f.const(0)),"one",[s,node,retain],"retained",[s,node,seed,retain])
    s,node,retain = f.block("one",A("s","node","retain"))
    gradient = f.call("f64inplacead_gradient_copy",s,node,f.const(0),f.const(2))
    f.branch(f.op("compare.ne",gradient,f.const(0)),"retained",[s,node,gradient,retain],"zero",[])
    s,node,gradient,retain = f.block("retained",A("s","node","gradient","retain"))
    good = f.own("retain",s,node,gradient)
    f.branch(f.op("compare.eq",good,f.const(1)),"operation",[s,node,gradient,retain],"zero",[])
    s,node,gradient,retain = f.block("operation",A("s","node","gradient","retain")); p = f.call("dptr",s,node)
    op,left,right = f.load(s,p,40),f.load(s,p,48),f.load(s,p,56)
    f.branch(f.op("compare.eq",op,f.const(1)),"add",[s,node,gradient,retain,left,right],
             "mul_left",[s,node,gradient,retain,left,right])
    s,node,gradient,retain,left,right = f.block("add",A("s","node","gradient","retain","left","right"))
    f.branch(f.op("compare.eq",left,right),"add_shared",[s,node,gradient,retain,left],
             "add_left",[s,node,gradient,retain,left,right])
    s,node,gradient,retain,left = f.block("add_shared",A("s","node","gradient","retain","left"))
    summed = f.own("add_tensor",s,f.const(1),gradient,gradient)
    f.branch(f.op("compare.ne",summed,f.const(0)),"shared_leaf",[s,node,retain,left,summed],"zero",[])
    s,node,gradient,retain,left,right = f.block("add_left",A("s","node","gradient","retain","left","right"))
    good = f.own("add_leaf",s,left,gradient)
    f.branch(f.op("compare.eq",good,f.const(1)),"add_right",[s,node,gradient,retain,right],"zero",[])
    s,node,gradient,retain,right = f.block("add_right",A("s","node","gradient","retain","right"))
    good = f.own("add_leaf",s,right,gradient)
    f.branch(f.op("compare.eq",good,f.const(1)),"release",[s,node,retain],"zero",[])
    s,node,gradient,retain,left,right = f.block("mul_left",A("s","node","gradient","retain","left","right"))
    gl = f.own("multiply_tensor",s,f.const(3),gradient,right)
    f.branch(f.op("compare.ne",gl,f.const(0)),"mul_right",[s,node,gradient,retain,left,right,gl],"zero",[])
    s,node,gradient,retain,left,right,gl = f.block("mul_right",A("s","node","gradient","retain","left","right","gl"))
    gr = f.own("multiply_tensor",s,f.const(3),gradient,left)
    f.branch(f.op("compare.ne",gr,f.const(0)),"mul_kind",[s,node,retain,left,right,gl,gr],"zero",[])
    s,node,retain,left,right,gl,gr = f.block("mul_kind",A("s","node","retain","left","right","gl","gr"))
    f.branch(f.op("compare.eq",left,right),"mul_shared",[s,node,retain,left,gl,gr],
             "mul_acc_left",[s,node,retain,left,right,gl,gr])
    s,node,retain,left,gl,gr = f.block("mul_shared",A("s","node","retain","left","gl","gr"))
    summed = f.own("sum_computed",s,gl,gr)
    f.branch(f.op("compare.ne",summed,f.const(0)),"shared_leaf",[s,node,retain,left,summed],"zero",[])
    s,node,retain,left,gradient = f.block("shared_leaf",A("s","node","retain","left","gradient"))
    good = f.own("computed_leaf",s,left,gradient)
    f.branch(f.op("compare.eq",good,f.const(1)),"release",[s,node,retain],"zero",[])
    s,node,retain,left,right,gl,gr = f.block("mul_acc_left",A("s","node","retain","left","right","gl","gr"))
    good = f.own("computed_leaf",s,left,gl)
    f.branch(f.op("compare.eq",good,f.const(1)),"mul_acc_right",[s,node,retain,right,gr],"zero",[])
    s,node,retain,right,gr = f.block("mul_acc_right",A("s","node","retain","right","gr"))
    good = f.own("computed_leaf",s,right,gr)
    f.branch(f.op("compare.eq",good,f.const(1)),"release",[s,node,retain],"zero",[])
    s,node,retain = f.block("release",A("s","node","retain")); p = f.call("dptr",s,node)
    should_drop = all_of(f,[f.op("compare.eq",retain,f.const(0)),
                           f.op("compare.eq",f.load(s,p,40),f.const(3))])
    f.branch(should_drop,"drop",[s,node],"yes",[])
    s,node = f.block("drop",A("s","node"))
    f.ret(f.call("release_backward_saved",s,node))
    result(f,"yes",1); result(f,"zero",0); error(f,"bad",7); error(f,"shape",2); add(f)

    f = F("wrap_binary",A("s","operation","left","right")); s,operation,left,right = f.start
    valid = f.call("valid",s,left)
    f.branch(f.op("compare.ne",valid,f.const(0)),"right_valid",[s,operation,left,right],"zero",[])
    s,operation,left,right = f.block("right_valid",A("s","operation","left","right"))
    valid = f.call("valid",s,right)
    f.branch(f.op("compare.ne",valid,f.const(0)),"kind",[s,operation,left,right],"zero",[])
    s,operation,left,right = f.block("kind",A("s","operation","left","right"))
    lp,rp = f.call("dptr",s,left),f.call("dptr",s,right)
    checks = [any_of(f,[f.op("compare.eq",operation,f.const(v)) for v in (1,3)]),
              f.op("compare.eq",f.load(s,lp,576),f.const(4)),
              f.op("compare.eq",f.load(s,rp,576),f.const(4)),
              f.op("compare.eq",f.load(s,lp,32),f.const(1)),
              f.op("compare.eq",f.load(s,rp,32),f.const(1))]
    f.branch(all_of(f,checks),"left_admit",[s,operation,left,right],"previous",[s,operation,left,right])
    s,operation,left,right = f.block("left_admit",A("s","operation","left","right"))
    good = f.call("f64inplacead_leaf_valid",s,left)
    f.branch(f.op("compare.eq",good,f.const(1)),"right_admit",[s,operation,left,right],"previous",[s,operation,left,right])
    s,operation,left,right = f.block("right_admit",A("s","operation","left","right"))
    good = f.call("f64inplacead_leaf_valid",s,right)
    f.branch(f.op("compare.eq",good,f.const(1)),"shape",[s,operation,left,right],"previous",[s,operation,left,right])
    s,operation,left,right = f.block("shape",A("s","operation","left","right"))
    good = f.call("gradient_shape_matches",s,left,right)
    f.branch(f.op("compare.eq",good,f.const(1)),"compute",[s,operation,left,right],"previous",[s,operation,left,right])
    s,operation,left,right = f.block("compute",A("s","operation","left","right"))
    f.branch(f.op("compare.eq",operation,f.const(1)),"add",[s,operation,left,right],"multiply",[s,operation,left,right])
    s,operation,left,right = f.block("add",A("s","operation","left","right"))
    y = f.own("add_tensor",s,operation,left,right)
    f.jump("result",[s,operation,left,right,y])
    s,operation,left,right = f.block("multiply",A("s","operation","left","right"))
    y = f.own("multiply_tensor",s,operation,left,right)
    f.jump("result",[s,operation,left,right,y])
    s,operation,left,right,y = f.block("result",A("s","operation","left","right","y"))
    f.branch(f.op("compare.ne",y,f.const(0)),"record",[s,operation,left,right,y],"zero",[])
    s,operation,left,right,y = f.block("record",A("s","operation","left","right","y"))
    p = f.call("dptr",s,y); f.put(s,p,32,f.const(1))
    f.ret(f.call("f64inplacead_record",s,y,operation,left,right))
    s,operation,left,right = f.block("previous",A("s","operation","left","right"))
    f.ret(f.call(PREFIX+"previous_binary",s,operation,left,right))
    result(f,"zero",0); add(f,"binary")

    f = F("wrap_node_valid",A("s","node")); s,node = f.start
    good = f.call(PREFIX+"previous_f64ad_node_valid",s,node)
    f.branch(f.op("compare.eq",good,f.const(1)),"yes",[],"new",[s,node])
    s,node = f.block("new",A("s","node")); f.ret(f.own("node_valid",s,node))
    result(f,"yes",1); add(f,"f64ad_node_valid")

    f = F("wrap_backward",A("s","node","seed","retain")); s,node,seed,retain = f.start
    selected = f.own("node_valid",s,node)
    f.branch(f.op("compare.eq",selected,f.const(1)),"new",[s,node,seed,retain],"previous",[s,node,seed,retain])
    s,node,seed,retain = f.block("new",A("s","node","seed","retain"))
    f.ret(f.own("backward",s,node,seed,retain))
    s,node,seed,retain = f.block("previous",A("s","node","seed","retain"))
    f.ret(f.call(PREFIX+"previous_f64ad_backward",s,node,seed,retain)); add(f,"f64ad_backward")

    # Preserve a private new graph row only after the whole original incoming
    # census counts both actual parent edges. All other rows use the old body.
    f = F("wrap_tensor_row_release",A("s","node")); s,node = f.start
    selected = f.own("node_valid",s,node)
    f.branch(f.op("compare.eq",selected,f.const(1)),"private",[s,node],"previous",[s,node])
    s,node = f.block("private",A("s","node")); p = f.call("dptr",s,node)
    checks = [f.op("compare.eq",f.load(s,p,200),f.const(0)),
              f.op("compare.gt",f.load(s,p,208),f.const(0)),
              f.op("compare.eq",f.load(s,p,240),f.const(1)),
              f.op("compare.eq",f.load(s,p,304),f.const(1))]
    f.branch(all_of(f,checks),"census",[s,node],"previous",[s,node])
    s,node = f.block("census",A("s","node"))
    good = f.call("stridedchain2414_incoming_valid",s,node)
    f.branch(f.op("compare.eq",good,f.const(1)),"yes",[],"corrupt",[s])
    s,node = f.block("previous",A("s","node"))
    f.ret(f.call(PREFIX+"previous_tensor_row_release",s,node))
    result(f,"yes",1); error(f,"corrupt",9); add(f,"tensor_row_release")

    f = F("wrap_graph_node_release",A("s","node")); s,node = f.start
    selected = f.own("node_valid",s,node)
    f.branch(f.op("compare.eq",selected,f.const(1)),"ordered",[s,node],"previous",[s,node])
    s,node = f.block("ordered",A("s","node"))
    f.ret(f.call("tb221_graph_node_release_ordered",s,node))
    s,node = f.block("previous",A("s","node"))
    f.ret(f.call(PREFIX+"previous_dtype_original_graph_node_release",s,node)); add(f,"dtype_original_graph_node_release")

    need(set(replacements) == set(WRAPPED), "exact whole replacement inventory")
    for name in WRAPPED:
        alias = PREFIX+"previous_"+name
        need(alias not in old and alias not in added, "fresh original alias")
        added[alias] = old[name].replace(("fn "+name+"(").encode(),("fn "+alias+"(").encode(),1)
    source = parent
    for name in WRAPPED:
        need(source.count(old[name]) == 1, "one complete original body")
        source = source.replace(old[name],replacements[name],1)
    order = sorted(added)
    suffix = b"".join(added[n] for n in order)
    source += suffix
    restored = source[:-len(suffix)]
    for name in reversed(WRAPPED):
        alias = PREFIX+"previous_"+name
        original = added[alias].replace(("fn "+alias+"(").encode(),("fn "+name+"(").encode(),1)
        need(original == old[name], "complete old alias inverse")
        need(restored.count(replacements[name]) == 1, "one complete wrapper inverse")
        restored = restored.replace(replacements[name],original,1)
    need(restored == parent, "entire exact parent bytes restored")
    current = functions(source)
    need(len(current) == len(old)+len(added), "actual successor function census")
    need(all(current[n] == b for n,b in old.items() if n not in WRAPPED), "all other parent bodies unchanged")
    need(dsl_path.read_bytes() == dsl_raw, "whole DSL unchanged")
    kernels = b"".join(replacements[n] for n in WRAPPED)+suffix
    proof = {"schema": "heptatorch.f64-binary-ad.emission.v1", "parent": PARENT,
        "source": identity(source), "kernels": identity(kernels), "functions": len(current),
        "changed_functions": list(WRAPPED), "added_functions": order,
        "original_bodies": {n:identity(old[n]) for n in WRAPPED},
        "replacement_bodies": {n:identity(replacements[n]) for n in WRAPPED},
        "complete_parent_inverse": True, "all_other_original_functions_unchanged": True,
        "complete_native_derivations": derivations, "original_DSL": {"path":DSL, **DSL_IDENTITY},
        "public_command_bodies_unchanged": True,
        "scope": {"dtype": "F64", "operations": [1,3], "rank": [0,4], "max_elements": 256,
          "parents": "two owned direct requires_grad leaves with exactly equal shape; repeated parent allowed",
          "add_saved": "none", "multiply_saved": "both original parent Storage/Version snapshots",
          "gradient_layout": "original full copy/adoption contract with independent distinct-add copies",
          "shared_parent": "two retained graph edges; one final leaf accumulation",
          "broadcast": False, "general_nonleaf_parents": False},
        "native_executed": False, "Torch_executed": False, "runtime_qualified": False}
    return source,kernels,proof
