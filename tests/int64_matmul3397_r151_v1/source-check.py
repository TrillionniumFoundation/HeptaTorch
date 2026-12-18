#!/usr/bin/env python3
"""Read every source, compile all original Python and optionally bind all ten3397 view contracts."""
import argparse,ast,importlib.util,json,re,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASIS=HERE.parent/"int64_matmul3033_v1"
def main():
    need=lambda v,m:None if v else (_ for _ in ()).throw(ValueError(m))
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"real isolated source check")
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",required=True,type=Path);p.add_argument("--current-source",type=Path);a=p.parse_args()
    spec=importlib.util.spec_from_file_location("int643397_source_only_adapter",HERE/"adapt.py");A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A)
    inputs=A.package_inputs();compiled=[]
    for filename in inputs:
        path=Path(filename)
        if path.suffix==".py":raw=A.read(path);ast.parse(raw,filename=str(path));compile(raw,str(path),"exec");compiled.append(str(path))
    for path,expected in ((BASIS/"basis-native/prepare-v6.py",A.NATIVE_PRODUCER),(BASIS/"basis-strict/prepare.py",A.STRICT_PRODUCER),
        (BASIS/"basis-strict/basis-typed2821-compare.py",A.STRICT_BASIS),(BASIS/"basis-pure/pure.py",A.PURE),(BASIS/"basis-native/cases94-original.json",A.PLAN)):
        need(A.pin(A.read(path))==expected,"entire unchanged predecessor input "+str(path))
    original_plan=A.read(BASIS/"basis-native/cases94-original.json");plan=json.loads(original_plan)
    need(len(plan["cases"])==94 and plan["success_cases"]==80 and plan["refusal_cases"]==14,"original94 fixed complete case list")
    need(sum(x["error"]==0 for x in plan["cases"])==80 and sum(x["actual_reference"] is True for x in plan["cases"])==92,"original80 numerical and92 actual reference")
    need(sum(x["name"]=="refuse_UInt64" for x in plan["cases"])==1 and sum(x["actual_reference"] is False for x in plan["cases"])==2,"one explicit factory-only control and two resources")
    old_basis=A.read(BASIS/"basis-strict/basis-typed2821-compare.py")
    need(old_basis.endswith(b"\n\n") and A.pin(old_basis[:-1])==dict(bytes=15556,sha256="5392eb4c067a25ddb833ee7f3422c2003981b4df6971b6c2d5781708e718a5c4"),"exact published extra terminal LF explains old source pin mismatch")
    source=None;contracts={}
    if a.current_source is not None:
        raw=A.read(a.current_source);source=A.pin(raw)
        need(source==dict(bytes=11127081,sha256="a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569"),"whole current3397 source")
        bodies={m[1]:m[0] for m in re.finditer(r"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",raw.decode(),re.M)}
        need(len(bodies)==3397,"whole current source census")
        original=json.loads(A.read(BASIS/"basis-native/basis/original-true-asstrided-contracts.json"))
        need(len(original)==10,"all ten original contracts")
        for name,body in original.items():need(bodies[name]==body,"whole original AsStrided contract "+name);contracts[name]=A.pin(body)
        inputs[str(a.current_source)]=source
    for name,wanted in inputs.items():need(A.pin(A.read(name))==wanted,"every whole source unchanged")
    a.output.mkdir(parents=True,exist_ok=False)
    report=dict(status="PASS_COMPLETE3397_SUITE_SOURCE_FORMAT_ONLY",source_inputs=inputs,compiled_python=compiled,case_plan=A.pin(original_plan),
        current3397_source=source,complete_original_view_contracts=contracts,old_strict_basis_extra_LF_exactly_explained=True,
        native_executed=False,Torch_executed=False,strict_comparison_executed=False,full_rewrite_complete=False)
    A.save(a.output/"report.json",report);print(json.dumps(dict(status=report["status"],files=len(inputs),python_files=len(compiled),current_source=source,view_contracts=len(contracts))),flush=True)
if __name__=="__main__":main()
