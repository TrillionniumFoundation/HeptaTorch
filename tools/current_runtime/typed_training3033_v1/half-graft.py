#!/usr/bin/env python3
"""Apply the exact native Half matmul derivation to a caller-bound complete current HIA dictionary."""
import ast,hashlib,json,re,stat
from pathlib import Path
PFX="halfmmad2962_"
COMPOSER=dict(bytes=45829,sha256="a9596e0f441c9679fd7f1c3594df03ea81c275f04ff0ff49f4f9c918759bb3d7")
MANIFEST=dict(bytes=4245,sha256="2188502d73e5c7606aaef862429c6811bbb282f029f59b9cd05fe3cc84eddb4e")
SEGMENT=dict(bytes=40001,sha256="a7fe00f7d06695c907f41ae1af8bef146032d2a77aa18b83f6b17f29fbe4fef7")
CHANGED={"halfclone2806_audit_node","u1542_rankn_adview_admit","backward_execute","tensor_row_release","dtype_original_graph_node_release","matmul","command_argument"}
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):
    if isinstance(raw,str):raw=raw.encode()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def identity(value):
    return (value.st_dev,value.st_ino,value.st_mode,value.st_size,value.st_mtime_ns,value.st_ctime_ns)
def read(path):
    path=Path(path);before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink(),"ordinary single-link complete source")
    raw=path.read_bytes();after=path.lstat()
    need(identity(before)==identity(after) and len(raw)==after.st_size,"complete source stable through EOF")
    return raw
def gitsha(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+bytes([0])+raw).hexdigest()
def derive(old,source_directory):
    """Return (new52, replacement7, proof); caller binds, inverses and validates its full parent."""
    need(isinstance(old,dict) and all(isinstance(k,str) and isinstance(v,str) for k,v in old.items()),"complete caller function dictionary")
    need(not any(k.startswith(PFX) for k in old) and CHANGED<=set(old),"fresh namespace and every complete current public body")
    need(all(v.startswith("fn "+k+"(") and v.endswith("end\n") for k,v in old.items()),"every complete original function retains its own name and end")
    source=Path(source_directory).resolve(strict=True)
    manifest_raw=read(source/"source-manifest.json");need(pin(manifest_raw)==MANIFEST,"whole immutable original3014 source manifest")
    manifest=json.loads(manifest_raw)
    need({p.name for p in source.iterdir()}==set(manifest["files"])|{"source-manifest.json"},"all and only complete original21 source files")
    inputs={"source-manifest.json":pin(manifest_raw)}
    originals={"source-manifest.json":manifest_raw}
    for name,expected in manifest["files"].items():
        need(name==Path(name).name and name not in (".",".."),"ordinary source basename")
        raw=read(source/name);need(pin(raw)=={k:expected[k] for k in ("bytes","sha256")} and gitsha(raw)==expected["blob"],"whole original source byte/Git identity")
        inputs[name]=pin(raw);originals[name]=raw
    raw=originals["compose.py"];need(pin(raw)==COMPOSER,"whole original composer")
    text=raw.decode();begin="    basis=(HERE/\"basis-hia-dsl.py\").read_bytes()\n";end="    emitted=text\n"
    need(text.count(begin)==text.count(end)==1,"unique whole derivation span")
    selected=text[text.index(begin):text.index(end)]
    need(pin(selected)==SEGMENT,"all original native derivation statements without edits")
    wrapped="def _derive_current(old):\n"+selected+"    return new,replacements,inverses,imports,owned_raw\n"
    module=ast.parse(wrapped,filename=str(source/"compose.py"))
    need(len(module.body)==1 and isinstance(module.body[0],ast.FunctionDef) and module.body[0].name=="_derive_current","only the explicit derivation function is executed")
    env=dict(HERE=source,PFX=PFX,ast=ast,json=json,re=re,need=need,pin=pin)
    exec(compile(module,str(source/"compose.py"),"exec"),env)
    new,replaced,inverses,imports,owned_raw=env["_derive_current"](dict(old))
    need(len(new)==52 and set(replaced)==CHANGED and not set(new)&set(old),"same complete52 additions and seven replacements")
    need(all(body.startswith("fn "+name+"(") and body.endswith("end\n") for name,body in {**new,**replaced}.items()),"whole new native function population")
    for name in CHANGED:
        alias=PFX+"previous_"+name
        need(alias in new and new[alias].replace("fn "+alias+"(","fn "+name+"(")==old[name],"every complete current fallback retained")
    bases=dict(old,**imports,halfclone2832_previous_accumulate=owned_raw.decode())
    for proof in inverses:
        current=new[proof["derived"]]
        need(pin(current)==proof["derived_pin"] and pin(bases[proof["original"]])==proof["original_pin"],"complete native clone identities")
        for edit in reversed(proof["edits"]):
            need(current.count(edit["after"])==edit["count"],"native clone inverse count")
            current=current.replace(edit["after"],edit["before"])
        need(current==bases[proof["original"]],"every complete cloned source recovered")
    preserved=("halfclone2806_empty_like","halfclone2806_accumulate","halfclone2806_retained_sum","halfad2774_geometry","halfad2774_leaf_valid","halfclone2806_binding_valid","halfclone2806_gradient_value_valid")
    need(all(name in old and name not in replaced for name in preserved),"current Half layout, version, geometry and binding functions preserved")
    for name,original in originals.items():need(read(source/name)==original,"every entire original source unchanged")
    report=dict(schema="heptatorch.half3014-whole-derivation-graft.v1",status="PASS_COMPLETE_UNEDITED_DERIVATION_AND_CURRENT_FALLBACKS",
        original_source_manifest=MANIFEST,whole_composer=COMPOSER,whole_unedited_derivation=SEGMENT,
        original_source_inputs=inputs,parent_functions=len(old),added_functions=list(new),changed_functions=list(replaced),
        current_fallback_bodies={name:pin(old[name]) for name in sorted(CHANGED)},current_preserved_Half_functions={name:pin(old[name]) for name in preserved},
        whole_native_clone_inverses=inverses,imported_forward_functions={name:pin(body) for name,body in imports.items()},
        whole_owned_accumulator=pin(owned_raw),parent_source_pin_and_whole_inverse_are_callers_responsibility=True,
        complete_callgraph_external_arity_and_readonly_validation_are_callers_responsibility=True,
        old_numeric_or_cold_qualification_transferred=False,native_executed=False,Torch_executed=False)
    return new,replaced,report
