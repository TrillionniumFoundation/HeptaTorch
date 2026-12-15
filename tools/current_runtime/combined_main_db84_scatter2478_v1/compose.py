#!/usr/bin/env python3
"""Append the exact db84 strided patch to the isolated main689bc/root2474 merge.

This emits HIA source and checks complete source inverses. It never executes
the resulting image or transfers parent qualification.
"""
import argparse, hashlib, importlib.util, json, re
from pathlib import Path

PINS = {
 "prior": {"bytes":7710619,"sha256":"415e72d826897bae4f8a9653b814ddf6f7804e7519837c4dfd31d7e15d4448f9","git_blob_sha1":"a5d58285ecda69f62e5b20bc77b43374d783ec35"},
 "main_before":{"bytes":7477254,"sha256":"896cacbabece358c5d29f19b4e779f5ec45877cacedd846ca1c3dcbd419f00b3","git_blob_sha1":"dc6a12137cbe2d94b923fd9b7c8fa3547421c677"},
 "main_after":{"bytes":7488149,"sha256":"99e4dcf62a115bd1fc757d97c4250f712562e8f523f0a11d7cdb93724412bb5d","git_blob_sha1":"0610c8529ad6f9da8c17c501c4d198b64354ecd3"},
 "extension":{"bytes":7436812,"sha256":"08133c683273462ef095fa0bbdb82dbd076fa7a50527ba4eb4a9b2dae41dd892","git_blob_sha1":"bc4be021d402e40c36e74bd778346fd2c09c0ec4"},
 "base_composer":{"bytes":12005,"sha256":"4eb58c6c14ee77f4e6199b53cff5a805f042a5d1febc1c964d250c54b3e2a3fc","git_blob_sha1":"5b83714c62348973e60fb6811ce3336e50ab6109"},
 "prior_inverse":{"bytes":696198,"sha256":"d502c450e667d25b966f405232c1578f1b31c6ff13e3ea7a636aae33edbe647d","git_blob_sha1":"f7b8c4974d3388f417d522d7ae73a3f8fd28fb56"},
 "helper":{"bytes":9493,"sha256":"9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7","git_blob_sha1":"e9df6ff3ea4a94f1cdb9f5e5b68d72e64a8d2e56"}
}
CHANGED = ("strided60015_contribution", "strided60015_backward")
ADDED = ("stridedfix2398_obeys_contract", "stridedfix2398_clone_gradient",
         "stridedfix2398_previous_contribution", "stridedfix2398_previous_backward")
