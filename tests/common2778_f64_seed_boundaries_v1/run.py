#!/usr/bin/env python3
"""All ten original direct layouts and full pure replay on the actual existing2778 image."""
import argparse,importlib.util,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)
    return value

def main():
    derivation=load(HERE/"derive.py","direct10_complete_driver_derivation")
    source,proof=derivation.derive()
    # Parse the complete original arguments before reading physical build roots.
    scope=dict(argparse=argparse,Path=Path,sys=sys,__doc__=__doc__)
    exec(compile(derivation.arguments_function(source),"whole-original-arguments","exec"),scope)
    args=scope["arguments"]()
    binding=load(HERE/"binding.py","direct10_complete_physical_eight_build_successor")
    context=binding.configure(args,binding)
    actual=context.baseline_root/"tests/common2764_f64_seed_boundaries_v1/run.py"
    binding.need(actual.read_bytes()==derivation.ORIGINAL.read_bytes(),"entire runtime original driver equals fixed prototype")
    value=types.ModuleType("common2778_full_direct10_native_or_replay")
    value.__file__=str(actual)
    value.__dict__.update(_SUCCESSOR_ARGS=args,_SUCCESSOR_BINDING=binding,
                          _SUCCESSOR_DRIVER=binding.driver)
    exec(compile(source,str(actual)+":whole-existing-eight-cold","exec",dont_inherit=True,optimize=0),value.__dict__)
    return value.main()

if __name__=="__main__":raise SystemExit(main())
