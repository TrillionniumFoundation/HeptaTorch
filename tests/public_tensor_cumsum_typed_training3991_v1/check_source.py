#!/usr/bin/env python3
# SOURCE-recovery-v2: explicit successor; old interrupted freeze remains UNKNOWN.
"""Real future CPython SOURCE entry; rejects process, FFI, network and Torch execution."""
import argparse
import ast
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common as C

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--contract-sha256",required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--image-binding",type=Path)
    p.add_argument("--image-binding-sha256")
    p.add_argument("--installation",type=Path)
    a=p.parse_args();out=a.output.absolute()
    C.need(out.resolve()==out and not out.exists(),"fresh isolated SOURCE output")
    out.mkdir(parents=True)
    forbidden=[]
    def audit(event,args):
        bad=(event in ("subprocess.Popen","os.system","os.posix_spawn","os.fork",
                       "ctypes.dlopen","ctypes.dlsym")
             or event.startswith("socket.")
             or event=="import" and args and (args[0]=="torch" or args[0].startswith("torch.")))
        if bad:
            forbidden.append(dict(event=event,arguments=repr(args)))
            raise RuntimeError("SOURCE refuses actual execution: "+event)
    sys.addaudithook(audit)
    result=dict(schema="heptatorch.cumsum-typed.CPython-SOURCE-report.v1",status="FAIL",
        actual_native_executed=False,actual_Torch_executed=False,forbidden_attempts=forbidden,
        image_binding=None,complete_inputs={})
    env=None
    try:
        env=C.sources(a.contract_sha256);M=C.dependencies(env);c=env["config"]
        compiled=[]
        for path in c["python_compile_population"]:
            pin=dict(c["basis_files"],**c["production_files"])[path]
            raw=env["inputs"].read(C.relative(C.ROOT,path),pin)
            tree=ast.parse(raw,filename=path)
            compile(tree,path,"exec",dont_inherit=True,optimize=0)
            compiled.append(dict(path=path,identity=C.identity(raw)))
        plan=C.decode(env["inputs"].read(C.relative(C.ROOT,c["population_plan"]["path"]),
                                        c["population_plan"]))
        pending=C.decode(env["inputs"].read(C.relative(C.ROOT,c["pending_image_binding"]["path"]),
                                           c["pending_image_binding"]))
        old=M["old_population"].cases()
        old_census=M["old_population"].validate(old)
        C.need(len(old)==old_census["cases"]==30 and old_census["tracked"]==29,
               "all original30 source specifications remain exact")
        new=M["population"].validate(plan)
        binary=M["binary"].validate(C,M["population"])
        controls=M["source_controls"].run(C,M["population"],M["actions"],M["image"],M["records"],plan,pending,c)
        cpp=env["inputs"].read(C.relative(C.ROOT,c["fixed_Torch_cumsum_source"]["path"]),
                              c["fixed_Torch_cumsum_source"]).decode("utf-8")
        C.need("if (grad.sym_numel() <= 1 || grad.sym_size(dim) == 1)" in cpp
            and "return grad.flip(dim).cumsum(dim).flip(dim);" in cpp,
            "complete fixed official trivial passthrough and nontrivial reverse scan source")
        supplied=(a.image_binding is not None,a.image_binding_sha256 is not None,a.installation is not None)
        C.need(all(supplied) or not any(supplied),"complete image-binding CLI tuple")
        if all(supplied):
            image=M["image"].load(C,env,a.image_binding,a.image_binding_sha256,a.installation)
            result["image_binding"]=dict(identity=image["binding_identity"],
                candidate_source=image["candidate_source"],
                complete_required_HIA_body_bindings=image["complete_required_HIA_body_bindings"],
                complete_unit_reads=image["complete_unit_reads"],
                actual_native_executed=False)
        result.update(status="PASS_FINITE_CUMSUM_TYPED_CPYTHON_SOURCE_ONLY",
            contract=env["contract"],complete_compile_population=compiled,
            complete_original30_census=old_census,complete_new92_census=new,
            complete_new_binary4_census=binary,
            complete_NON_NATIVE_controls=controls,complete_inputs_after=env["inputs"].recheck())
        C.need(not forbidden and "torch" not in sys.modules,"SOURCE ran no oracle/native/FFI/network")
    except BaseException as error:
        result["status"]="FAIL"
        result["failure"]=C.error(error)
    finally:
        if env is not None:
            result["complete_inputs"]=env["inputs"].rows
        C.write(out/"report.json",result)
    print(result["status"],flush=True)
    return 0 if result["status"]=="PASS_FINITE_CUMSUM_TYPED_CPYTHON_SOURCE_ONLY" else 1

if __name__=="__main__":
    raise SystemExit(main())
