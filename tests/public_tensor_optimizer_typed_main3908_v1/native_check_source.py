#!/usr/bin/env python3
"""Check complete own3924 SOURCE interfaces and explicitly NON_NATIVE Python controls."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
_common=(HERE/"native_common.py").read_bytes()
if hashlib.sha256(_common).hexdigest()!="2694ab69fabf02763ac6f127923a98ecf63bb6ffd08a69e91a057b1732f44ed6":
    raise ValueError("whole own3924 source common")
C=types.ModuleType("optimizer3924_complete_source_common")
C.__file__=str(HERE/"native_common.py")
exec(compile(_common,C.__file__,"exec",dont_inherit=True,optimize=0),C.__dict__)

SOURCE=dict(bytes=12902812,sha256="9136f23b20da81992e818de62dfcdf10f571e57423786666c23b72c282a81e44")


def git_identity(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest()


def exact_text(row):
    raw=row["complete_utf8"].encode("utf-8")
    C.need(C.identity(raw)==dict(bytes=row["bytes"],sha256=row["sha256"])
           and git_identity(raw)==row["blob_sha"],"whole derivation body identity")
    return row["complete_utf8"]


def derivations(inputs,spec):
    pin=spec["complete_derivation"]
    manifest=C.decode(inputs.read(C.relative(ROOT,pin["path"]),pin))
    C.need(manifest["schema"]=="heptatorch.optimizer3924.typed-state.complete-source-derivation-parts.v1"
        and manifest["encoding"]=="ordered-utf8-concatenation"
        and manifest["scope"]=="SOURCE_ONLY","complete derivation parts")
    bodies=[];offset=0
    for ordinal,part in enumerate(manifest["parts"]):
        C.need(part["ordinal"]==ordinal and part["offset"]==offset
            and 0<part["bytes"]<=600000,"contiguous bounded whole SOURCE parts")
        raw=inputs.read(C.relative(ROOT,part["path"]),part)
        bodies.append(raw);offset+=len(raw)
    raw=b"".join(bodies)
    C.need(C.identity(raw)==dict(bytes=manifest["whole"]["bytes"],sha256=manifest["whole"]["sha256"])
        and git_identity(raw)==manifest["whole"]["blob_sha"],"entire derivation without aggregate GET")
    ledger=C.decode(raw)
    C.need(ledger["schema"]=="heptatorch.optimizer3924.typed-state.public-native-complete-derivations.v1"
        and ledger["actual_Python"] is False and ledger["actual_native"] is False
        and ledger["actual_Torch"] is False,"historical SOURCE authoring scope")
    rows=[]
    for row in ledger["rows"]:
        before=exact_text(row["before"]);after=exact_text(row["after"])
        forward=before
        for ordinal,edit in enumerate(row["complete_edits"]):
            at=edit["offset"]
            C.need(edit["ordinal"]==ordinal and type(at) is int and 0<=at<=len(forward)
                and forward[at:at+len(edit["before"])]==edit["before"],
                "complete coordinate beforeimage")
            forward=forward[:at]+edit["after"]+forward[at+len(edit["before"]):]
        C.need(forward==after,"entire forward equality")
        inverse=after
        for edit in reversed(row["complete_edits"]):
            at=edit["offset"]
            C.need(inverse[at:at+len(edit["after"])]==edit["after"],"complete coordinate afterimage")
            inverse=inverse[:at]+edit["before"]+inverse[at+len(edit["after"]):]
        C.need(inverse==before,"entire inverse equality")
        if row["current"]:
            C.need(inputs.read(C.relative(ROOT,row["path"]),row["after"])==after.encode(),
                   "entire current body equals its frozen afterimage")
        rows.append(dict(label=row["label"],path=row["path"],current=row["current"],
            before={k:row["before"][k] for k in ("blob_sha","bytes","sha256")},
            after={k:row["after"][k] for k in ("blob_sha","bytes","sha256")},
            complete_edits=len(row["complete_edits"]),whole_forward=True,whole_inverse=True))
    for row in ledger["unchanged_complete_files"]:
        inputs.read(C.relative(ROOT,row["path"]),row["whole_before_and_after"])
    C.need(len(rows)==manifest["rows"] and sum(r["complete_edits"] for r in rows)==manifest["complete_edits"],
           "entire original derivation population")
    return ledger,rows


def methods(raw):
    tree=ast.parse(raw)
    lines=raw.splitlines(keepends=True)
    result={};occurrences={}
    for cls in tree.body:
        if isinstance(cls,ast.ClassDef):
            for node in cls.body:
                if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):
                    stem=cls.name+"."+node.name
                    ordinal=occurrences.get(stem,0)
                    occurrences[stem]=ordinal+1
                    key=stem+"#"+str(ordinal)
                    first=min([node.lineno]+[item.lineno for item in node.decorator_list])
                    C.need(key not in result and first<=node.lineno<=node.end_lineno,
                           "ordered complete direct class definition")
                    result[key]="".join(lines[first-1:node.end_lineno])
    return result


def validate(spec):
    C.need(spec["candidate_source"]==SOURCE
        and spec["source_population"]==dict(core_functions=3924,objects=64,all_calls=43729,
            external_calls=32639,probe_external_calls=32646,changed_units=1,whole_unchanged_units=63),
        "exact independently generated3924 image and population")
    C.need(spec["pinned_Torch_source_tag"]=="v2.15.0"
        and [r["path"] for r in spec["pinned_Torch_source_files"]]
            ==["torch/optim/optimizer.py","torch/optim/sgd.py","torch/optim/adam.py","torch/optim/adamw.py"],
        "all four exact fixed Torch optimizer source files")
    C.need(len(spec["installed_package"])==22
        and spec["actual_gate"]["shared_reference_cases"]==30
        and spec["actual_gate"]["exact_comparisons"]==60
        and spec["actual_gate"]["original_Owners_per_native_worker"]==4,
        "complete package and finite joint execution scope")
    C.need(len(spec["shared_scenarios"])==len(set(spec["shared_scenarios"]))==30
        and spec["typed_policy"]==dict(SGD_parameter_dtypes=[0],AdamW_parameter_dtypes=[0,4],
            moment_dtype="parameter",scalar_step_dtypes=[0,4],cast_opcode=60018,
            import_opcode=60202,Python_tensor_arithmetic=False),
        "exact typed algorithm/width/cast/independent-step contract")
    C.need(spec["actual_native_qualified"] is False
        and spec["actual_Module_Torch_qualified"] is False
        and spec["actual_Optimizer_Torch_qualified"] is False
        and spec["old_image_qualification_transferred"] is False,
        "SOURCE cannot grant prior image, Module or optimizer qualification")


def check(args):
    spec,inputs=C.sources(args.contract_sha256)
    output=args.output.absolute()
    C.need(output.resolve()==output and not output.exists(),"new complete SOURCE report")
    output.mkdir(parents=True)
    report=dict(schema="heptatorch.optimizer3924.typed-state.public-native-source-interface.v1",status="FAIL",
        actual_Python_SOURCE=True,actual_native=False,actual_Torch=False,
        actual_compiler=False,actual_Owner_started=False,native_image=None,
        full_Optimizer_qualified=False,full_Module_qualified=False,
        old_image_qualification_transferred=False)
    primary=None
    try:
        validate(spec)
        compiled=[]
        all_files=dict(spec["production_files"])
        for path,pin in spec["basis_files"].items():
            C.need(path not in all_files or all_files[path]==pin,"no ambiguous SOURCE path identity")
            all_files[path]=pin
        for path,pin in all_files.items():
            if path.endswith(".py"):
                raw=inputs.read(C.relative(ROOT,path),pin)
                compile(raw,str(C.relative(ROOT,path)),"exec",dont_inherit=True,optimize=0)
                compiled.append(dict(path=path,identity=C.identity(raw)))
        ledger,edits=derivations(inputs,spec)
        runtime=next(row for row in ledger["rows"] if row["label"]=="own3924 Runtime to typed3924 Runtime")
        before,after=methods(runtime["before"]["complete_utf8"]),methods(runtime["after"]["complete_utf8"])
        C.need(list(before)==list(after) and len(after)==123
            and sum(k.startswith("Tensor.") for k in after)==50
            and sum(k.startswith("Runtime.") for k in after)==72
            and sum(k.startswith("NativeError.") for k in after)==1,
            "all123 Module direct definitions retain their exact class order")
        C.need(all(before[name]==after[name] for name in before if name!="Runtime._load#0"),
               "all122 Tensor/Module methods and original Owner/session bodies unchanged")
        C.need(after["Tensor.grad#0"].lstrip().startswith("@property\n")
            and after["Tensor.grad#1"].lstrip().startswith("@grad.setter\n"),
            "both original gradient property definitions and decorators are retained")
        for label in ("_decode","_read","_identity","_need"):
            left=[n for n in ast.parse(runtime["before"]["complete_utf8"]).body
                  if isinstance(n,ast.FunctionDef) and n.name==label]
            right=[n for n in ast.parse(runtime["after"]["complete_utf8"]).body
                   if isinstance(n,ast.FunctionDef) and n.name==label]
            C.need(len(left)==len(right)==1
                and ast.get_source_segment(runtime["before"]["complete_utf8"],left[0])
                    ==ast.get_source_segment(runtime["after"]["complete_utf8"],right[0]),
                "complete unchanged original top-level helper: "+label)
        scenario_path="tests/public_tensor_optimizer_typed_main3908_v1/scenarios.py"
        scenario_pin=spec["production_files"][scenario_path]
        scenario=inputs.module(C.relative(ROOT,scenario_path),scenario_pin,"optimizer3924_source_scenarios")
        C.need(list(scenario.CASE_NAMES)==spec["shared_scenarios"] and len(scenario.CASE_NAMES)==30,
               "exact complete shared scenario order")
        installed=spec["installed_package"]
        source= C.decode(inputs.read(C.relative(ROOT,installed[
            "heptatorch/profiles/optimizer-state-source-spec.json"]["path"]),installed[
            "heptatorch/profiles/optimizer-state-source-spec.json"]))
        pending=C.decode(inputs.read(C.relative(ROOT,installed[
            "heptatorch/profiles/optimizer-state-runtime.json"]["path"]),installed[
            "heptatorch/profiles/optimizer-state-runtime.json"]))
        template=C.decode(inputs.read(C.relative(ROOT,installed[
            "heptatorch/profiles/optimizer-native-source-contract.json"]["path"]),installed[
            "heptatorch/profiles/optimizer-native-source-contract.json"]))
        C.need(source["source"]==template["candidate_source"]==SOURCE
            and pending["activation"] is None and pending["native"] is None
            and template["native_execution_enabled"] is False
            and template["actual_source_qualification"] is None,
            "the fixed SOURCE template never reuses any previous image")
        C.need(source["native_image"] is None and source["source_only"] is True
            and source["new_population"]["external_calls"]==32639
            and source["original_limits"]["strict_external_calls"]==32768,
            "complete strict external and image bounds")
        protocol_path="tests/public_tensor_optimizer_typed_main3908_v1/native_source_controls.py"
        protocol_pin=spec["production_files"][protocol_path]
        protocol=inputs.module(C.relative(ROOT,protocol_path),protocol_pin,"optimizer3924_protocol_controls")
        protocol_result=protocol.run(C,inputs,spec)
        C.need(protocol_result["actual_native"] is False and protocol_result["actual_Torch"] is False
            and protocol_result["actual_Owner_started"] is False,
            "explicit packet and saved-metadata controls do not execute a Tensor")
        controls_pin=spec["interface_controls"]
        controls=inputs.module(C.relative(ROOT,controls_pin["path"]),controls_pin,"optimizer3924_interface_controls")
        sources={name:inputs.read(C.relative(ROOT,pin["path"]),pin).decode("utf-8")
                 for name,pin in spec["optimizer_sources"].items()}
        archived=C.decode(inputs.read(C.relative(ROOT,spec["archived_adapter"]["path"]),spec["archived_adapter"]))
        interface_result=controls.run(sources,archived["complete_sources"])
        C.need(interface_result["actual_native"] is False and interface_result["actual_Torch"] is False
            and interface_result["actual_tensor_math"] is False
            and interface_result["actual_Owner_started"] is False
            and interface_result["original_complete_result"]["actual_math_qualification"] is False,
            "real public Python state semantics against explicit NON_NATIVE models only")
        refusals=[]
        for label,field,value in (
            ("foreign-source","candidate_source",dict(bytes=1,sha256="0"*64)),
            ("foreign-population","source_population",dict(spec["source_population"],external_calls=32540)),
            ("old-image-qualification","old_image_qualification_transferred",True),
            ("promoted-optimizer","actual_Optimizer_Torch_qualified",True)):
            candidate=dict(spec);candidate[field]=value
            try:validate(candidate)
            except ValueError as error:refusals.append(dict(label=label,error=str(error),classification="NON_NATIVE_METADATA"))
            else:raise ValueError("missing source rejection: "+label)
        report.update(status="PASS_COMPLETE_TYPED3924_PUBLIC_NATIVE_SOURCE_INTERFACE_ONLY",
            source_contract=C.identity(inputs.read(ROOT/"tools/public_tensor_optimizer_typed_main3908_v1/native-interface-contract.json")),
            candidate_source=SOURCE,complete_compiled_sources=compiled,
            complete_derivations=edits,complete_runtime_direct_methods=list(after),
            complete_unchanged_native_files=ledger["unchanged_complete_files"],
            complete_protocol_controls=protocol_result,complete_interface_controls=interface_result,
            complete_source_refusals=refusals,shared_scenarios=spec["shared_scenarios"],
            complete_inputs_after=inputs.recheck())
        return report
    except BaseException as error:
        primary=error;report["error"]=traceback.format_exc()
        raise
    finally:
        report["complete_inputs"]=inputs.rows
        try:C.write(output/"source.json",report)
        except BaseException as error:
            if primary is not None:primary.add_note("complete source report persistence also failed: "+repr(error))
            else:raise


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--contract-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    result=check(args)
    print(result["status"],flush=True)


if __name__=="__main__":
    main()
