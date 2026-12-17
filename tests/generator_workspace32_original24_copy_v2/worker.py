#!/usr/bin/env python3
"""Execute every original live Torch Generator24 comparison with full expected bytes."""
import argparse
import json
import os
from pathlib import Path
import sys
import traceback
import types
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import source as B
import reference_trace as R
assert sys.path.pop(0)==str(HERE)

def main():
    parser=B.arguments(argparse.ArgumentParser(description=__doc__))
    parser.add_argument("--reference-repository",type=Path,required=True)
    parser.add_argument("--records-root",type=Path,required=True)
    args=B.paths(parser.parse_args())
    args.reference_repository=args.reference_repository.resolve(strict=True)
    records=args.records_root.absolute()
    actual_argv=list(sys.orig_argv);entry_argv=list(sys.argv)
    flags={key:getattr(sys.flags,key) for key in ("isolated","no_site","dont_write_bytecode","optimize")}
    if not (__debug__ and flags==dict(isolated=0,no_site=0,dont_write_bytecode=1,optimize=0)):
        raise ValueError("original actual Torch worker requires real ordinary -B Python")
    if "torch" in sys.modules:raise ValueError("actual reference begins before any Torch import")
    args.output.mkdir(parents=True,exist_ok=False);records.mkdir(parents=True,exist_ok=False)
    result=dict(schema="heptatorch.generator131.original24.actual-fixed215.v1",
      status="FAIL",error=None,actual_process=dict(pid=os.getpid(),argv=actual_argv,
          entry_argv=entry_argv,cwd=str(Path.cwd().resolve()),flags=flags),
      Torch_executed=False,native_executed=False,original131_qualified=False,original35_qualified=False,
      historical_full20_source_lineage_replayed=False,full_pytorch_rewrite_complete=False)
    audit=dict(actual_native_start_attempts=0,other_process_attempts=0)
    capture=group=original_report=None;inputs=None;S=None;capture_finished=False;code=1
    try:
        with B.bindings(args) as (C,F,S,T,modules,inputs,pins,environment,torch_sources,stage,metadata):
            prefix=Path(environment["private_prefix"]).resolve(strict=True)
            python=prefix/pins["python"]["path"]
            S.need(Path(sys.executable).resolve(strict=True)==python and Path(sys.prefix).resolve(strict=True)==prefix
                   and T.simple(T.identity(python))==T.simple(pins["python"]),"entire actual fixed private CPython")
            S.need(Path.cwd().resolve(strict=True)==args.reference_repository,"actual independent collector working directory")
            result["actual_process"]["python"]=T.identity(python)
            result["actual_process"]["sys_prefix"]=sys.prefix
            inputs.bind(python,pins["python"]["sha256"])
            collector=B.verify_collector(S,T,args,pins,environment,args.reference_repository,inputs)
            temporary=args.output/"temporary";temporary.mkdir()
            os.environ["TMPDIR"]=str(temporary);os.environ["ATEN_CPU_CAPABILITY"]="avx2"
            image=(args.capsule/"native/heptatorch").resolve(strict=True)
            def process_audit(event,values):
                if event=="subprocess.Popen":
                    if (len(values)!=4 or values[1]!=[str(image)] or values[2] is not None
                            or values[3]!={"PATH":""} or Path(values[0]).resolve(strict=True)!=image):
                        audit["other_process_attempts"]+=1
                        raise RuntimeError("only the original captured native24 children may start")
                    audit["actual_native_start_attempts"]+=1
                    if audit["actual_native_start_attempts"]>24:raise RuntimeError("more than original24 native starts")
                if event in {"os.system","os.fork","os.forkpty","os.exec","os.posix_spawn","os.posix_spawnp","pty.spawn"}:
                    audit["other_process_attempts"]+=1;raise RuntimeError("unexpected reference process operation")
            sys.addaudithook(process_audit)
            original_path=args.reference_repository/"tests/pytorch_cpu_generator_oracle.py"
            original_source=inputs.bind(original_path)
            with C.qualifier(S,args.stage/"qualifier",inputs) as originals:
                run=originals["run"]
                capture=R.Capture(S,original_source,original_path,records/"oracle24/native",
                                  records/"oracle24-reference",run.PLAN)
                existed="exec" in run.__dict__;previous=run.__dict__.get("exec")
                try:
                    run.exec=capture.execute_definitions
                    group=run.oracle24(types.SimpleNamespace(repository=args.reference_repository,
                          build_directory=args.capsule/"native"),inputs,records/"oracle24")
                finally:
                    if existed:run.exec=previous
                    else:run.__dict__.pop("exec",None)
                original_file=records/"oracle24/original-report.json"
                if original_file.exists():original_report=json.loads(inputs.bind(original_file))
                captured=capture.finish(group,original_report);capture_finished=True
                result["group"]=group;result["full_reference_capture"]=captured
                result["native_executed"]=group["native_executed"]
                result["Torch_executed"]=group["Torch_executed"]
                S.need(group["status"]=="PASS" and group["cases"]==24 and group["Torch_executed"] is True
                       and group["error"] is None,"all original24 actual Torch/native comparisons")
                originals["observe"].require_children(group["native_children"],S.IMAGE)
                S.need(len(group["native_children"])==24 and audit==dict(actual_native_start_attempts=24,other_process_attempts=0),
                       "exactly24 captured original native starts")
            torch=sys.modules["torch"]
            torch_path=Path(torch.__file__).resolve(strict=True)
            S.need(torch_path==prefix/"lib/python3.12/site-packages/torch/__init__.py"
                   and torch.backends.cpu.get_cpu_capability()=="AVX2" and torch.get_num_threads()==1,
                   "actual fixed Torch import, AVX2 and one thread")
            byte_join=R.verify(S,records/"oracle24-reference",records/"oracle24/native",group,original_report,inputs)
            native_files=modules["native59"].native_inventory(records/"oracle24",inputs)
            reference_files=modules["native59"].native_inventory(records/"oracle24-reference",inputs)
            S.need(B.verify_collector(S,T,args,pins,environment,args.reference_repository,inputs)==collector,
                   "all copied original reference files unchanged")
            S.need(F.verify(S,modules["stage"],args.stage,args.support,args.capsule,inputs)==stage,
                   "all original source and capsule files unchanged")
            S.need(list(sys.orig_argv)==actual_argv and list(sys.argv)==entry_argv
               and flags=={key:getattr(sys.flags,key) for key in flags},"actual process argv and flags unchanged")
            T.unchanged(torch_sources);inputs.finish()
            result.update(status="PASS_ALL_ORIGINAL24_ACTUAL_FIXED_TORCH_COMPARISONS",
              cases=24,actual_torch_module=T.identity(torch_path),metadata=metadata,
              actual_cpu_capability="AVX2",torch_threads=1,full_reference_bytes_join=byte_join,
              complete_native_files=native_files,complete_reference_files=reference_files,
              original_expectation_methods_whole_source_unchanged=True,all_inputs_unchanged=True,
              reference_repository=str(args.reference_repository),records_root=str(records))
            code=0
    except BaseException:result["error"]=traceback.format_exc()
    finally:
        if capture is not None and not capture_finished:
            try:result["partial_reference_capture"]=capture.finish(group,original_report)
            except BaseException:result["reference_capture_error"]=traceback.format_exc()
        result["audit"]=audit
        if inputs is not None:result["inputs"]=dict(inputs.rows)
        with (args.output/"report.json").open("x") as stream:
            stream.write(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({key:result.get(key) for key in ("status","cases","native_executed","Torch_executed","audit")},sort_keys=True))
    if result["error"]:print(result["error"],file=sys.stderr)
    return code
if __name__=="__main__":raise SystemExit(main())
