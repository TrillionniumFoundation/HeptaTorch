#!/usr/bin/env python3
"""Restore direct-leaf F64 elementary AD while preserving the complete current3070 runtime."""
import hashlib
import json
from pathlib import Path
import re

PARENT = {"bytes":10069571,"sha256":"f885d6362c2b5c04b160a857ce161b132f91d32d71b479e28daefeeb1dbd6007"}
PREFIX = "f64inplacead_"
WRAPPED = ("unary","binary","f64ad_node_valid","f64ad_chain_check","f64ad_step",
           "f64ad_accumulate","typedclone2711_previous_tensor_row_release")
FUNCTION = re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
BASIS = {
 "compose.py":{"bytes":14851,"sha256":"d2f5436e7623db1a53f5ab67a2906547386e33b33d5fe33058aa126bce049be5"},
 "emit.py":{"bytes":28937,"sha256":"9747dba81db9727750dd923c2b27147722c0f371d393f8a535d3766fd5c6cb5b"},
 "kernels.hepta":{"bytes":69926,"sha256":"9868c68b1d69612c04a9c6189d827b9c27df9aee72f588d41cce83e1c3831351"},
 "emission.json":{"bytes":10365,"sha256":"ba85fb36b759c8bfbf04976b51d09ead09afb5fb21402d14e0c858f5f2e189fd"},
 "clone-kernels.hepta":{"bytes":108357,"sha256":"f61ba3efa76afa054707dd7bc56324dafc36d87b7a46cf43401b761d3ea4596c"}}
HELPERS = ("constant_valid","gradient_layout","multiply_tensor","node_valid","record",
           "saved_check","step","unary_tensor","unary_value")
COPIES = ("leaf_valid","contract_matches","gradient_copy")
REMAP = {
 "f64clone_leaf_valid":"f64inplacead_leaf_valid",
 "f64clone_contract_matches":"f64inplacead_contract_matches",
 "f64clone_gradient_copy":"f64inplacead_gradient_copy",
 "f64clone_previous_f64ad_node_valid":"f64mmad2806_previous_f64ad_node_valid"}

def need(value,message):
    if not value: raise ValueError(message)
def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def functions(raw):
    matches=list(FUNCTION.finditer(raw))
    result={m[1].decode():m[0] for m in matches}
    need(len(result)==len(matches)==len(re.findall(rb"^fn ",raw,re.M)),"complete unique HIA body census")
    return result
def rename(body,old,new):
    before=("fn "+old+"(").encode(); after=("fn "+new+"(").encode()
    need(body.count(before)==1 and before!=after and after not in body,"single complete declaration alias")
    return body.replace(before,after,1)
def edit(body,changes):
    original=body; rows=[]
    for old,new,count in changes:
        old=old.encode() if isinstance(old,str) else old
        new=new.encode() if isinstance(new,str) else new
        need(old!=new and body.count(old)==count and new not in body,"exact counted complete-body edit")
        body=body.replace(old,new)
        rows.append({"before":old.decode(),"after":new.decode(),"occurrences":count})
    reversed_body=body
    for row in reversed(rows):
        old,new=row["before"].encode(),row["after"].encode()
        need(reversed_body.count(new)==row["occurrences"],"unique whole-body inverse")
        reversed_body=reversed_body.replace(new,old)
    need(reversed_body==original,"all bytes of original body recovered")
    return body,rows
def remap(body):
    changes=[]
    for old,new in REMAP.items():
        token=('{"function":"'+old+'"}').encode()
        count=body.count(token)
        if count: changes.append((token,('{"function":"'+new+'"}').encode(),count))
    return edit(body,changes)

