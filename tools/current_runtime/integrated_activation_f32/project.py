#!/usr/bin/env python3
"""Integrate exact Softplus1020, SiLU-FMA1015 and Leaky-layout1010 source bodies."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import subprocess
import sys

HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
ROOT=RUNTIME.parents[1]
PARENT="241bdef757c0a1c7785c841ec648190a4d8f779bbb18f13231c55051b71234dc"
CANONICAL1009="5bdff662d4e4b77d360f67c8e634d1c09430b42748c1a18924e31a21bb3acec7"
FIXED858="6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
FUNCTIONS=1027
ENVELOPE=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
BINDINGS={
 "softplus":dict(folder="softplus_cpu_f32",project="e262028e3ad5aa888c46b46ad14f0db1dd425c0ac9725d5fde8558e58a173a11",
  contract="e526e5bc88b2a5fdea35730d0358e73b4225a8a46d6c17b9ccd81f43039d12ce",source=PARENT,functions=1020),
 "silu":dict(folder="silu_fma_f32",project="e7aa0e39b2b6f7e92f8d247864f537f4c1ffad448ac91f5ef26a8690b51ea690",
  contract="acb1bd5cf82eeb28fd6d9ece3e7e78fe1eeef502697876f92b20538ecf5f990a",
  source="a40ce0d133c76ef6c6bab7ed619dedb757504d06930380eb773382eabc0f6dc2",functions=1015),
 "leaky":dict(folder="parameterized_leaky_relu_layout_f32",project="408be196e64b9ab753a3c9a1395a831d0e4f41476b839cab9277e26fa645a209",
  contract="bf78318cffc10f16b695440f1ad769bd9a18deca8dea841c66b23c5a112aae6e",
  source="0f6a71e96a2b63f27f59d56b96167e2807307573cd987a4ab52c8842e9203ea2",functions=1010)}
CHANGED={"unary","partial_apply_node","record_body","gradient_direct",
         "to_original_incoming_describe","scalar_previous_incoming_mark_preserve_targets"}
ADDED=("silu_previous_unary","silu_previous_apply_node","native_f32_silu","native_f32_silu_word",
       "native_f32_silu_backward","native_f32_silu_backward_word","native_parameterized_leaky_incoming_layout")
LOCAL=("project.py","source_controls.py","build_pair.py","seal.py","README.md","oracle-contract.json")
_MODULES={}


def sha(raw):return hashlib.sha256(raw).hexdigest()


def need(value,message):
    if not value:raise ValueError("integrated activations source: "+message)


def read(path,expected=None):
    path=Path(path);before=path.lstat()
    need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode)
         and before.st_nlink==1,"canonical complete single-link source "+str(path))
    raw=path.read_bytes();after=path.lstat()
    identity=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(identity(before)==identity(after),"complete input unchanged while reading")
    need(expected is None or sha(raw)==expected,"full source identity "+str(path))
    return raw


def module(key):
    binding=BINDINGS[key];path=RUNTIME/binding["folder"]/"project.py"
    raw=read(path,binding["project"])
    read(path.with_name("source-contract.json"),binding["contract"])
    if key not in _MODULES:
        spec=importlib.util.spec_from_file_location("integrated_activations_exact_"+key,path)
        value=importlib.util.module_from_spec(spec);sys.modules[spec.name]=value
        exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
        _MODULES[key]=value
    return _MODULES[key]


def bodies(raw):return module("softplus").bodies(raw)


def once(raw,before,after):
    need(before and before!=after and raw.count(before)==1,"one complete declared source splice")
    return raw.replace(before,after,1)


def components(parent):
    need(sha(parent)==PARENT,"entire frozen Softplus1020 parent")
    soft,silu,leaky=(module(key) for key in ("softplus","silu","leaky"))
    original=soft.base().recover_parent(soft.recover_parent(parent))
    need(sha(original)==CANONICAL1009 and len(bodies(original))==1009,"one exact shared1009 ancestor")
    layout=silu.base();initial=layout.base()
    silu_source=silu.apply_extension(layout.apply_extension(initial.apply_extension(original)))
    leaky_source=leaky.apply_extension(original)
    results=dict(softplus=parent,silu=silu_source,leaky=leaky_source)
    for key,raw in results.items():
        need(sha(raw)==BINDINGS[key]["source"] and len(bodies(raw))==BINDINGS[key]["functions"],
             "all bytes and functions of exact component "+key)
    need(leaky.recover_parent(leaky_source)==original and
         initial.recover_parent(layout.recover_parent(silu.recover_parent(silu_source)))==original,
         "both independently recovered1009 ancestors are byte-identical")
    return original,results


def shared_sites():
    soft=module("softplus").base()
    layout=module("silu").base();initial=layout.base();leaky=module("leaky")
    sites=[]
    need(len(soft.HOOKS)==len(initial.HOOKS)==3,"all three original graph ownership sites")
    for soft_hook,silu_hook in zip(soft.HOOKS,initial.HOOKS):
        name,before,operation,soft_ending=soft_hook
        other,old,operand,silu_ending=silu_hook
        need((name,before,operation)==(other,old,operand),"same exact original1009 hook and operation")
        after=initial.addition(operation,silu_ending)
        after=once(after,b"bool.or(shrink_activation_or_previous,silu_selected)",
                   b"bool.or(softplus_or_previous,silu_selected)")
        sites.append((name,soft_ending,after))
    old=leaky.HOOK_BEFORE
    need(old==layout.DESCRIBE_BEFORE,"same complete original layout routing branch")
    silu_branch=b"  branch silu_or_elu_layout elu_layout(v0,v1) elu_passthrough(v0,v1,v2,v3,v8,v11,v33)\n"
    need(layout.DESCRIBE_AFTER.endswith(silu_branch),"complete original incoming-first SiLU prefix")
    prefix=layout.DESCRIBE_AFTER[:-len(silu_branch)]
    leaky_branch=once(leaky.HOOK_AFTER,
        b"leaky_existing(v0,v1,v2,v3,v8,v11,v33,elu_graph_match)",
        b"leaky_existing(v0,v1,v2,v3,v8,v11,v33,silu_or_elu_layout)")
    sites.append(("to_original_incoming_describe",old,prefix+leaky_branch))
    old_reserve=b"  v63:bool = bool.or(elu_preserve_previous,softplus_preserve_or_elu)\n"
    need(any(name=="scalar_previous_incoming_mark_preserve_targets" and after.endswith(old_reserve)
             for name,before,after in soft.EXTRA_HOOKS),"original Softplus reservation leaf remains exact")
    silu_reserve=once(layout.RESERVE_AFTER,
        b"bool.or(elu_preserve_previous,elu_preserve_selected)",
        b"bool.or(elu_preserve_previous,softplus_preserve_or_elu)")
    silu_last=b"  v63:bool = bool.or(silu_preserve_previous,silu_preserve_selected)\n"
    need(silu_reserve.endswith(silu_last),"complete original SiLU reservation ending")
    leaky_reserve=once(leaky.RESERVE_AFTER,
        b"bool.or(elu_preserve_previous,elu_preserve_selected)",
        b"bool.or(silu_preserve_previous,silu_preserve_selected)")
    sites.append(("scalar_previous_incoming_mark_preserve_targets",old_reserve,
                  silu_reserve[:-len(silu_last)]+leaky_reserve))
    return sites


def construct(parent):
    original,parts=components(parent)
    old=bodies(parent);silu=bodies(parts["silu"]);leaky=bodies(parts["leaky"])
    need(ENVELOPE+b"".join(old.values())==parent and len(old)==1020 and not set(old)&set(ADDED),
         "complete original order and unused private component names")
    need(old["unary"]==bodies(original)["unary"],"Softplus leaves the original outer unary unchanged")
    rows=dict(old)
    rows["unary"]=silu["unary"]
    rows["partial_apply_node"]=silu["partial_apply_node"]
    for name,before,after in shared_sites():rows[name]=once(rows[name],before,after)
    for name in ADDED:
        if name=="silu_previous_apply_node":
            rows[name]=once(old["partial_apply_node"],b"fn partial_apply_node(",
                           b"fn silu_previous_apply_node(")
        elif name=="native_parameterized_leaky_incoming_layout":rows[name]=leaky[name]
        else:rows[name]=silu[name]
    need(rows["silu_previous_unary"]==once(old["unary"],b"fn unary(",b"fn silu_previous_unary("),
         "entire original outer unary copied without changing any statement")
    candidate=ENVELOPE+b"".join(rows.values())
    need(list(rows)==list(old)+list(ADDED) and len(rows)==FUNCTIONS
         and {name for name in old if rows[name]!=old[name]}==CHANGED,
         "exact six integrated hooks, seven appended bodies and all1014 unchanged parent bodies")
    parser=module("softplus").base()
    need(parser.calls(candidate)-rows.keys()==parser.calls(parent)-old.keys(),
         "unchanged complete native external-call domain")
    need(all(parser.calls(rows[name])<=rows.keys() for name in ADDED),
         "all added native calls resolve without fallback")
    return candidate


def recover_parent(candidate):
    rows=bodies(candidate)
    need(len(rows)==FUNCTIONS and tuple(list(rows)[-len(ADDED):])==ADDED,
         "complete candidate census and exact appended function order")
    original_unary=once(rows["silu_previous_unary"],b"fn silu_previous_unary(",b"fn unary(")
    original_apply=once(rows["silu_previous_apply_node"],b"fn silu_previous_apply_node(",b"fn partial_apply_node(")
    parent_rows={name:raw for name,raw in rows.items() if name not in ADDED}
    parent_rows["unary"]=original_unary;parent_rows["partial_apply_node"]=original_apply
    for name,before,after in reversed(shared_sites()):
        parent_rows[name]=once(parent_rows[name],after,before)
    parent=ENVELOPE+b"".join(parent_rows.values())
    need(sha(parent)==PARENT and construct(parent)==candidate,
         "every original1020 byte and independently reconstructed integrated candidate")
    return parent


def contract():
    need(__debug__ and not sys.flags.optimize,"all source assertions remain enabled")
    value=json.loads(read(HERE/"source-contract.json"))
    need(value["schema"]=="heptatorch.integrated-activations-f32.source-contract.v1"
         and value["parent_source_sha256"]==PARENT and value["parent_functions"]==1020
         and value["functions"]==FUNCTIONS and value["components"]==BINDINGS
         and value["changed_functions"]==sorted(CHANGED) and value["added_functions"]==list(ADDED)
         and set(value["local_inputs"])==set(LOCAL),"exact complete integration source contract")
    return value


def verify_inputs(repository=ROOT):
    need(repository==ROOT,"one physical repository")
    watched={}
    for key,binding in BINDINGS.items():
        parent=module(key)
        for path,raw in parent.verify_inputs().items():
            need(path not in watched or watched[path]==raw,"one full byte identity for each inherited input")
            watched[path]=raw
        for name,digest in (("project.py",binding["project"]),("source-contract.json",binding["contract"])):
            path=RUNTIME/binding["folder"]/name
            raw=read(path,digest);need(path not in watched or watched[path]==raw,"exact original component pin")
            watched[path]=raw
    locked=contract()
    for name,digest in locked["local_inputs"].items():watched[HERE/name]=read(HERE/name,digest)
    watched[HERE/"source-contract.json"]=read(HERE/"source-contract.json")
    return watched


def apply_extension(parent):
    candidate=construct(parent)
    need(sha(candidate)==contract()["source_sha256"],"entire sealed integrated source")
    return candidate


def verify_parent(parent,candidate):
    need(construct(parent)==candidate and recover_parent(candidate)==parent,
         "independent complete forward and inverse integration")
    original,parts=components(parent)
    old,actual=bodies(parent),bodies(candidate)
    need(sha(candidate)==contract()["source_sha256"],"sealed full candidate identity")
    return dict(schema="heptatorch.integrated-activations-f32.source-proof.v1",status="PASS_SOURCE_ONLY",
        parent_source_sha256=PARENT,source_sha256=sha(candidate),functions=FUNCTIONS,
        parent_functions=1020,original_functions_unchanged=1014,
        changed_functions=sorted(CHANGED),added_functions=list(ADDED),
        changed_original_function_sha256={name:sha(old[name]) for name in sorted(CHANGED)},
        changed_integrated_function_sha256={name:sha(actual[name]) for name in sorted(CHANGED)},
        added_function_sha256={name:sha(actual[name]) for name in ADDED},
        complete_parent_byte_inverse=True,complete_original_function_order_preserved=True,
        component_source_sha256={key:sha(raw) for key,raw in parts.items()},
        shared1009_source_sha256=sha(original),
        exact_component_math_bodies_preserved=True,exact_softplus_math_bodies_preserved=True,
        partial_apply_wrapper_order=[69,70,"unchanged_original1009"],
        owned_contribution_layout=dict(ELU66=["incoming_gradient","saved_input"],
          Softplus70=["incoming_gradient","saved_input"],SiLU69=["incoming_gradient","saved_input"],
          LeakyReLU62=["saved_input","incoming_gradient"]),
        all_original_epoch_live_nonempty_parent_guards_preserved=True,
        numerical_qualification_transferred=False,historical_native_PASS_transferred=False,
        native_execution_performed=False,full_pytorch_rewrite_complete=False)


def project(fixed858):
    need(sha(fixed858)==FIXED858,"complete original fixed858 source")
    return apply_extension(module("softplus").project(fixed858))


def verify_complete(fixed858,candidate):
    parent=recover_parent(candidate)
    original,parts=components(parent)
    proofs={key:module(key).verify_complete(fixed858,raw) for key,raw in parts.items()}
    need(all(proof["complete_source_inverse_chain_verified"] for proof in proofs.values()),
         "all three full original858 component chains")
    result=verify_parent(parent,candidate)
    result.update(component_source_proofs=proofs,complete_source_inverse_chain_verified=True)
    return result


def verify_source(candidate,bind):
    watched=verify_inputs()
    for path,raw in watched.items():need(bind(path,sha(raw))==raw,"complete physically bound integration inputs")
    parent=recover_parent(candidate);original,parts=components(parent)
    canonical=None;proofs={}
    for key,raw in parts.items():
        old,proof=module(key).verify_source(raw,bind)
        need(proof["whole_actual_to_original800_source_chain_verified"]
             and proof["source_sha256"]==BINDINGS[key]["source"],"complete component-to-original800 inverse")
        need(canonical is None or canonical==old,"same complete original800 recovered by every component")
        canonical=old;proofs[key]=proof
    result=verify_parent(parent,candidate)
    for path,raw in watched.items():need(read(path)==bind(path,sha(raw))==raw,"all complete inputs unchanged")
    result.update(component_source_proofs=proofs,whole_actual_to_original800_source_chain_verified=True,
                  canonical800_source_sha256=sha(canonical))
    return canonical,result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source","fixed858-source","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    watched=verify_inputs()
    parent=read(args.parent_source.resolve(strict=True),PARENT)
    fixed=read(args.fixed858_source.resolve(strict=True),FIXED858)
    candidate=apply_extension(parent);proof=verify_complete(fixed,candidate)
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"aggregate.hepta").write_bytes(candidate)
    (args.output/"projection.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
    subprocess.run([sys.executable,"-I","-S","-B",str(RUNTIME/"partition.py"),
        "--runtime",str(args.output/"aggregate.hepta"),"--name","integrated-activations-f32",
        "--prefix","activations1027","--output",str(args.output/"source")],check=True)
    need(all(read(path)==raw for path,raw in watched.items()),"all integration inputs unchanged")
    print(json.dumps(dict(status=proof["status"],source_sha256=sha(candidate),functions=FUNCTIONS)),flush=True)


if __name__=="__main__":main()
