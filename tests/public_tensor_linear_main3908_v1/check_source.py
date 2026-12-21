#!/usr/bin/env python3
"""Compile and inspect the finite Linear component without constructing an Owner."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback
import types

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
FIELDS=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")


def need(ok, message):
    if not ok:
        raise ValueError("Linear SOURCE: "+message)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--contract-sha256",required=True)
    p.add_argument("--source-lock-sha256",required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and __debug__ and not sys.flags.optimize,"isolated unoptimized CPython3.12 -I -S -B SOURCE process")
    out=a.output.absolute()
    need(out.resolve()==out and not out.exists(),"new canonical SOURCE output")
    out.mkdir(parents=True)
    reads=[];sources={}
    report=dict(schema="heptatorch.linear.actual-CPython-source-report.v1",status="FAIL",
        actual_native=False,actual_Torch=False,actual_real_Runtime_constructed=False,
        numerical_or_native_random_qualified=False,shared_image_qualified=False,
        runtime_binding=None,complete_source_controls=None)
    def read(path,pin=None):
        path=Path(path)
        need(path.is_absolute() and path.resolve(strict=True)==path,"canonical whole source path")
        before=path.lstat()
        need(stat.S_ISREG(before.st_mode),"whole regular source")
        with path.open("rb") as stream:
            opened=os.fstat(stream.fileno())
            need(all(getattr(opened,k)==getattr(before,k) for k in FIELDS),"opened source physical identity")
            raw=stream.read()
            after=os.fstat(stream.fileno())
        final=path.lstat()
        need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k)==getattr(final,k)
             for k in FIELDS),"whole unchanged source and original seven physical fields")
        ident=identity(raw)
        if pin is not None:
            need(ident=={k:pin[k] for k in ("bytes","sha256")},"complete source byte identity")
            need(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==pin["blob_sha"],
                 "complete original Git blob identity")
        reads.append(dict(path=str(path),identity=ident,physical={k:getattr(final,k) for k in FIELDS}))
        return raw
    try:
        contract=ROOT/"tools/public_tensor_linear_main3908_v1/contract.json"
        raw=read(contract)
        contract_raw=raw
        need(identity(raw)["sha256"]==a.contract_sha256,"exact complete component contract")
        spec=json.loads(raw)
        need(spec["schema"]=="heptatorch.linear.source-component-contract.v1"
            and spec["native_execution_enabled"] is False and spec["runtime_binding"] is None
            and spec["actual_native_qualification"] is None,
            "SOURCE component cannot inherit or invent an active image")
        lock_raw=read(ROOT/"tools/public_tensor_linear_main3908_v1/source-lock.json")
        need(identity(lock_raw)["sha256"]==a.source_lock_sha256,"exact complete publication source lock")
        lock=json.loads(lock_raw)
        need(lock["schema"]=="heptatorch.linear.source-lock.v1"
             and {key:lock["contract"][key] for key in ("bytes","sha256")}==identity(contract_raw)
             and lock["actual_native_qualification"] is None,
             "whole contract belongs to this SOURCE-only lock")
        paths=[row["path"] for row in lock["files"]]
        need(len(paths)==len(set(paths)) and lock["files_count"]==len(paths),
             "all immutable source-lock paths are unique and counted")
        for row in lock["files"]:
            read(ROOT/row["path"],row)
        report["complete_source_lock_identity"]=identity(lock_raw)
        for role,row in spec["complete_inputs"].items():
            sources[role]=read(ROOT/row["path"],row)
        for role,raw in sources.items():
            if spec["complete_inputs"][role]["path"].endswith(".py"):
                compile(raw,spec["complete_inputs"][role]["path"],"exec",dont_inherit=True,optimize=0)
        source_spec=json.loads(sources["joint_source_spec"])
        inactive=json.loads(sources["joint_runtime_profile"])
        native_map=json.loads(sources["optimizer_public_map"])
        native_derivation=json.loads(sources["optimizer_public_derivation"])
        native_row=native_derivation["Runtime"]
        need(native_row["before"]["text"].encode()==sources["original_Module_runtime"]
             and native_row["after"]["text"].encode()==sources["parent_runtime"],
             "complete c770 to exact3924 parent Runtime source chain")
        def edit_chain(before_text,after_text,edits,offset):
            current=before_text
            for edit in edits:
                at=edit[offset]
                need(type(at) is int and at>=0 and current[at:at+len(edit["before"])]==edit["before"],
                     "complete exact forward source span")
                current=current[:at]+edit["after"]+current[at+len(edit["before"]):]
            need(current==after_text,"whole forward source equality")
            for edit in reversed(edits):
                at=edit[offset]
                need(current[at:at+len(edit["after"])]==edit["after"],"complete exact inverse source span")
                current=current[:at]+edit["before"]+current[at+len(edit["after"]):]
            need(current==before_text,"whole original source inverse")
        edit_chain(native_row["before"]["text"],native_row["after"]["text"],
                   native_row["complete_edits"],"offset")
        composition=json.loads(sources["composition"])
        binding=json.loads(sources["joint_binding"])
        need(composition["qualification"]["actual_native"] is False
             and composition["qualification"]["actual_Torch"] is False,
             "SOURCE derivation does not claim runtime execution")
        for row in composition["complete_derivations"]:
            edit_chain(row["before"],row["after"],row["edits"],"at")
        runtime_row=binding["Runtime"]
        need(runtime_row["complete_before"]==composition["complete_outputs"]["tensors.py"]
             and runtime_row["complete_after"].encode()==sources["runtime"]
             and composition["complete_outputs"]["nn.py"].encode()==sources["nn"]
             and composition["complete_outputs"]["_initialization.py"].encode()==sources["initialization"],
             "complete Linear adapters and exact admission pin composition")
        edit_chain(runtime_row["complete_before"],runtime_row["complete_after"],
                   runtime_row["complete_edits"],"at")
        need(binding["source_spec"]["complete_before"]==native_derivation["source_spec"]["after"]
             and binding["source_spec"]["complete_after"].encode()==sources["joint_source_spec"],
             "complete before and after3924 source profile")
        need(source_spec["source"]==spec["candidate_HIA_source"]
             and source_spec["native_image"] is None
             and source_spec["old_image_qualification_transferred"] is False
             and source_spec["module_source"]==identity(sources["nn"])
             and source_spec["helper_sources"]["initialization"]["identity"]==identity(sources["initialization"]),
             "exact3924 image with complete Linear and initialization source binding")
        import ast
        assignments=[node for node in ast.parse(sources["runtime"]).body
                     if isinstance(node,ast.Assign)
                     and any(isinstance(target,ast.Name) and target.id=="_SPEC" for target in node.targets)]
        need(len(assignments)==1 and ast.literal_eval(assignments[0].value)==identity(sources["joint_source_spec"])
             and inactive["spec"]==identity(sources["joint_source_spec"])
             and inactive["activation"] is None and inactive["native"] is None,
             "whole runtime source profile has a new exact pin and remains inactive")
        need(len(source_spec["optimizer_sources"])==11
             and native_map["HIA_publication"]==spec["HIA_source_publication"],
             "all eleven optimizer modules belong to this same source image")
        for name,pin in source_spec["optimizer_sources"].items():
            raw=sources["optimizer/"+name]
            need(identity(raw)==pin,"unchanged whole optimizer module: "+name)
        report["complete_joint_source_binding_verified"]=True
        cut=json.loads(sources["native_source_cut"])
        need(cut["current_HIA_publication"]==spec["HIA_source_publication"]
             and cut["source"]==spec["candidate_HIA_source"],"exact published3924 candidate source")
        units={}
        for row in cut["complete_module_sources"]:
            units[row["name"]]=read(ROOT/row["repository_path"],row)
        for row in cut["complete_function_bodies"]:
            full=units[row["unit"]]
            found=full[row["parsed_source_row"]["offset"]:row["parsed_source_row"]["end"]]
            need(found==row["complete_body"].encode("ascii")
                 and identity(found)=={k:row["complete_body_identity"][k] for k in ("bytes","sha256")}
                 and b" entry(" in found.split(b"\n",1)[0]
                 and b" external()" not in found.split(b"\n",1)[0],
                 "entire selected real HIA body, not an external declaration: "+row["name"])
        controls=types.ModuleType("linear_named_NON_NATIVE_SOURCE_controls")
        controls.__file__=str(ROOT/spec["complete_inputs"]["controls"]["path"])
        exec(compile(sources["controls"],controls.__file__,"exec",dont_inherit=True,optimize=0),controls.__dict__)
        result=controls.verify(types.SimpleNamespace(need=need),
            sources["runtime"],sources["parent_runtime"],sources["nn"],sources["parent_nn"],
            sources["initialization"])
        need(result["status"]=="PASS_FINITE_CPYTHON_SOURCE_CONTROLS_ONLY"
            and result["actual_native"] is False and result["actual_Torch"] is False,
            "only named SOURCE controls executed")
        report["complete_source_controls"]=result
        reader=types.ModuleType("linear_complete_saved_reader_SOURCE")
        reader.__file__=str(ROOT/spec["complete_inputs"]["reader"]["path"])
        exec(compile(sources["reader"],reader.__file__,"exec",dont_inherit=True,optimize=0),reader.__dict__)
        reader_controls=types.ModuleType("linear_saved_reader_named_NON_NATIVE_models")
        reader_controls.__file__=str(ROOT/spec["complete_inputs"]["reader_controls"]["path"])
        exec(compile(sources["reader_controls"],reader_controls.__file__,"exec",dont_inherit=True,optimize=0),
             reader_controls.__dict__)
        reader_result=reader_controls.verify(types.SimpleNamespace(need=need,identity=identity),reader)
        need(reader_result["status"]=="PASS_NAMED_SAVED_READER_SOURCE_MODELS_ONLY"
             and reader_result["accepted"]==4 and reader_result["rejected"]==12
             and reader_result["actual_native"] is False and reader_result["actual_Torch"] is False,
             "only explicit new Generator/refusal reader SOURCE models")
        report["complete_saved_reader_controls"]=reader_result
        for row in tuple(reads):
            current=read(Path(row["path"]),None)
            need(identity(current)==row["identity"]
                 and reads[-1]["physical"]==row["physical"],"whole end-of-phase input custody")
        report.update(status="PASS_LINEAR_COMPONENT_CPYTHON_SOURCE_ONLY",
            complete_contract_identity=identity(contract_raw),
            source_body_count=len(cut["complete_function_bodies"]),
            actual_shared_Linear_cases_executed=0,
            shared_cases_declared=spec["new_shared_case_count"],
            complete_original_Module_cases_preserved=spec["original_Module_case_count"])
    except BaseException:
        report["error"]=traceback.format_exc()
        raise
    finally:
        report["complete_input_reads"]=reads
        raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
        target=out/"report.json"
        primary=sys.exception()
        try:
            with target.open("xb") as stream:
                stream.write(raw);stream.flush();os.fsync(stream.fileno())
            need(target.read_bytes()==raw,"complete SOURCE report readback")
        except BaseException as secondary:
            if primary is None:
                raise
            primary.add_note("complete SOURCE report persistence also failed: "+repr(secondary))
    print(report["status"],flush=True)


if __name__=="__main__":
    main()