def derive(old,basis):
    """Return replacements/additions guarded against all complete borrowed current bodies."""
    basis=Path(basis)
    original_files={name:(basis/name).read_bytes() for name in BASIS}
    need(all(pin(original_files[n])==p for n,p in BASIS.items()),"whole immutable historical elementary/clone sources")
    donor=functions(original_files["kernels.hepta"])
    clone=functions(original_files["clone-kernels.hepta"])
    emission=json.loads(original_files["emission.json"])
    need(not any(n.startswith(PREFIX) for n in old),"fresh private namespace")
    need(set(WRAPPED)<=set(old),"all complete current fallback bodies")
    dependencies={}
    def borrowed(name):
        need(name in old,"complete current native dependency "+name)
        dependencies[name]=pin(old[name])
        return old[name]
    historical=clone["f64clone_previous_f64ad_node_valid"]
    renamed=rename(historical,"f64clone_previous_f64ad_node_valid",
                   "f64mmad2806_previous_f64ad_node_valid")
    need(renamed==borrowed("f64mmad2806_previous_f64ad_node_valid"),
         "entire historical leaf/unary validator equals current retained validator except declaration")
    derivations={r["emitted_name"]:r for r in emission["complete_native_derivations"]}
    native_derivations=[]
    for name in ("multiply_tensor","unary_tensor","record"):
        name=PREFIX+name; row=derivations[name]
        before=borrowed(row["original_name"])
        need(pin(before)==row["original"],"entire unchanged native arithmetic/record basis "+row["original_name"])
        rebuilt,steps=edit(before,[(x["before"],x["after"],x["occurrences"]) for x in row["edits"]])
        need(rebuilt==donor[name],"entire historical finite arithmetic/record regenerated from current body")
        native_derivations.append({"name":name,"original":pin(before),"emitted":pin(rebuilt),
                                   "complete_original_inverse":True,"edits":steps})
    additions={}; replacements={}; rewrites=[]
    for short in HELPERS:
        name=PREFIX+short; body,steps=remap(donor[name])
        need(name not in old and name not in additions,"fresh elementary helper")
        additions[name]=body
        rewrites.append({"origin":"elementary/kernels.hepta","name":name,"original":pin(donor[name]),
                         "emitted":pin(body),"edits":steps,"complete_inverse":True})
    for short in COPIES:
        name=PREFIX+short; before=clone["f64clone_"+short]
        body=rename(before,"f64clone_"+short,name); body,steps=remap(body)
        additions[name]=body
        rewrites.append({"origin":"clone/kernels.hepta","name":name,"original":pin(before),
                         "emitted":pin(body),"declaration_only_rename":["f64clone_"+short,name],
                         "edits":steps,"complete_inverse":True})
    for name in ("unary","binary","f64ad_node_valid","f64ad_step","f64ad_accumulate"):
        body,steps=remap(donor[name]); replacements[name]=body
        rewrites.append({"origin":"elementary/kernels.hepta","name":name,"original":pin(donor[name]),
                         "emitted":pin(body),"edits":steps,"complete_inverse":True})

    chain_before="  branch cl_selected clone_edge(cl_s,cl_p) unary_saved(cl_s,cl_node,cl_p,cl_op)\n"
    chain_after="""  branch cl_selected clone_edge(cl_s,cl_p) f64inplacead_edge(cl_s,cl_node,cl_p,cl_op)
block f64inplacead_edge(fi_s:mutbuf,fi_node:u64,fi_p:u64,fi_op:u64)
  fi_three:u64 = const() {"value":3}
  fi_six:u64 = const() {"value":6}
  fi_square:u64 = const() {"value":51}
  fi_mul:bool = compare.eq(fi_op,fi_three)
  fi_neg:bool = compare.eq(fi_op,fi_six)
  fi_sq:bool = compare.eq(fi_op,fi_square)
  fi_first:bool = bool.or(fi_mul,fi_neg)
  fi_selected:bool = bool.or(fi_first,fi_sq)
  branch fi_selected f64inplacead_saved(fi_s,fi_node,fi_p) unary_saved(fi_s,fi_node,fi_p,fi_op)
block f64inplacead_saved(fs_s:mutbuf,fs_node:u64,fs_p:u64)
  fs_good:u64 = call(fs_s,fs_node) {"function":"f64inplacead_saved_check"}
  fs_one:u64 = const() {"value":1}
  fs_ok:bool = compare.eq(fs_good,fs_one)
  branch fs_ok clone_edge(fs_s,fs_p) zero()
"""
    body,steps=edit(borrowed("f64ad_chain_check"),[(chain_before,chain_after,1)])
    replacements["f64ad_chain_check"]=body
    rewrites.append({"origin":"entire-current-parent","name":"f64ad_chain_check",
                     "original":pin(old["f64ad_chain_check"]),"emitted":pin(body),
                     "edits":steps,"complete_inverse":True})
    release_before="  supported_kind:bool = bool.or(unary_selected,matmul_or_clone)\n"
    release_after="""  f64inplacead_old_supported:bool = bool.or(unary_selected,matmul_or_clone)
  f64inplacead_three:u64 = const() {"value":3}
  f64inplacead_six:u64 = const() {"value":6}
  f64inplacead_square:u64 = const() {"value":51}
  f64inplacead_mul:bool = compare.eq(v16,f64inplacead_three)
  f64inplacead_neg:bool = compare.eq(v16,f64inplacead_six)
  f64inplacead_sq:bool = compare.eq(v16,f64inplacead_square)
  f64inplacead_first:bool = bool.or(f64inplacead_mul,f64inplacead_neg)
  f64inplacead_selected:bool = bool.or(f64inplacead_first,f64inplacead_sq)
  supported_kind:bool = bool.or(f64inplacead_old_supported,f64inplacead_selected)
"""
    name="typedclone2711_previous_tensor_row_release"
    body,steps=edit(borrowed(name),[(release_before,release_after,1)])
    replacements[name]=body
    rewrites.append({"origin":"entire-current-parent","name":name,"original":pin(old[name]),
                     "emitted":pin(body),"edits":steps,"complete_inverse":True})
    need(set(replacements)==set(WRAPPED),"all and only seven complete replacements")
    for name in WRAPPED:
        alias=PREFIX+"previous_"+name
        need(alias not in old and alias not in additions,"fresh full current fallback alias")
        additions[alias]=rename(old[name],name,alias)
        need(rename(additions[alias],alias,name)==old[name],"whole current original alias inverse")
    need(len(additions)==19,"nine elementary helpers, three layout/leaf helpers and seven complete fallbacks")
    need(all((basis/n).read_bytes()==raw for n,raw in original_files.items()),"all complete donor inputs unchanged")
    return replacements,additions,{"historical_sources":BASIS,
        "historical_leaf_validator_whole_current_equivalence":True,
        "native_arithmetic_and_record_complete_derivations":native_derivations,
        "complete_native_rewrites":rewrites,"whole_current_borrowed_bodies":dependencies}

