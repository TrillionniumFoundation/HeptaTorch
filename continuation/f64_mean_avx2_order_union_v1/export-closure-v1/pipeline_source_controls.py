#!/usr/bin/env python3
"""Compile and import the complete union pipeline; no native or tensor execution."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL_NAMED_BLOCKS = {
  "mean": [
    "need",
    "identity",
    "emit_complete_json",
    "fixed",
    "module",
    "complete_error",
    "fresh",
    "boundary_environment",
    "decode",
    "dtype_inputs",
    "ProgressAPI",
    "TorchAPI",
    "original_prepared",
    "mean_suite_modules",
    "validate_suite",
    "initialize_observer",
    "source",
    "child",
    "preserve_child_outputs",
    "verify_process",
    "collect",
    "main"
  ],
  "typed": [
    "need",
    "identity",
    "emit_complete_json",
    "fixed",
    "module",
    "complete_error",
    "fresh",
    "boundary_environment",
    "decode",
    "dtype_inputs",
    "ProgressAPI",
    "TorchAPI",
    "validate_suite",
    "initialize_observer",
    "source",
    "child",
    "verify_process",
    "collect",
    "main"
  ]
}

def need(value, message):
    if not value:
        raise ValueError("union pipeline source controls: " + message)

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def fact(info):
    return {key:getattr(info,key) for key in
            ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")}

def wanted(pin):
    return {key:pin[key] for key in ("blob_sha","bytes","sha256")}

def decode(raw):
    def unique(pairs):
        value={}
        for key,item in pairs:
            need(key not in value,"duplicate JSON field")
            value[key]=item
        return value
    def constant(value):
        raise ValueError("nonfinite JSON token")
    return json.loads(raw.decode("utf-8"),object_pairs_hook=unique,parse_constant=constant)

def verify_fixture(I, suite, build_pin, fixed, parent):
    need(I["suite_key"]==suite and I["build_fixture"]==build_pin,
         "exact suite and separate common build fixture")
    need(I["parent_suite_fixture"]==fixed["parent_fixtures"][suite]
         and I["candidate_component"]==fixed["candidate_component"]
         and I["union_source_inputs"]==fixed["union_source_inputs"]
         and I["source_construction"]==fixed["source_construction"],
         "explicit numerical successor component and all four original source routes")
    original=fixed["parent_suites"][suite]
    need(I["plan"]==original["plan"] and I["programs"]["suite"]==original["suite"]
         and I["programs"]["native_adapter"]==original["native_adapter"]
         and I["paired_cases"]==original["paired_cases"]
         and I["native_only_controls"]==original["native_only_controls"],
         "complete original numerical plan, comparator and native adapter")
    for key in ("plan","native_adapter_component","runtime_base","source_spec","public_contract",
                "original_roles","private_boundary","original_journal","native_observer",
                "dtype_common","fixed_reference","paired_cases","native_only_controls",
                "per_child_timeout_seconds","full_comparisons_planned",
                "complete_empty_Owner_proofs_planned","empty_owner_proofs_per_cold_execution",
                "original_private_boundary_SOURCE_controls_planned"):
        need(I[key]==parent[key],"whole original suite field " + key)
    for role in ("suite","native_adapter",("api_extension" if suite=="mean" else "source_controls")):
        need(I["programs"][role]==parent["programs"][role],"original executable suite role")

def main():
    need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__ and not sys.flags.optimize,"isolated unoptimized CPython3.12 -I -S -B")
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--input-sha256",required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    need(ROOT.resolve(strict=True)==ROOT and Path.cwd().resolve(strict=True)==ROOT,
         "exact source repository")
    out=a.output.absolute()
    need(out.resolve()==out and not out.exists(),"fresh output directory")
    out.mkdir(parents=True)
    report=dict(schema="heptatorch.f64-mean-avx2-order-union.pipeline-source-controls.v1",
        status="ENTERED",checks=[],compiled=[],imported=[],actual_CPython=True,
        HIA_compiler_executed=False,native_executed=False,Torch_executed=False,
        numerical_tensor_math_performed=False,full_PyTorch_qualification=False)
    observed={}
    def bind(pin):
        need(type(pin) is dict and type(pin.get("path")) is str and pin["path"]
             and pin["path"]!="undefined" and not Path(pin["path"]).is_absolute()
             and ".." not in Path(pin["path"]).parts,"explicit nonempty fixed bind path")
        path=ROOT/pin["path"]
        need(path.resolve(strict=True)==path and not path.is_symlink() and path.is_file(),
             "canonical complete source " + pin["path"])
        before=path.stat()
        need(0<=before.st_size<=1048576,"bounded complete physical source")
        raw=path.read_bytes()
        after=path.stat()
        need(fact(before)==fact(after) and len(raw)==before.st_size and identity(raw)==wanted(pin),
             "whole fixed source identity and stable EOF " + pin["path"])
        row=dict(pin=pin,physical=fact(after))
        if str(path) in observed:
            need(observed[str(path)]==row,"unchanged repeated complete source")
        observed[str(path)]=row
        return raw
    def passed(name, **details):
        report["checks"].append(dict(name=name,status="PASS",**details))
    try:
        input_path=HERE/"pipeline-source-input.json"
        input_raw=input_path.read_bytes()
        need(hashlib.sha256(input_raw).hexdigest()==a.input_sha256,"whole caller fixed input")
        I=decode(input_raw)
        input_pin=dict(path=input_path.relative_to(ROOT).as_posix(),**identity(input_raw))
        bind(input_pin)
        need(I["schema"]=="heptatorch.f64-mean-avx2-order-union.pipeline-source-input.v1",
             "closed source-control input")
        need(bind(I["program"])==Path(__file__).read_bytes(),"this complete source-control program")
        ready=decode(bind(I["code_ready"]))
        need(ready["status"]=="READY_FOR_PUBLICATION_AND_ACTUAL_CPYTHON_COMPILATION_NOT_NATIVE_ACCEPTANCE"
             and ready["complete_forward_inverse"]==I["code_derivation"],"exact READY code chunk")
        files={}
        for pin in ready["files"]:
            need(pin["path"] not in files,"unique READY physical file")
            files[pin["path"]]=(pin,bind(pin))
        passed("whole-ready-files",physical_files=len(files),ready=I["code_ready"])
        manifest=decode(bind(I["code_derivation"]))
        chunks=[]
        offset=0
        for ordinal,pin in enumerate(manifest["parts"]):
            need(pin["ordinal"]==ordinal and pin["offset_bytes"]==offset,"ordered complete proof parts")
            raw=bind({k:pin[k] for k in ("path","blob_sha","bytes","sha256")})
            chunks.append(raw)
            offset+=len(raw)
        proof_raw=b"".join(chunks)
        need(identity(proof_raw)==manifest["whole"],"whole logical proof bytes")
        proof=decode(proof_raw)
        parent_ready = decode(bind(I["parent_native_code_ready"]))
        parent_manifest = decode(bind(I["parent_native_code_derivation"]))
        need(parent_ready["complete_forward_inverse"] == I["parent_native_code_derivation"]
             and parent_ready["status"] ==
                 "READY_FOR_PUBLICATION_AND_ACTUAL_CPYTHON_COMPILATION_NOT_NATIVE_ACCEPTANCE",
             "complete immutable previous code READY and proof")
        parent_chunks = []
        parent_offset = 0
        for ordinal, pin in enumerate(parent_manifest["parts"]):
            need(pin["ordinal"] == ordinal and pin["offset_bytes"] == parent_offset,
                 "ordered complete parent proof parts")
            part = bind({key: pin[key] for key in ("path", "blob_sha", "bytes", "sha256")})
            parent_chunks.append(part)
            parent_offset += len(part)
        parent_raw = b"".join(parent_chunks)
        need(identity(parent_raw) == parent_manifest["whole"], "whole immutable parent proof")
        parent_proof = decode(parent_raw)
        need(len(parent_proof["rows"]) == 12 and len(proof["rows"]) == 14,
             "all twelve previous routes and two explicit additional bindings")
        for previous, current in zip(parent_proof["rows"], proof["rows"][:12]):
            need(current["role"] == previous["role"]
                 and current["before"] == previous["before"]
                 and current["prior_whole_endpoint"] == previous["after"]
                 and current["prior_literal_edit_count"] == len(previous["literal_edits"])
                 and current["literal_edits"][:len(previous["literal_edits"])]
                     == previous["literal_edits"],
                 "exact complete previous route retained before export identity propagation")
        need(proof["original_suite_function_preservation"]
                 == parent_proof["original_suite_function_preservation"]
             and proof["original_suite_retention_adaptations"]
                 == parent_proof["original_suite_retention_adaptations"]
             and proof["original_fixture_field_preservation"]
                 == parent_proof["original_fixture_field_preservation"],
             "unchanged complete numerical, comparator, Owner, and retention proof populations")
        passed("whole-previous-code-proof-and-every-intermediate-route-preserved",
               previous_rows=12, current_rows=14, parent_whole=parent_manifest["whole"])
        def derivation_pin(row,side):
            source=row[side]
            if "path" in source:
                return {k:source[k] for k in ("path","blob_sha","bytes","sha256")}
            need(side=="before" and row["role"]=="both-original-suite-collectors-under-actual13-supervisor",
                 "only the recorded original outer-input scope may omit its path")
            explicit=I["pathless_original_parent_roles"][row["role"]]
            need(wanted(source)==wanted(explicit),"exact legacy parent role and complete identity")
            return explicit
        for row in proof["rows"]:
            before=row["before"]["source"].encode("ascii")
            after=row["after"]["source"].encode("ascii")
            need(bind(derivation_pin(row,"before"))==before,
                 "whole original derivation parent")
            need(bind(derivation_pin(row,"after"))==after,
                 "whole physical derived body")
            current=before
            for ordinal, edit in enumerate(row["literal_edits"]):
                at=edit["offset"]
                old,new=edit["before"].encode("ascii"),edit["after"].encode("ascii")
                need(type(at) is int and current[at:at+len(old)]==old,"exact forward span")
                current=current[:at]+new+current[at+len(old):]
                if ordinal + 1 == row.get("prior_literal_edit_count"):
                    endpoint = row["prior_whole_endpoint"]
                    pin = {key: endpoint[key] for key in ("path", "blob_sha", "bytes", "sha256")}
                    need(current == endpoint["source"].encode("ascii") == bind(pin),
                         "whole actual previous endpoint before export propagation")
            need(current==after,"complete forward")
            for edit in reversed(row["literal_edits"]):
                at=edit["offset"]
                old,new=edit["before"].encode("ascii"),edit["after"].encode("ascii")
                need(current[at:at+len(new)]==new,"exact inverse span")
                current=current[:at]+old+current[at+len(new):]
            need(current==before,"complete inverse")
        passed("all-code-and-fixture-forwards-and-inverses",rows=len(proof["rows"]),
               whole=manifest["whole"])
        python_files=[(pin,raw) for pin,raw in files.values() if pin["path"].endswith(".py")]
        need({p["path"] for p,r in python_files}=={p["path"] for p in I["python_programs"].values()},
             "all READY Python programs are explicit complete roles")
        for pin,raw in python_files:
            compile(raw,str(ROOT/pin["path"]),"exec",dont_inherit=True,optimize=0)
            need(bind(pin)==raw,"entire compiled bytes re-read")
            report["compiled"].append(pin)
        passed("complete-ready-python-compile",programs=report["compiled"])
        for pin in I["dependencies"].values():
            bind(pin)
        modules={}
        for role in ("prepare","build","gate","qualifier","mean_driver","typed_driver","join"):
            pin=I["python_programs"][role]
            raw=bind(pin)
            name="union_pipeline_source_"+role
            need(name not in sys.modules,"fresh real source module")
            value=types.ModuleType(name)
            value.__file__=str(ROOT/pin["path"])
            exec(compile(raw,value.__file__,"exec",dont_inherit=True,optimize=0),value.__dict__)
            need(bind(pin)==raw,"whole imported code remains unchanged")
            modules[role]=value
            report["imported"].append(dict(role=role,pin=pin))
        passed("actual-seven-source-module-imports",modules=report["imported"])
        try:
            modules["qualifier"].need(False,"complete-label-control")
        except ValueError as error:
            need(str(error)=="F64 mean reduction-order union candidate admission: complete-label-control",
                 "actual generated qualifier error label and complete string")
        else:
            raise ValueError("qualifier negative control accepted")
        bad=bind(I["python_programs"]["qualifier"]).replace(
            b'raise ValueError("F64 mean reduction-order union candidate admission: " + message)',
            b'raise ValueError("unterminated-generated-label)',1)
        need(bad!=bind(I["python_programs"]["qualifier"]),"real negative malformed label mutation")
        try:
            compile(bad,"negative-unclosed-qualifier-label.py","exec",dont_inherit=True,optimize=0)
        except SyntaxError:
            pass
        else:
            raise ValueError("malformed generated string compiled")
        passed("actual-qualifier-error-and-malformed-string-rejection")
        component=decode(bind(I["runtime_component"]))
        before=bind(component["before"]["pin"])
        after=bind(component["after"]["pin"])
        edit=component["edit"]
        at=edit["offset"]
        old,new=edit["before"].encode("ascii"),edit["after"].encode("ascii")
        need(before[at:at+len(old)]==old and before[:at]+new+before[at+len(old):]==after
             and after[at:at+len(new)]==new and after[:at]+old+after[at+len(new):]==before
             and component["changed_methods"]==["Runtime._load"],"whole sole Runtime._load edit")
        compile(before,str(ROOT/component["before"]["pin"]["path"]),"exec",dont_inherit=True,optimize=0)
        compile(after,str(ROOT/component["after"]["pin"]["path"]),"exec",dont_inherit=True,optimize=0)
        passed("complete-runtime-parent-and-candidate-compile-and-one-method-inverse",
               before=component["before"]["pin"],after=component["after"]["pin"])
        fixed=modules["qualifier"].FIXED
        need(fixed["main"]["global_exports"] == 4030
             and fixed["union_source_inputs"] == I["export_closure_source_input"],
             "only the complete core-export successor is admitted")
        need(fixed["build_fixture"]==I["build_fixture"]
             and set(fixed["parent_suites"])=={"mean","typed"},"one shared build with both original suites")
        for suite in ("mean","typed"):
            value=decode(bind(I["suite_fixtures"][suite]))
            parent=decode(bind(fixed["parent_fixtures"][suite]))
            verify_fixture(value,suite,I["build_fixture"],fixed,parent)
            need(modules[suite+"_driver"].FIXTURE_NAME==suite+"-fixture-input.json"
                 and modules[suite+"_driver"].SUITE_FIXED["build_fixture"]==I["build_fixture"],
                 "imported original suite has exact independent fixture and common build")
            source_pin=I["python_programs"][suite+"_driver"]
            candidate=bind(source_pin)
            original=next(row["before"]["source"].encode("ascii") for row in proof["rows"]
                          if row["after"]["path"]==source_pin["path"])
            old_nodes={n.name:ast.get_source_segment(original.decode("ascii"),n)
                       for n in ast.parse(original).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
            new_nodes={n.name:ast.get_source_segment(candidate.decode("ascii"),n)
                       for n in ast.parse(candidate).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
            retained=proof["original_suite_function_preservation"][suite]
            need({row["name"] for row in retained}==set(ORIGINAL_NAMED_BLOCKS[suite])-{"child"}
                 and len(retained)==len(ORIGINAL_NAMED_BLOCKS[suite])-1,
                 "all original protected named bodies except the separately recovered child")
            for row in retained:
                need(old_nodes[row["name"]]==new_nodes[row["name"]],
                     "whole original source/collect/comparator body " + suite + "." + row["name"])
            adaptation=proof["original_suite_retention_adaptations"][suite]
            need(adaptation["helper"]==I["serialization_contract"],
                 "exact complete physical wire-retention helper contract")
            child_before=adaptation["whole_child_before"]["source"].encode("ascii")
            child_after=adaptation["whole_child_after"]["source"].encode("ascii")
            need(identity(child_before)==wanted(adaptation["whole_child_before"])
                 and identity(child_after)==wanted(adaptation["whole_child_after"]),
                 "both entire original and revised child bodies")
            for body,nodes in ((child_before,old_nodes),(child_after,new_nodes)):
                parsed=ast.parse(body)
                need(len(parsed.body)==1 and isinstance(parsed.body[0],ast.FunctionDef)
                     and parsed.body[0].name=="child"
                     and ast.get_source_segment(body.decode("ascii"),parsed.body[0])==nodes["child"],
                     "complete child endpoint matches the actual complete driver")
            edits=adaptation["literal_edits"]
            need(len(edits)==(2 if suite=="mean" else 1),
                 "only suite retention and mean progress retention are adapted inside the child")
            current=child_before
            for edit in edits:
                at=edit["offset"]
                old,new=edit["before"].encode("ascii"),edit["after"].encode("ascii")
                need(current[at:at+len(old)]==old,"exact child retention forward span")
                current=current[:at]+new+current[at+len(old):]
            need(current==child_after,"complete adapted original child")
            for edit in reversed(edits):
                at=edit["offset"]
                old,new=edit["before"].encode("ascii"),edit["after"].encode("ascii")
                need(current[at:at+len(new)]==new,"exact child retention inverse span")
                current=current[:at]+old+current[at+len(new):]
            need(current==child_before,"complete original child recovered")
            need(new_nodes["verify_serialized_return"].encode("ascii")+b"\n\n\n"
                 ==bind(I["serialization_contract"]),"whole actual driver helper source")
            altered=dict(value,build_fixture=fixed["parent_fixtures"]["mean"])
            try:
                verify_fixture(altered,suite,I["build_fixture"],fixed,parent)
            except ValueError:
                pass
            else:
                raise ValueError("parent component mislabel accepted as union")
        passed("both-original-suites-and-shared-build-bindings-plus-parent-mislabel-rejection")
        outer=decode(bind(I["outer_input"]))
        need(outer["wrapper"]==I["actual13_supervisor"]
             and outer["limits"]==dict(execution_seconds=3600,cleanup_seconds=30,seal_seconds=60)
             and len(outer["collectors"])==2,"unchanged actual13 outer and both complete collectors")
        bind(I["actual13_supervisor"])
        actual13=decode(bind(I["actual13_report"]))
        need(actual13["status"]=="PASS_ACTUAL_BOUNDED_PROCESS_SOURCE_CONTROLS_ONLY"
             and actual13["passed"]==13 and actual13["actual_CPython"] is True,
             "fixed actual13 source report")
        for row in outer["collectors"]:
            suite=row["key"].removeprefix("union_")
            need(row["driver"]==I["python_programs"][suite+"_driver"]
                 and row["fixture"]==I["suite_fixtures"][suite],"whole outer collector role")
        passed("unchanged-actual13-supervisor-and-two-suites")
        serialization_input=decode(bind(I["serialization_input"]))
        need(serialization_input["program"]==I["serialization_controls"]
             and serialization_input["fixed_dependencies"]["contract"]==I["serialization_contract"]
             and serialization_input["drivers"]=={
                 "mean":I["python_programs"]["mean_driver"],
                 "typed":I["python_programs"]["typed_driver"]},
             "actual file-retention controls bind the complete actual two drivers")
        for pin in serialization_input["fixed_dependencies"].values():
            bind(pin)
        retention_raw=bind(I["serialization_controls"])
        retention=types.ModuleType("actual_original_serialization_controls")
        retention.__file__=str(ROOT/I["serialization_controls"]["path"])
        exec(compile(retention_raw,retention.__file__,"exec",dont_inherit=True,optimize=0),
             retention.__dict__)
        need(retention.FIXED==serialization_input["fixed_dependencies"],
             "all exact original file readers, writers, and helper contract dependencies")
        result=retention.run(ROOT,serialization_input["drivers"],out/"serialization-controls")
        need(result["schema"]=="heptatorch.serialized-return.actual-cpython-source-controls.v1"
             and result["status"]=="PASS_ACTUAL_CPYTHON_SERIALIZATION_SOURCE_ONLY"
             and result["actual_driver_count"]==2 and result["original_guard_control_count"]==2
             and result["helper_positive_control_count"]==4
             and result["helper_rejection_control_count"]==16
             and result["actual_progress_positive_control_count"]==8
             and result["actual_progress_rejection_control_count"]==2
             and result["total_control_count"]==32
             and result["complete_python_compile_count"]==12
             and result["actual_CPython"] is True and result["actual_original_file_IO"] is True
             and result["actual_HIA_compiler"] is False and result["actual_native"] is False
             and result["actual_Torch"] is False and result["native_objects_constructed"] is False
             and result["historical_native_run_reclassified"] is False,
             "complete actual source-only original writer and retention control results")
        need(bind(I["serialization_controls"])==retention_raw,
             "whole executed file-retention control program remains unchanged")
        report["complete_serialization_controls"]=result
        passed("actual-original-file-writers-and-wire-retention-32-controls",
               total=result["total_control_count"],whole_helper=I["serialization_contract"])
        for path,row in list(observed.items()):
            bind(row["pin"])
        report["status"]="PASS_ACTUAL_COMPLETE_UNION_PIPELINE_SOURCE_ONLY"
        report["complete_physical_inputs"]=observed
    except BaseException as error:
        report["status"]="FAIL_UNION_PIPELINE_SOURCE_CONTROLS"
        report["complete_failure"]=dict(type=type(error).__name__,message=str(error),
            traceback="".join(traceback.format_exception(error)))
        raise
    finally:
        report["passed"]=sum(row["status"]=="PASS" for row in report["checks"])
        raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("utf-8")
        need(len(raw)<=524288,"bounded complete source report")
        target=out/"pipeline-source-report.json"
        with target.open("xb") as stream:
            need(stream.write(raw)==len(raw),"whole source report written")
        need(target.read_bytes()==raw,"whole source report readback")
        print(json.dumps(dict(status=report["status"],passed=report["passed"],
            actual_CPython=True,native_executed=False,Torch_executed=False),sort_keys=True),flush=True)

if __name__=="__main__":
    main()
