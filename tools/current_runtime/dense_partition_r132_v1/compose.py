#!/usr/bin/env python3
"""Derive exact-limit HIA partitioning from the complete sealed partitioner."""
import argparse, ast, hashlib, importlib.util, json, stat, sys, types
from pathlib import Path
HERE = Path(__file__).resolve().parent
PARENT = {"bytes":10890086,"sha256":"bc040a9fe493c4e3ac94d959a82414c1f0df10f0efb9df39954e16465eae7548"}
PARTITION = "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py"
def require(ok, message):
    if not ok: raise ValueError(message)
def pin(raw): return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
def read(p):
    p = Path(p); a = p.lstat()
    require(stat.S_ISREG(a.st_mode) and a.st_nlink == 1 and not p.is_symlink(), "regular unique input: "+str(p))
    raw = p.read_bytes(); b = p.lstat()
    require(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")), "changed input: "+str(p))
    return raw
def js(value): return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(p, raw):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f: f.write(raw)
    p.chmod(0o644)
def load_module(path, name):
    spec=importlib.util.spec_from_file_location(name,path); obj=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj); return obj
def main():
    require(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated producer")
    ap=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    ap.add_argument("--parent",type=Path,required=True)
    ap.add_argument("--builder-root",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args(); out=a.output.resolve(); out.mkdir(parents=True,exist_ok=False)
    index_raw=read(HERE/"source-index.json"); index=json.loads(index_raw)
    require(set(p.name for p in HERE.iterdir())==set(index["files"])|{"source-index.json"},"complete source package census")
    source_inputs={}
    for name,want in index["files"].items():
        raw=read(HERE/name); require(pin(raw)==want,"source package pin: "+name); source_inputs[name]=raw
        if name.endswith(".py"): ast.parse(raw)
    old=source_inputs["original-partition.py"]; new=source_inputs["partition_portable.py"]
    inv=json.loads(source_inputs["partition-inverse.json"])
    require(pin(old)==inv["original"] and pin(new)==inv["generated"],"whole partition identities")
    reverted=new
    for row in reversed(inv["edits"]):
        at=row["offset"]; before=row["before"].encode(); after=row["after"].encode()
        require(reverted[at:at+len(after)]==after,"inverse offset mismatch")
        reverted=reverted[:at]+before+reverted[at+len(after):]
    require(reverted==old and inv["whole_original_inverse"],"complete original partition inverse")
    old_ast,new_ast=ast.parse(old),ast.parse(new)
    def outside_partition(tree):
        tree.body=[n for n in tree.body if not (isinstance(n,ast.FunctionDef) and n.name=="partition")]
        return ast.dump(tree,include_attributes=False)
    require(outside_partition(old_ast)==outside_partition(new_ast),"non-partition code changed")
    parent=read(a.parent); require(pin(parent)==PARENT,"complete parent identity")
    builder_inputs=json.loads(source_inputs["builder-dependencies.json"])
    require(len(builder_inputs)==8,"complete eight builder inputs")
    builder=out/"builder"; originals={}
    for rel,want in builder_inputs.items():
        raw=read(a.builder_root/rel); require(pin(raw)==want,"builder pin: "+rel); originals[rel]=raw
        write(builder/rel,new if rel==PARTITION else raw)
    require(originals[PARTITION]==old,"original partition identity")
    partition_path=builder/PARTITION
    dense=load_module(partition_path,"dense_partition_r132")
    legacy=types.ModuleType("sealed_partition_r132"); legacy.__file__=str(partition_path)
    exec(compile(old,str(partition_path),"exec"),legacy.__dict__)
    build=dense.build
    require(build.LIMITS==legacy.build.LIMITS and build.SUPPORT==legacy.build.SUPPORT,"sealed limits/support changed")
    rng=originals["tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta"]
    owners=originals["tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta"]
    require(build.sha(rng)==build.SUPPORT["rng03"] and build.sha(owners)==build.SUPPORT["owners"],"sealed support mismatch")
    parsed=build.parse_source(parent); require(parsed["functions"]==3324,"base functions")
    padding=[]
    for i in range(32):
        name="capacity3324_chain_"+str(i); require(name not in parsed["definitions"],"probe function collision")
        lines=[f"fn {name}(seed:u64) -> (u64) effects(trap) entry(start)",
               "block start(seed:u64)",'  one:u64 = const() {"value":1}']
        previous="seed"
        for j in range(511):
            current="sum_"+str(j)
            lines.append(f"  {current}:u64 = int.add.wrap({previous},one)"); previous=current
        lines.extend([f"  ret({previous})","end"]); padding.append(("\n".join(lines)+"\n").encode())
    delta=b"".join(padding); capacity=parent+delta
    capacity_parsed=build.parse_source(capacity)
    require(capacity_parsed["functions"]==3356 and capacity[:-len(delta)]==parent,"whole capacity parent inverse")
    require(all(capacity_parsed["definitions"][n]==body for n,body in parsed["definitions"].items()),"original HIA function changed")
    require(all(body.count(b" = ")==512 for body in padding),"genuine instruction boundary fixture")
    checker=load_module(HERE/"basis-source-checker.py","dense_hia_ssa_r132")
    calls=load_module(HERE/"basis-call-checker.py","dense_hia_calls_r132")
    for name,body in capacity_parsed["definitions"].items(): checker.check_function(name,body)
    signature_report=calls.check_calls({n:b.decode() for n,b in parsed["definitions"].items()},
                                      {n:b.decode() for n,b in capacity_parsed["definitions"].items()})
    variants={}
    for label,raw,prefix in (("base",parent,"r132dense"),("capacity",capacity,"r132cap")):
        units=dense.partition(raw,rng,owners,prefix); old_units=legacy.partition(raw,rng,owners,"r132legacy")
        p=build.parse_source(raw)
        manifest={"schema":"heptatorch.complete-runtime-source.v1","name":"dense-"+label+"-r132-v1",
                  "runtime":{"path":"runtime.hepta","sha256":build.sha(raw),
                             **{k:p[k] for k in ("functions","blocks","instructions")}},
                  "units":[{"name":n,"path":"units/"+n+".hepta","sha256":build.sha(b)} for n,b in units]}
        memory={"runtime.hepta":raw,**{"units/"+n+".hepta":b for n,b in units}}
        source_root=out/("verification-"+label)
        def bind(path,expected=None):
            result=memory[path.relative_to(source_root).as_posix()]
            if expected is not None: require(build.sha(result)==expected,"memory source pin")
            return result
        _,_,summary=build.check_sources(manifest,source_root,bind)
        require(len(units)<len(old_units),"no packing improvement")
        rows=[]
        for n,b in units:
            item=build.parse_source(b,unit=True)
            rows.append(dict(name=n,source=pin(b),definitions=item["functions"],imports=len(item["imports"]),
                             signatures=len(item["signatures"]),instructions=item["instructions"],blocks=item["blocks"]))
        old_refusal=None
        if label=="capacity":
            require(len(old_units)>build.LIMITS["objects"],"fixture does not cross old object-count ceiling")
            old_manifest=dict(manifest,units=[dict(name=n,path="units/"+n+".hepta",sha256=build.sha(b)) for n,b in old_units])
            try: build.check_sources(old_manifest,source_root,bind)
            except ValueError as e: old_refusal=str(e)
            require(old_refusal=="invalid unit count","old object ceiling did not fail closed")
        else: require(len(old_units)==63,"original 3324 partition count changed")
        variants[label]=dict(source=pin(raw),functions=p["functions"],legacy_units=len(old_units),
                             dense_units=len(units),legacy_refusal=old_refusal,units=rows,source_summary=summary)
    write(out/"aggregate.hepta",parent); write(out/"capacity.hepta",capacity); write(out/"capacity-delta.hepta",delta)
    require(all(read(a.builder_root/rel)==raw for rel,raw in originals.items()),"builder inputs changed")
    require(read(a.parent)==parent and read(HERE/"source-index.json")==index_raw,"parent/index changed")
    require(all(read(HERE/n)==raw for n,raw in source_inputs.items()),"source package changed")
    report=dict(schema="heptatorch.dense-partition.source.r132.v1",status="PASS_COMPLETE_SOURCE_ONLY",
                parent=PARENT,source_index=pin(index_raw),source_inputs=index["files"],
                partition=pin(new),whole_original_partition_inverse=True,
                all_non_partition_code_unchanged=True,all3324_original_HIA_functions_unchanged=True,
                complete_capacity_parent_inverse=True,capacity_delta=pin(delta),capacity_functions=32,
                capacity_real_instructions_added=16384,complete_SSA_checked=3356,
                call_check=signature_report,limits=build.LIMITS,owners=pin(owners),rng=pin(rng),
                original_builder=builder_inputs,derived_builder={rel:pin(new if rel==PARTITION else b) for rel,b in originals.items()},
                variants=variants,all_inputs_unchanged=True,native_executed=False,
                full_pytorch_rewrite_complete=False,numerical_qualification_transferred=False)
    write(out/"report.json",js(report))
    print(json.dumps(dict(status=report["status"],variants={k:{n:v[n] for n in ("functions","legacy_units","dense_units","legacy_refusal")} for k,v in variants.items()})))
if __name__=="__main__": main()
