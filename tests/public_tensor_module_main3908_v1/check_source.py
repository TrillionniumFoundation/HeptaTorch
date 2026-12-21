#!/usr/bin/env python3
"""Real CPython SOURCE gate. It never constructs Runtime, imports Torch or runs HIA."""
import argparse
import ast
import hashlib
from pathlib import Path
import traceback
import types
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
raw=(HERE/"common.py").read_bytes()
if hashlib.sha256(raw).hexdigest()!="1c27e5992973f46385f262158eaa6e1a1856f7c2ebd522fe797775d6e726a15c":
    raise ValueError("whole Module SOURCE common")
C=types.ModuleType("module_source_common");C.__file__=str(HERE/"common.py")
exec(compile(raw,C.__file__,"exec",dont_inherit=True,optimize=0),C.__dict__)


def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--contract-sha256",required=True)
    p.add_argument("--native-source-report",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    spec,inputs=C.sources(a.contract_sha256)
    out=a.output.absolute()
    C.need(out.resolve()==out and not out.exists(),"fresh SOURCE report directory")
    out.mkdir(parents=True)
    report=dict(schema="heptatorch.public.module-state.source-report.v1",status="FAIL",
        native_executed=False,Torch_executed=False,actual_image_qualified=False,
        actual_Module_Torch_qualified=False,compiled_files=[])
    try:
        for group in ("production_files","basis_files"):
            for name,pin in spec[group].items():
                if name.endswith(".py"):
                    raw=inputs.read(C.relative(ROOT,name),pin)
                    tree=ast.parse(raw,filename=name)
                    compile(tree,name,"exec",dont_inherit=True,optimize=0)
                    report["compiled_files"].append(dict(path=name,identity=C.identity(raw)))
        S=inputs.module(HERE/"source_controls.py",spec["production_files"][
            "tests/public_tensor_module_main3908_v1/source_controls.py"],"module_finite_source_controls")
        report["complete_non_native_controls"]=S.verify(C,inputs,spec)
        scenarios=inputs.module(HERE/"scenarios.py",spec["production_files"][
            "tests/public_tensor_module_main3908_v1/scenarios.py"],"module_scenario_census")
        C.need(list(scenarios.CASE_NAMES)==spec["shared_scenarios"]
            and len(scenarios.CASE_NAMES)==len(set(scenarios.CASE_NAMES))==27,
            "27 complete future native/reference scenarios, none executed here")
        old=spec["basis"]["main_Module_tests"]
        raw=inputs.read(C.relative(ROOT,old["path"]),old)
        tree=ast.parse(raw,filename=old["path"])
        functions=[node for node in ast.walk(tree) if isinstance(node,ast.FunctionDef)
            and any(isinstance(d,ast.Call) and isinstance(d.func,ast.Name) and d.func.id=="case"
                    for d in node.decorator_list)]
        names=[node.name for node in functions]
        C.need(names==spec["original_Module_function_names"] and len(names)==16,
               "all16 whole original nested decorated Module case functions retained")
        report["original_Module_cases"]=[dict(name=node.name,
            complete_source=ast.get_source_segment(raw.decode("utf-8"),node)) for node in functions]
        report["original_Module_rank5_case"]=dict(status="HOLD_UNIMPLEMENTED_PUBLIC_RANK5",
            original_case_retained=True,original_case_executed=False)
        native=C.decode(inputs.read(a.native_source_report))
        C.need(native["status"]=="PASS_COMPLETE_CPYTHON_SOURCE_ONLY"
               and native["native_executed"] is False,
               "complete separate new-image CPython SOURCE result; never image qualification")
        report["complete_native_source_report"]=native
        report.update(status="PASS_COMPLETE_MODULE_CPYTHON_SOURCE_ONLY",
            actual_CPython_source_controls_executed=True,
            complete_inputs_after=inputs.recheck(),full_Module_qualified=False,
            future_native_comparisons=54,future_reference_cases=27)
    except BaseException:
        report["error"]=traceback.format_exc()
        raise
    finally:
        report["complete_inputs"]=inputs.rows
        C.write(out/"report.json",report)
    print(report["status"],flush=True)


if __name__=="__main__":
    main()
