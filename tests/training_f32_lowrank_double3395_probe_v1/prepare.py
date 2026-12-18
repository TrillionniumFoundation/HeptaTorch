#!/usr/bin/env python3
"""Create independent source-only lowrank24 capsules; never run native or Torch."""
import argparse,ast,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def module(p,name):
    s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
C=module(HERE/"check.py","source_preparation_check")
def write(p,raw):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(raw)
    p.chmod(0o644)
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    C.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated source preparation")
    os.umask(0o022);out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    values=C.core();lock=values["basis-inputs.json"];proof=values["consumer-derivation.json"];physical={}
    for n in ("check.py","basis-inputs.json","consumer-derivation.json","cases.json","prepare.py"):
        raw=C.read(HERE/n);physical[str(HERE/n)]=C.physical(HERE/n);write(out/n,raw)
    for kind in ("native","reference"):
        original=Path(lock["roots"][kind]);wanted=lock["files"][kind]
        C.need(C.census(original)==wanted,"exact complete physical original source root "+kind)
        for n,w in wanted.items():
            raw=C.read(original/n);C.need(C.pin(raw)==w,"all original source pins");physical[str(original/n)]=C.physical(original/n);write(out/"basis"/kind/n,raw)
    fresh=module(out/"check.py","prepared_lowrank_source_check")
    for kind in ("native","reference"):
        basis=out/"basis"/kind;root=out/kind;changed=proof["files"][kind]
        for n in lock["files"][kind]:
            if n=="source-index.json":continue
            if n=="cases.json":raw=C.read(out/"cases.json")
            elif n=="source-proof.py":raw=fresh.wrapper().encode()
            elif n in changed:raw=fresh.derive(C.read(basis/n),changed[n])
            else:raw=C.read(basis/n)
            write(root/n,raw)
        idx=dict(schema=("heptatorch.lowrank-double-f32.native-source.v1" if kind=="native" else "heptatorch.lowrank-double-f32-fixed24.reference-source.v1"),kind=kind,files=fresh.census(root))
        write(root/"source-index.json",(json.dumps(idx,sort_keys=True,indent=2)+"\n").encode())
    result=fresh.verify()
    for name,w in physical.items():C.need(C.physical(Path(name))==w,"all physical originals unchanged during preparation")
    result["source_preparation_inputs"]=physical;result["source_preparation_inputs_unchanged"]=True
    C.save(out/"source-admission.json",result)
    summary=dict(status=result["status"],cases=24,complete_original_files=68,report=C.pin(C.read(out/"source-admission.json")),source=str(out),
       source_indexes={k:C.pin(C.read(out/k/"source-index.json")) for k in ("native","reference")},source_preparation_inputs_unchanged=True,native_executed=False,Torch_executed=False,numerically_qualified=False)
    C.save(out/"summary.json",summary);print(json.dumps(summary,sort_keys=True),flush=True)
if __name__=="__main__":main()
