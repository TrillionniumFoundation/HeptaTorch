#!/usr/bin/env python3
"""Source-only full inverse and interface preflight; no native/Torch/build admission."""
import argparse,hashlib,importlib.util,json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent

def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module

def identity(path):
    raw=path.read_bytes();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args();out=args.output.absolute()
    if out.exists():raise ValueError("fresh preflight required")
    out.mkdir(parents=True)
    binding=load(HERE/"binding.py","direct10_source_binding")
    lock,rows=binding.fixed_inputs()
    derivation=load(HERE/"derive.py","direct10_source_derivation")
    source,proof=derivation.derive()
    original=derivation.ORIGINAL.read_bytes()
    refusals=[]
    for label,raw in [("appended-byte",original+b"\n"),
                      ("truncated-byte",original[:-1]),
                      ("altered-original-comparison",original.replace(b'len(selected)==10',b'len(selected)==9',1))]:
        try:derivation.derive(raw)
        except ValueError as e:refusals.append(dict(name=label,status="EXPECTED_REJECTION",error=str(e)))
        else:raise ValueError("corrupt original accepted")
    argv=[sys.executable,"-I","-S","-B",str(HERE/"run.py"),"--help"]
    run=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=20)
    (out/"help.stdout").write_bytes(run.stdout);(out/"help.stderr").write_bytes(run.stderr)
    if run.returncode or run.stderr or b"--previous-build-report" not in run.stdout:
        raise ValueError("actual full CLI preflight")
    inputs={str(path):identity(path) for path in sorted(set(rows.values())|{HERE/n for n in binding.OWN})}
    result=dict(schema="heptatorch.common2778.direct10.source-preflight.v1",
        status="PASS_COMPLETE_DRIVER_INVERSE_FROZEN_PROTOTYPES_AND_REAL_HELP",
        full_whole_driver_inverse=proof,source_inputs=inputs,
        original_four_case_driver_model_engine_reference_and_all38_controls_unmodified=True,
        original38_controls_executed_here=False,actual_full_eight_build_binding_executed_here=False,
        actual_driver_native_or_pure_executed_here=False,Torch_executed=False,
        preserved_direct_cases=10,preserved_complete_reference_cases=24,
        previous_numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False,
        controls=refusals,help=dict(argv=argv,exit_code=run.returncode,
        stdout=identity(out/"help.stdout"),stderr=identity(out/"help.stderr")))
    (out/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps(dict(status=result["status"],inputs=len(inputs),controls=len(refusals))))

if __name__=="__main__":main()
