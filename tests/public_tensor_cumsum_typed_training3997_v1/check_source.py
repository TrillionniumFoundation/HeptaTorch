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

def complete_json_parts_controls(env,report,out):
    """Real file IO and actual writer/verifier, with one declared write-fault injection; no native backend."""
    rows=report["complete_json_parts_control_results"]
    root=Path(out)/"complete-json-parts-controls";root.mkdir()
    def passed(label,detail):
        rows.append(dict(name=label,passed=True,classification="NON_NATIVE_REAL_FILE_IO",
                         complete_detail=detail))
    def refused(label,callback,detail):
        try:
            callback()
        except (ValueError,OSError) as error:
            rows.append(dict(name=label,passed=True,classification="NON_NATIVE_REAL_FILE_IO_REFUSAL",
                             complete_detail=detail,complete_exception=C.error(error)))
        else:
            raise ValueError("required complete JSON parts refusal did not occur: "+label)
    large=dict(payload="x"*((1<<24)+37),unicode="完整证据 \U0001f642",tuple_value=(0,-0.0,1))
    large_raw=C.encode(large)
    C.need(len(large_raw)>1<<24,"actual complete record exceeds the unchanged original member cap")
    legacy=root/"legacy-too-large.json"
    refused("original-single-member-cap-remains",lambda:C.write(legacy,large),
            dict(logical_identity=C.identity(large_raw),member_cap_bytes=1<<24))
    C.need(not legacy.exists(),"the original large single-member write remains refused before creation")
    large_path=root/"complete-large.json";large_progress={}
    large_receipt=C.write_complete_json_parts(large_path,large,large_progress)
    C.need(C.verify_complete_json_parts(large_path,large_receipt,large_raw)==large_receipt
           and large_progress["status"]=="COMPLETE_EXACT_JSON_PARTS_READ_BACK"
           and len(large_progress["complete_parts"])==17
           and all(0<row["file"]["identity"]["bytes"]<=1<<20
                   for row in large_progress["complete_parts"]),
           "all original large JSON bytes survive seventeen bounded physical parts")
    passed("complete-over-cap-record-roundtrip",
           dict(receipt=large_receipt,complete_storage_progress=large_progress))
    def fixture(label,value=None):
        if value is None:
            value=dict(label=label,complete_text="原文 \U0001f642",values=(0,-0.0,3))
        path=root/(label+".json");progress={}
        receipt=C.write_complete_json_parts(path,value,progress)
        raw=C.encode(value)
        C.need(C.verify_complete_json_parts(path,receipt,raw)==receipt,"fresh complete fixture roundtrip")
        return path,receipt,raw,progress
    path,receipt,raw,progress=fixture("small")
    passed("small-unicode-and-tuple-canonical-bytes",dict(
        receipt=receipt,complete_original_json_utf8=raw.decode("utf-8","strict")))
    path,receipt,raw,progress=fixture("empty",{})
    passed("complete-empty-JSON-object",dict(
        receipt=receipt,complete_original_json_utf8=raw.decode("utf-8","strict")))
    def manifest_refusal(label,mutate):
        path,receipt,raw,progress=fixture(label)
        original_manifest=C.whole(path,receipt["manifest"]["identity"])[0]
        value=C.decode(original_manifest);mutate(value)
        C.need(C.whole(path,receipt["manifest"]["identity"])[1]==receipt["manifest"],
               "only the test-owned manifest is changed by a negative control")
        path.unlink()
        changed=C.B.write_bytes(path,C.encode(value))
        broken=dict(receipt,manifest=changed)
        refused(label,lambda:C.verify_complete_json_parts(path,broken,raw),
            dict(complete_original_json_utf8=raw.decode("utf-8","strict"),
                 complete_original_manifest_utf8=original_manifest.decode("utf-8","strict"),
                 complete_changed_manifest=value,changed_physical_manifest=changed))
    manifest_refusal("reject-missing-manifest-part",lambda value:value["parts"].clear())
    manifest_refusal("reject-noncontiguous-part-offset",
                     lambda value:value["parts"][0].__setitem__("offset",1))
    manifest_refusal("reject-wrong-part-ordinal",
                     lambda value:value["parts"][0].__setitem__("ordinal",1))
    manifest_refusal("reject-altered-whole-logical-identity",
                     lambda value:value["logical_identity"].__setitem__("sha256","0"*64))
    manifest_refusal("reject-altered-part-byte-identity",
                     lambda value:value["parts"][0]["file"]["identity"].__setitem__("sha256","0"*64))
    manifest_refusal("reject-escaped-part-path",
                     lambda value:value["parts"][0]["file"].__setitem__("path",str(root/"outside.bin")))
    manifest_refusal("reject-changed-member-cap",lambda value:value.__setitem__("member_cap_bytes",1<<25))
    manifest_refusal("reject-unrecognized-manifest-field",lambda value:value.__setitem__("ignored",True))
    path,receipt,raw,progress=fixture("missing-file")
    part=Path(progress["complete_parts"][0]["file"]["path"])
    kept=root/"kept-missing-file.bin";part.rename(kept)
    refused("reject-missing-physical-member",lambda:C.verify_complete_json_parts(path,receipt,raw),
            dict(receipt=receipt,complete_original_json_utf8=raw.decode("utf-8","strict"),
                 retained_original_member=C.whole(kept)[1]))
    path,receipt,raw,progress=fixture("changed-file")
    part=Path(progress["complete_parts"][0]["file"]["path"])
    original=C.whole(part)[0];part.write_bytes(bytes((original[0]^1,))+original[1:])
    refused("reject-changed-physical-member",lambda:C.verify_complete_json_parts(path,receipt,raw),
            dict(receipt=receipt,complete_original_json_utf8=raw.decode("utf-8","strict"),
                 changed_member=C.whole(part)[1]))
    path,receipt,raw,progress=fixture("extra-file")
    extra=path.with_name(path.name+".parts")/"undeclared.bin";extra.write_bytes(b"extra\n")
    refused("reject-undeclared-physical-member",lambda:C.verify_complete_json_parts(path,receipt,raw),
            dict(receipt=receipt,undeclared_member=C.whole(extra)[1]))
    path,receipt,raw,progress=fixture("linked-file")
    part=Path(progress["complete_parts"][0]["file"]["path"])
    kept=root/"kept-linked-file.bin";part.rename(kept);part.symlink_to(kept)
    try:
        refused("reject-symbolic-physical-member",lambda:C.verify_complete_json_parts(path,receipt,raw),
                dict(receipt=receipt,retained_original_member=C.whole(kept)[1]))
    finally:
        # Test-owned symlink must not leak into the original regular-file-only artifact population.
        if part.is_symlink():
            part.unlink()
        if kept.exists() and not part.exists():
            kept.rename(part)
    before_manifest=C.whole(large_path,large_receipt["manifest"]["identity"])
    refused("reject-overwrite-or-resume",
            lambda:C.write_complete_json_parts(large_path,large,{}),
            dict(complete_original_receipt=large_receipt))
    C.need(C.whole(large_path,large_receipt["manifest"]["identity"])==before_manifest
           and C.verify_complete_json_parts(large_path,large_receipt,large_raw)==large_receipt,
           "a refused repeated writer cannot alter any original part or manifest")
    failure=OSError("declared second physical-part write failure")
    original_write=C.B.write_bytes;calls=[];failed_progress={};failed_path=root/"write-failure.json"
    def fail_second(path,raw):
        calls.append(str(path))
        if len(calls)==2:
            raise failure
        return original_write(path,raw)
    C.B.write_bytes=fail_second
    try:
        try:
            C.write_complete_json_parts(failed_path,large,failed_progress)
        except OSError as error:
            C.need(error is failure and len(calls)==2
                   and len(failed_progress["complete_parts"])==1
                   and failed_progress["pending_part"]["ordinal"]==1
                   and not failed_path.exists(),
                   "original write failure and complete caller-retained partial progress survive")
        else:
            raise ValueError("declared second physical-part failure did not propagate")
    finally:
        C.B.write_bytes=original_write
    first=failed_progress["complete_parts"][0]["file"]
    C.need(C.whole(first["path"],first["identity"])[1]==first,
           "the complete first part remains available after the original write failure")
    passed("original-write-failure-and-partial-evidence-retained",dict(
        complete_calls=calls,complete_storage_progress=failed_progress,
        complete_original_exception=dict(type=type(failure).__name__,message=str(failure))))
    C.need(len(rows)==18 and all(row["passed"] for row in rows),
           "eighteen separately counted bounded complete-evidence file controls")
    report["complete_json_parts_controls"]=len(rows)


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
        image_binding=None,complete_inputs={},complete_json_parts_control_results=[])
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
        complete_json_parts_controls(env,result,out)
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
