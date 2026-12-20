#!/usr/bin/env python3
"""Restore the exact historical Owner source while retaining the current31 native objects."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import traceback

def need(ok, message):
    if not ok:
        raise ValueError("Generator131 complete original preparation: " + message)

def digest(path):
    value=hashlib.sha256()
    total=0
    with path.open("rb") as stream:
        for raw in iter(lambda:stream.read(1048576),b""):
            value.update(raw)
            total+=len(raw)
    return dict(bytes=total,sha256=value.hexdigest())

def identity(path):
    value=path.lstat()
    need(stat.S_ISREG(value.st_mode) and not path.is_symlink(),"complete ordinary input "+str(path))
    return (value.st_dev,value.st_ino,value.st_size,stat.S_IMODE(value.st_mode),
            value.st_mtime_ns,value.st_ctime_ns,value.st_nlink)

def dump(path,value):
    with path.open("x") as stream:
        stream.write(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n")

def main():
    import types
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--basis",type=Path,required=True)
    ap.add_argument("--build",type=Path,required=True)
    ap.add_argument("--tool-build",type=Path,required=True)
    ap.add_argument("--stack-build",type=Path,required=True)
    ap.add_argument("--historical-tool-build",type=Path,required=True)
    ap.add_argument("--historical-stack-build",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.version_info[:3]==(3,12,16),"all original assertions and exact isolated Python3.12.16")
    basis=args.basis.resolve(strict=True);build=args.build.resolve(strict=True)
    package=Path(__file__).resolve().parent;output=args.output.absolute()
    need(output.resolve()==output and not output.exists(),"fresh independent physical root")
    output.mkdir(parents=True);destination=output/"candidate";destination.mkdir()
    records=[];installed=[];inputs=None
    result=dict(schema="heptatorch.original-generator131.current3632-separate-tool-source-assembly.v3",
        status="RUNNING",basis=str(basis),candidate=str(destination),build=str(build),
        native_or_Torch_executed=False,compiler_or_linker_executed=False,
        original_candidate_modified=False,original131_cases_modified=False,
        current31_objects_changed=False,whole35_status="OPEN",full_pytorch_rewrite_complete=False)
    try:
        checker=types.ModuleType("generator131_whole_source_verification")
        checker.__file__=str(package/"verify.py")
        exec(compile((package/"verify.py").read_bytes(),checker.__file__,"exec",dont_inherit=True,optimize=0),checker.__dict__)
        source_proof=checker.verify(package);dump(output/"source-check.json",source_proof)
        result["source_check"]=digest(output/"source-check.json")
        for relative,size,sha256 in (
            ("tests/current_runtime_generator_binding.py",20203,"05709363b09b8f4a0612f93c27adab374d7be218e71e28f16840e76dfdbc31d4"),
            ("tests/current_runtime_generator_fixtures.py",21679,"b09750917a3ad233f8ef1c4d7fc7436d4d46515ae58f5e0f33006588596cfbb1"),
            ("tests/current_runtime_generator131.py",30278,"b0d38995b732b54c819733edcbbd5939e8449862661f598338c052e60f2b6d1f"),
            ("tools/current_runtime/successor_admission/runtime.py",12012,"9d7c87c3ede81ce1adffc1b5ea6e7cfa022d1f81c2f384892db94de8d00ae76a"),
            ("tests/current_runtime_original35/binding.py",2773,"29d25567c08e309c25d96d56f4476e3842ceda164c9647eb5c9397a04fad181a")):
            need(digest(basis/relative)==dict(bytes=size,sha256=sha256),"complete original physical source "+relative)
        binder=types.ModuleType("generator131_original_input_binder")
        binder.__file__=str(basis/"tests/current_runtime_original35/binding.py")
        exec(compile(Path(binder.__file__).read_bytes(),binder.__file__,"exec",dont_inherit=True,optimize=0),binder.__dict__)
        inputs=binder.Inputs();inputs.bind(Path(sys.executable).resolve())
        path=basis/"tools/current_runtime/qualification.py"
        raw=inputs.bind(path,"9608bf82e1ff8dabc21f83fc1386f635c2cdee1b7f776aa5aeb01c08e5afaf8b")
        cold=types.ModuleType("generator131_complete_actual_cold_reader");cold.__file__=str(path)
        exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),cold.__dict__)
        actual=cold.admit_build(build,inputs.bind,expected="54803e9359ef508c343e77841e0c671f0a7f0b7e08306749add730cad8cb9f8e")
        need(actual["native_sha256"]=="b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057"
             and actual["source_sha256"]=="8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2"
             and actual["units_planned"]==31,"complete original actual31 build and every object")
        need(not(basis/".git").exists(),"prepared physical candidate without unrelated Git object storage")
        for parent,dirs,files in os.walk(basis,followlinks=False):
            dirs.sort();files.sort()
            for name in dirs:
                p=Path(parent)/name
                need(not p.is_symlink(),"no implicit directory alias")
            for name in files:
                original=Path(parent)/name
                relative=original.relative_to(basis)
                before=identity(original)
                pin=digest(original)
                target=destination/relative
                target.parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(original,target,follow_symlinks=False)
                need(identity(original)==before and digest(target)==pin
                     and identity(target)[3]==before[3],"whole independent source copy "+str(relative))
                records.append(dict(path=relative.as_posix(),original_path=str(original),
                                    bytes=pin["bytes"],sha256=pin["sha256"],mode=before[3],
                                    original_identity=before))
        need(len(records)==18842 and sum(r["bytes"]for r in records)==1750264671,
             "all original18842 physical candidate files and1750264671 bytes")
        by_relative={r["path"]:r for r in records}
        changed={"tests/current_runtime_generator_binding.py","tests/current_runtime_generator_fixtures.py",
                 "tests/current_runtime_generator131.py"}
        originals={name:package/"parent-owner-v2/candidate-tests/generator131_owner_basis"/Path(name).name
                   for name in changed if name!="tests/current_runtime_generator131.py"}
        originals["tests/current_runtime_generator131.py"]=package/"parent-owner-v2/basis-current-generator131-reader.py"
        for source in sorted((package/"candidate-files").rglob("*")):
            if not source.is_file():continue
            rel=source.relative_to(package/"candidate-files").as_posix()
            raw=source.read_bytes();target=destination/rel
            if rel in changed:
                need(target.read_bytes()==originals[rel].read_bytes(),
                     "every old observer byte copied before replacement")
            else:
                need(not target.exists(),"explicitly new Owner inverse source")
            target.parent.mkdir(parents=True,exist_ok=True)
            with target.open("wb"if rel in changed else"xb")as stream:stream.write(raw)
            target.chmod(0o644);need(target.read_bytes()==raw,"whole frozen installed source")
            installed.append(dict(path=rel,operation="whole-source-inverse"if rel in changed else"new-source-proof",
                                  **digest(target),mode=identity(target)[3]))
        need(len(installed)==19 and {r["path"]for r in installed if r["operation"]=="whole-source-inverse"}==changed,
             "exactly three explicit observer inverses and sixteen complete new source files")
        additions={r["path"]:r for r in installed};seen=[]
        for parent,dirs,names in os.walk(destination,followlinks=False):
            dirs.sort();names.sort()
            for name in names:
                path=Path(parent)/name;relative=path.relative_to(destination).as_posix()
                expected=additions.get(relative,by_relative.get(relative))
                need(expected is not None and digest(path)=={key:expected[key]for key in("bytes","sha256")}
                     and identity(path)[3]==expected["mode"],"all final copied or explicitly installed bytes and modes")
                seen.append(relative)
        need(len(seen)==len(set(seen))==18858 and set(seen)==set(by_relative)|set(additions),
             "complete final18858 source population")
        for row in records:
            original=Path(row["original_path"])
            need(identity(original)==tuple(row["original_identity"])and digest(original)=={key:row[key]for key in("bytes","sha256")},
                 "every original physical input remains unchanged")
        result.update(original_files=len(records),original_bytes=sum(r["bytes"]for r in records),final_files=len(seen),
            installed_new_files=16,explicitly_replaced_original_files=3,full_original_candidate_unchanged=True)
        sys.path.insert(0,str(destination/"tests"))
        import current_runtime_generator_fixtures as fixtures
        need(Path(fixtures.__file__).resolve()==destination/"tests/current_runtime_generator_fixtures.py","actual installed derived fixture entry")
        references=output/"references";references.mkdir()
        original26=fixtures.restore_original26(destination,references/"original26",inputs)
        candidate=fixtures.restore_candidate(destination,references/"candidate712",inputs)
        qualifier=fixtures.restore_qualifier(destination,references/"qualifier131",inputs)
        proof=fixtures.verify_qualifier(qualifier,inputs);dump(output/"qualifier-source-proof.json",proof)
        result.update(source_restoration_passed=True,original26=str(original26),
                      candidate712=str(candidate),qualifier131=str(qualifier))
        h=destination/"tools/current_runtime/generator131_current3632_tools_v1/historical.py"
        history=types.ModuleType("generator131_complete_historical_and_current_tool_gate");history.__file__=str(h)
        exec(compile(inputs.bind(h),str(h),"exec",dont_inherit=True,optimize=0),history.__dict__)
        history_proof=history.admit(destination,candidate,build,args.historical_tool_build,args.historical_stack_build,inputs)
        dump(output/"historical-tool-admission.json",history_proof)
        result["historical_and_actual_profiles_admitted"]=digest(output/"historical-tool-admission.json")
        tool_lock=json.loads(inputs.bind(destination/"tools/current_runtime/generator131_current3632_tools_v1/tool-role-lock.json"))
        need(digest(args.tool_build/"build.json")["sha256"]==tool_lock["actual_new_three_tool_report_sha256"],
             "exact independently executed current three-tool build")
        p=qualifier/"admission.py";raw=inputs.bind(p)
        admission=types.ModuleType("generator131_complete_original_selected_admission");admission.__file__=str(p)
        exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),admission.__dict__)
        values=types.SimpleNamespace(repository=destination,candidate=candidate,build_directory=build,
            tool_build=args.tool_build.resolve(strict=True),stack_build=args.stack_build.resolve(strict=True),
            original_package_root=original26,expected_native_sha256=actual["native_sha256"],
            expected_build_sha256="54803e9359ef508c343e77841e0c671f0a7f0b7e08306749add730cad8cb9f8e",
            expected_tool_build_sha256=tool_lock["actual_new_three_tool_report_sha256"])
        result["explicit_full_admission_attempted"]=True
        admitted=admission.admit(values,inputs);dump(output/"full-admission.json",admitted)
        result["status"]="PASS_COMPLETE_SOURCE_ASSEMBLY_HISTORICAL_AND_SEPARATE_TOOL_ADMISSION_ONLY"
    except BaseException:
        result.update(status="FAIL",error=traceback.format_exc())
    finally:
        if inputs is not None:
            result["inputs"]=inputs.records
            try:
                result["changed_inputs"]=inputs.recheck()
                result["all_bound_inputs_unchanged"]=result["changed_inputs"]==[]
            except BaseException:result["input_recheck_error"]=traceback.format_exc()
        dump(output/"copy-index.json",dict(records=records,installed=installed))
        result["copy_index"]=digest(output/"copy-index.json")
        dump(output/"report.json",result)
        print(json.dumps({k:result.get(k)for k in("status","original_files","final_files","source_restoration_passed",
            "explicit_full_admission_attempted","error")}),flush=True)
    return 0 if result["status"]=="PASS_COMPLETE_SOURCE_ASSEMBLY_HISTORICAL_AND_SEPARATE_TOOL_ADMISSION_ONLY"else 1


if __name__=="__main__":
    raise SystemExit(main())
