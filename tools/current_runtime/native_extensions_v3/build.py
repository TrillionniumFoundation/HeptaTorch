#!/usr/bin/env python3
"""Compose three native VJP extensions and freshly compile all1952 functions."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import types

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASELINE_SHA="3a508ab004dce02a864f64d5ec6c07dcd215d7a9c9a3c013310de8065bf998b4"
SUPERVISOR_SHA="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
PACKAGES=("rankn_as_strided_vjp_overlap_v1","rankn_as_strided_vjp_geometry_v1","rankn_as_strided_vjp_base_overlap_v1")

def identity(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError("ordinary input required: "+str(path))
    raw=path.read_bytes()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("parent","compiler","linker","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    baseline=args.parent.resolve(strict=True)
    baseline_id=identity(baseline)
    if baseline_id["sha256"]!=BASELINE_SHA or len(re.findall(rb"^fn ",baseline.read_bytes(),re.M))!=1923:
        raise ValueError("complete fixed1923 baseline required")
    source_files=[file for package in (*PACKAGES,"native_extensions_v3")
                  for file in sorted((HERE.parent/package).iterdir()) if file.suffix in (".py",".hepta")]
    supervisor=ROOT/"tests/current_runtime_process.py"
    source_files.append(supervisor)
    inventory={str(file.relative_to(ROOT)):identity(file) for file in source_files}
    if identity(supervisor)["sha256"]!=SUPERVISOR_SHA:
        raise ValueError("immutable process supervisor required")
    module=types.ModuleType("vjp1952_fixed_supervisor");module.__file__=str(supervisor)
    exec(compile(supervisor.read_bytes(),str(supervisor),"exec"),module.__dict__)
    output=args.output.resolve();output.mkdir(parents=True,exist_ok=False)
    processes=[]
    report=dict(schema="heptatorch.native-extensions.cold-build.v3",status="RUNNING",
                baseline=baseline_id,source_files=inventory,processes=processes,
                parent_acceptance_inherited=False,runtime_qualified=False,
                full_pytorch_rewrite_complete=False)
    def run(label,program,arguments):
        destination=output/"processes"/label;destination.mkdir(parents=True)
        command=[sys.executable,"-I","-S","-B",str(program),*map(str,arguments)]
        receipt=module.execute(command,destination,900,cwd=ROOT)
        processes.append(dict(stage=label,receipt=str(destination/"runner.json")))
        if not (receipt["started"] and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"]
                and not receipt.get("timed_out") and not receipt.get("execution_error")
                and not receipt["forced_cleanup"] and not receipt["cleanup_errors"]
                and not receipt["running_descendants_after_cleanup"]):
            raise ValueError("clean fresh build process required: "+label)
    try:
        current=baseline;admissions=[]
        for index,package in enumerate(PACKAGES[:-1]):
            target=output/str("source-"+str(index))
            run(package,HERE.parent/package/"compose.py",["--parent",current,"--baseline",baseline,"--output",target])
            admissions.append(json.loads((target/"source-admission.json").read_bytes()))
            current=target/"aggregate.hepta"
        run(PACKAGES[-1],HERE.parent/PACKAGES[-1]/"build.py",
            ["--parent",current,"--baseline",baseline,"--compiler",args.compiler.resolve(strict=True),
             "--linker",args.linker.resolve(strict=True),"--output",output/"combined"])
        admissions.append(json.loads((output/"combined/composed/source-admission.json").read_bytes()))
        native=output/"combined/native"
        build=json.loads((native/"build.json").read_bytes())
        if [row["functions"] for row in admissions]!=[1933,1941,1952]:
            raise ValueError("complete three-stage additive function population")
        if not (build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["functions"]==1952
                and build["units_planned"]==36 and not build["objects_reused"] and build["all_inputs_unchanged"]):
            raise ValueError("complete fresh36-unit native image required")
        if inventory!={str(file.relative_to(ROOT)):identity(file) for file in source_files} or identity(baseline)!=baseline_id:
            raise ValueError("build inputs changed during execution")
        report.update(status="PASS_NATIVE_BUILD_ONLY",source_sha256=build["source_sha256"],
            native_sha256=build["native_sha256"],functions=1952,units=36,native_directory=str(native),
            source_admissions=admissions,all_inputs_unchanged=True,objects_reused=False)
    except BaseException as error:
        report.update(status="FAIL_NATIVE_BUILD",error_type=type(error).__name__,error=str(error))
        raise
    finally:
        (output/"candidate.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:value for key,value in report.items() if key not in ("source_files","source_admissions")},sort_keys=True))

if __name__=="__main__":
    main()