def compose(parent,basis):
    need(pin(parent)==PARENT,"exact complete current3070 input")
    old=functions(parent); need(len(old)==3070,"entire current3070 function count")
    replacements,added,proof=derive(old,basis)
    source=parent
    for name in WRAPPED:
        need(source.count(old[name])==1,"one whole current body replacement")
        source=source.replace(old[name],replacements[name],1)
    order=sorted(added); suffix=b"".join(added[n] for n in order)
    source+=suffix
    restored=source[:-len(suffix)]
    for name in reversed(WRAPPED):
        alias=PREFIX+"previous_"+name
        original=rename(added[alias],alias,name)
        need(restored.count(replacements[name])==1,"unique whole inverse body")
        restored=restored.replace(replacements[name],original,1)
    need(restored==parent,"entire current3070 byte-for-byte inverse, including separators")
    after=functions(source)
    need(len(after)==3089 and set(after)==set(old)|set(added),"complete successor definition census")
    unchanged={n:pin(b) for n,b in old.items() if n not in WRAPPED}
    need(all(after[n]==old[n] for n in unchanged),"all other3063 whole original functions unchanged")
    proof.update({"schema":"heptatorch.current3070-f64-elementary.graft.v1",
       "parent":pin(parent),"source":pin(source),"functions":len(after),
       "changed_functions":list(WRAPPED),"added_functions":order,
       "original_bodies":{n:pin(old[n]) for n in WRAPPED},
       "replacement_bodies":{n:pin(replacements[n]) for n in WRAPPED},
       "all_other3063_original_functions":unchanged,
       "complete_parent_inverse":True,"all_current_half_functions_unchanged":True,
       "current_matmul_clone_and_unary12to15_fallbacks_preserved":True,
       "scope":{"dtype":"F64","rank_min":0,"rank_max":4,"max_elements":256,
                "inputs":"owned direct requires_grad leaf",
                "unary_operations":[6,16],
                "multiplication":"AD leaf times owned noAD scalar constant",
                "saved":{"neg":"none","square":"input","multiply":"right constant"}},
       "native_executed":False,"runtime_qualified":False,
       "prior_numerical_qualification_transferred":False})
    return source,proof