def need(v,m):
 if not v: raise ValueError(m)
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),
             git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def read(p,expected):
 a=p.lstat();need(p.is_file() and not p.is_symlink(),"ordinary input")
 b=p.read_bytes();z=p.lstat()
 need((a.st_dev,a.st_ino,a.st_mode,a.st_nlink,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==
      (z.st_dev,z.st_ino,z.st_mode,z.st_nlink,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"stable full input")
 need(pin(b)==expected,"complete input identity: "+str(p))
 return b
def load(p,name):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def jb(v):return (json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def compose(paths):
 raw={k:read(paths[k],v) for k,v in PINS.items()}
 h=load(paths["base_composer"],"fixed_2474_composer_helpers")
 typed=load(paths["helper"],"fixed_complete_source_checker")
 f={k:h.functions(raw[k]) for k in ("prior","main_before","main_after","extension")}
 p,old,new,root=(f[k] for k in ("prior","main_before","main_after","extension"))
 need([len(p),len(old),len(new),len(root)]==[2474,2394,2398,2393],"whole parent populations")
 need(tuple(n for n in old if old[n]!=new[n])==CHANGED,"exact two main patch replacements")
 need(tuple(n for n in new if n not in old)==ADDED,"exact four main patch additions")
 need(not set(ADDED)&set(p),"patch namespaces absent from entire integrated parent")
 for n in old: need(h.abi(old[n])==h.abi(new[n]),"all complete main ABI unchanged: "+n)
 for name,alias in zip(CHANGED,ADDED[2:]):
  need(new[alias]==h.renamed(old[name],name,alias),"entire previous function preserved as exact alias")
 need(all(p[n]==old[n] for n in CHANGED),"the earlier merge did not modify patch targets")
 patch_suffix=b"".join(new[n] for n in ADDED)
 inverse_main_patch=raw["main_after"][:-len(patch_suffix)]
 need(raw["main_after"].endswith(patch_suffix),"complete exact patch suffix")
 for n in reversed(CHANGED):inverse_main_patch=h.once(inverse_main_patch,new[n],old[n])
 need(inverse_main_patch==raw["main_before"],"whole fixed db84 patch inverse")
 product=raw["prior"]
 for n in CHANGED:product=h.once(product,old[n],new[n])
 product+=patch_suffix
 a=h.functions(product)
 need(len(a)==2478 and set(a)==set(p)|set(ADDED),"exact complete 2478 union")
 need([n for n in p if a[n]!=p[n]]==list(CHANGED),"2472 prior integrated bodies unchanged")
 need(all(a[n]==new[n] for n in ADDED),"all four added functions are exact upstream main bodies")
 need(h.external(a)==h.external(p)==h.external(new)==h.external(root),"whole unchanged external dependency set")
 for n in (*CHANGED,*ADDED):typed.check_function(n,a[n])
 for n in p:need(h.abi(p[n])==h.abi(a[n]),"all 2474 inherited ABI unchanged: "+n)
 for n,b in a.items():
  need(all(m[1].decode() in a or m[1].decode() in h.external(a)
           for m in h.CALL.finditer(b)),"all complete call sites bound")
 prior=product[:-len(patch_suffix)]
 for n in reversed(CHANGED):prior=h.once(prior,new[n],old[n])
 need(prior==raw["prior"],"complete prior2474 recovered including nonfunction source")
 inv=json.loads(raw["prior_inverse"])
 # Recover the entire current main2398 without using a parent count shortcut.
 recovered_main=product
 for n in reversed(inv["extension_added_order"]):
  recovered_main=h.once(recovered_main,p[n],b"")
 for edit in reversed(inv["main_replacements"]):
  recovered_main=h.once(recovered_main,edit["after"].encode(),edit["before"].encode())
 need(recovered_main==raw["main_after"],"complete current main2398 inverse including all nonfunction bytes")
 # Recover the entire root2393 through the explicit prior2474 inverse.
 recovered_root=prior
 for n in reversed(inv["main_added_order"]):
  recovered_root=h.once(recovered_root,inv["main_added_full"][n].encode(),b"")
 for n,edit in reversed(list(inv["main_ancestor_replacements"].items())):
  if n!="command":recovered_root=h.once(recovered_root,edit["after"].encode(),edit["before"].encode())
 rebase=inv["single_fallback_rebase"]
 recovered_root=h.once(recovered_root,rebase["after"].encode(),rebase["before"].encode())
 need(recovered_root==raw["extension"],"complete root2393 inverse including all nonfunction bytes")
 routes={str(op):h.route(a,op) for op in h.TARGETS}
 prior_routes={str(op):h.route(p,op) for op in h.TARGETS}
 need(routes==prior_routes,"all thirteen exact command spines and targets unchanged")
 for n,b in root.items():
  if n.startswith(("rankn_select_scatter60006_","rankn_slice_scatter60007_")):
   need(a[n]==b,"all sixdtype60006 and F3260007 bodies preserved")
 # Hold/audit code is exactly the previous reviewed integration.
 protected=[n for n in p if n.startswith("saved_adleaf60001_") or n in
            ("saved_release","so_audit_records","optimizer_audit")]
 need(all(a[n]==p[n] for n in protected),"every Saved function and three audit/release functions unchanged")
 for k,v in PINS.items():need(read(paths[k],v)==raw[k],"all original input bytes unchanged")
 qualification=dict(cold=None,ELF=None,native=None,pure=None,official=None,
                    original35=None,default_promotion=False)
 lock=dict(schema="heptatorch.maindb84-combined2478.source-lock.v1",
           fixed_main_commit="db84d06c698634ee7a1939068582ecfb0fe1d2b5",
           original_fixed_main_commit="689bc38ec08b911f6a2d8569a60ce26cd173d7ca",
           parents=PINS,composer=pin(Path(__file__).read_bytes()),product=pin(product),
           functions=2478,qualification=qualification)
 inverse=dict(schema="heptatorch.maindb84-combined2478.whole-inverse.v1",
    prior2474_complete_inverse=inv,
    patch_replacements={n:dict(before=old[n].decode(),after=new[n].decode(),
                             before_pin=pin(old[n]),after_pin=pin(new[n])) for n in CHANGED},
    patch_additions_order=list(ADDED),patch_additions_full={n:new[n].decode() for n in ADDED},
    whole_prior_recovered=pin(prior),whole_current_main_recovered=pin(recovered_main),
    whole_root_recovered=pin(recovered_root),whole_unpatched_main_recovered=pin(inverse_main_patch))
 report=dict(schema="heptatorch.maindb84-combined2478.source-report.v1",
    status="PASS_COMPLETE_TWO_PARENT_SOURCE_WITH_EXACT_DB84_PATCH",
    parents=PINS,source=pin(product),functions=2478,previous_integrated_functions=2474,
    current_main_functions=2398,root_functions=2393,
    prior_functions_unchanged=2472,patch_replacements=list(CHANGED),patch_added=list(ADDED),
    all_inherited_abis_equal=True,complete_prior_inverse=True,
    complete_current_main_inverse=True,complete_root_inverse=True,
    complete_unpatched_main_inverse=True,router_paths=routes,
    all_function_pins={n:pin(b) for n,b in a.items()},
    all_function_abis={n:h.abi(b) for n,b in a.items()},
    full_call_graph={n:sorted(set(x[1].decode() for x in h.CALL.finditer(b))) for n,b in a.items()},
    external_dependencies=h.external(a),protected_saved_functions={n:pin(a[n]) for n in protected},
    qualification=qualification,
    limits=dict(block_parameters=16,results=3,objects=64,link_input_bytes=33554432,
                image_bytes=16777216,stack_path_bytes=8384512),
    semantic_scope=[
      "Exact main db84 native first-gradient layout contract and pure-geometry mutation patch; no qualification transferred",
      "F32 rank5..64 direct contiguous leaf only; chained AD, higher order and additional dtype domains remain open",
      "Saved60001 rank0..4 F32 leaf original domain and stale checks unchanged",
      "Sixdtype60006 and F3260007 bodies and domain guards unchanged",
      "New shared Owner lifecycle and all previous gates require this image's actual execution"])
 return product,inverse,lock,report
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 for name in PINS:parser.add_argument("--"+name.replace("_","-"),type=Path,required=True)
 parser.add_argument("--output",type=Path,required=True)
 args=parser.parse_args();paths={name:getattr(args,name) for name in PINS}
 source,inverse,lock,report=compose(paths);args.output.mkdir(parents=True,exist_ok=False)
 files={}
 for name,body in (("aggregate.hepta",source),("whole-inverse.json",jb(inverse)),
                   ("source-lock.json",jb(lock)),("source-report.json",jb(report))):
  with (args.output/name).open("xb") as stream:stream.write(body)
  files[name]=pin(body)
 print(json.dumps(dict(status=report["status"],functions=2478,files=files,
                       qualification=lock["qualification"]),sort_keys=True))
if __name__=="__main__":main()
