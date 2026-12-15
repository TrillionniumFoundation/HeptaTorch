#!/usr/bin/env python3
"""Reconstruct the exact 2071 donor using unchanged upstream constructors."""
import argparse, importlib.util, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0,str(HERE))
from compose import read,identity,need,functions

STAGES = {
    "leaf2012": (2012,"0c9f0dc73461d262c95a0536d33f54f3ca4d325b00567161d1053e5c9b5359e5"),
    "combined2043": (2043,"d2dcab4179fcd712bcffe687687920227e40cc482f738e9a5e70043dc639518b"),
    "chain2069": (2069,"3ccf2f4fe3d65179213d76ce161c9f3be2df52baffc017bbac2ec763f18f5296"),
    "ieee2071": (2071,"0056e0583ec9ab91bf9eed9d016abb2fbeee5d3df357bbf34bc4668655f4015f"),
}


def module(relative):
    path = ROOT/"tools/current_runtime"/relative
    spec = importlib.util.spec_from_file_location("donor_"+path.parent.name,path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def reconstruct(source2019,output):
    source2019,output = Path(source2019).resolve(strict=True),Path(output).resolve()
    output.mkdir(parents=True,exist_ok=False)
    packages = ("typed_backward_leaf_v1","typed_backward_combined_v1","typed_backward_chain_v1","typed_backward_ieee_v1")
    input_paths = [source2019,HERE/"reconstruct.py",HERE/"compose.py",ROOT/"tools/current_runtime/autograd_v1/build.py"]
    for package in packages:
        input_paths += [p for p in (ROOT/"tools/current_runtime"/package).rglob("*")
                        if p.is_file() and p.suffix in (".py",".hepta",".json")]
    inputs = {str(path):identity(read(path)) for path in sorted(set(input_paths))}
    bootstrap = module("autograd_v1/build.py")
    common = bootstrap.recover_common(source2019,output/"common1988")
    records,prior = {},common
    for stage,package in zip(STAGES,packages):
        composer = module(package+"/compose.py")
        args = (source2019,common,prior) if stage == "combined2043" else (prior,)
        raw,proof = composer.compose(*args)
        count,pin = STAGES[stage]
        need(identity(raw)["sha256"] == pin and len(functions(raw)) == count, "whole exact reconstructed stage: "+stage)
        path = output/(stage+".hepta")
        path.write_bytes(raw)
        (output/(stage+".json")).write_text(json.dumps(proof,indent=2,sort_keys=True)+"\n")
        records[stage] = dict(path=str(path),functions=count,**identity(raw))
        prior = path
    need(all(identity(read(path)) == pin for path,pin in inputs.items()), "all original source/constructor inputs unchanged")
    result = dict(schema="heptatorch.dual-autograd.donor-reconstruction.v1",status="PASS_EXACT_DONOR_SOURCE_RECONSTRUCTION",
        source_commit="6515f535408d676593febb1d344275339cfd6b1c",stages=records,inputs=inputs,
        unchanged_upstream_constructors=True,final_donor=identity(read(prior)),
        native_built=False,native_executed=False,historical_qualification_transferred=False)
    (output/"report.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    return prior,result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source2019",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    _,result = reconstruct(args.source2019,args.output)
    print(json.dumps({k:result[k] for k in ("status","final_donor","unchanged_upstream_constructors")},sort_keys=True))


if __name__ == "__main__":
    main()
