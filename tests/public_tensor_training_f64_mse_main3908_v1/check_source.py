#!/usr/bin/env python3
"""Check the complete unified3991 MSE public sources and explicit NON_NATIVE controls."""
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
_common=(HERE/"common.py").read_bytes()
if hashlib.sha256(_common).hexdigest()!="5d7de06c99f9aab6705eb4f9bd691bb0a335b721977fa4c7f26997200b2b7d3d":
    raise ValueError("whole own3924 source common")
C=types.ModuleType("optimizer3924_complete_source_common")
C.__file__=str(HERE/"common.py")
exec(compile(_common,C.__file__,"exec",dont_inherit=True,optimize=0),C.__dict__)

SOURCE=dict(bytes=13219091,sha256="af33a965d94e5757474dcc3d7c523d9b8066f699be9efd10f6551329c08f6e54")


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
    C.need(manifest["schema"]=="heptatorch.training-unified.complete-source-derivation-parts.v1"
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
    C.need(ledger["schema"]=="heptatorch.training-unified.complete-source-derivations.v1"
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
            C.need(historical_read(inputs,spec,row["path"],row["after"])==after.encode(),
                   "entire current body equals its frozen afterimage")
        rows.append(dict(label=row["label"],path=row["path"],current=row["current"],
            before={k:row["before"][k] for k in ("blob_sha","bytes","sha256")},
            after={k:row["after"][k] for k in ("blob_sha","bytes","sha256")},
            complete_edits=len(row["complete_edits"]),whole_forward=True,whole_inverse=True))
    for row in ledger["unchanged_complete_files"]:
        historical_read(inputs,spec,row["path"],row["whole_before_and_after"])
    C.need(len(rows)==manifest["rows"] and sum(r["complete_edits"] for r in rows)==manifest["complete_edits"],
           "entire original derivation population")
    C.need(set(spec["historical_complete_sources"])==
        {row["path"] for row in ledger["rows"] if row["current"]} |
        {row["path"] for row in ledger["unchanged_complete_files"]},
        "exact entire historical source map; no hidden fallback to current paths")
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
        and spec["source_population"]==dict(core_functions=3991,native_definitions=4019,
            global_exports=4002,all_calls=44969,external_calls=32313,objects=64,
            changed_units=4,whole_unchanged_units=60),
        "exact independent3963 source and complete native/probe populations")
    C.need(spec["pinned_Torch_source_tag"]=="v2.15.0"
        and [r["path"] for r in spec["pinned_Torch_source_files"]]
            ==["torch/optim/optimizer.py","torch/optim/sgd.py","torch/optim/adam.py","torch/optim/adamw.py"],
        "all four exact fixed Torch optimizer source files")
    C.need(len(spec["installed_package"])==23
        and spec["population_order"]==["optimizer","linear","cumsum","training"]
        and {k:v["count"] for k,v in spec["populations"].items()}
            ==dict(optimizer=30,linear=70,cumsum=30,training=5)
        and spec["actual_gate"]["supervised_processes"]==12
        and spec["actual_gate"]["exact_comparisons"]==270
        and spec["actual_gate"]["family_process_isolation"] is True,
        "all original30/70/30 plus five same-Owner cases in independent family processes")
    for key,count in (("optimizer",30),("linear",70),("cumsum",30),("training",5)):
        names=spec["populations"][key]["names"]
        C.need(len(names)==len(set(names))==count,"complete unique population names: "+key)
    C.need(spec["typed_policy"]==dict(SGD_parameter_dtypes=[0],AdamW_parameter_dtypes=[0,4],
        moment_dtype="parameter",scalar_step_dtypes=[0,4],cast_opcode=60018,
        import_opcode=60202,Python_tensor_arithmetic=False),
        "the complete typed optimizer policy is retained")
    C.need(spec["native_execution_enabled"] is False
        and spec["actual_native_qualification"] is None and spec["actual_Torch_qualification"] is None
        and spec["old_image_qualification_transferred"] is False
        and spec["full_Optimizer_qualified"] is False and spec["full_training_qualified"] is False,
        "SOURCE cannot grant an old image or a new native/reference qualification")
    C.need(spec["clone_contract"]==dict(dtypes=[0,4],layout="canonical-contiguous-only",
        independent_storage=True,new_version_zero=True,complete_source_metadata_unchanged=True,
        noncontiguous_preserve_format_supported=False),
        "clone's actual native18 layout and lifetime boundary stays explicit")
    C.need(spec["new_training_default_policy"]==dict(each_case="float32",
        native_getter=60081,native_setter=60080,restore_previous=True,
        primary_and_secondary_exceptions_separate=True),
        "each new case sets and restores native and reference scalar defaults")
    C.need(spec["f64_mse_mean"]["profile_id"]=="x86-avx2-f64-sum-ilp4-serial-v1"
        and spec["f64_mse_mean"]["effective_sum_lanes"]==4
        and spec["f64_mse_mean"]["reference_threads"]==1
        and spec["f64_mse_mean"]["opcode"]==16 and spec["f64_mse_mean"]["node_kind"]==63292
        and spec["f64_mse_mean"]["public_wire_lane_argument"] is False
        and spec["MSE_actual_gate"]==dict(fixed_reference_cases=21,native_MSE_cases=15,
            shared_parameter_cases=1,MSE_comparisons=30,shared_comparisons=2,
            supervised_processes=6,requires_original135_comparisons=270,
            requires_separate126_comparisons=252,reference_only_ordinals=[0,1,2,3,4,19]),
        "new finite MSE population is separate from all unchanged previous gates")


def load_populations(inputs,spec):
    result={}
    for name,pin in spec["population_modules"].items():
        if name=="cumsum_actions":
            continue
        result[name]=inputs.module(C.relative(ROOT,pin["path"]),pin,"training_source_check_"+name)
    C.need("population" not in sys.modules,"fresh original cumsum import name")
    sys.modules["population"]=result["cumsum_population"]
    try:
        pin=spec["population_modules"]["cumsum_actions"]
        result["cumsum_actions"]=inputs.module(C.relative(ROOT,pin["path"]),pin,
                                               "training_source_check_original_actions")
    finally:
        del sys.modules["population"]
    return result



def historical_read(inputs,spec,path,pin):
    saved=spec["historical_complete_sources"][path]
    C.need({key:saved[key] for key in ("blob_sha","bytes","sha256")}==
           {key:pin[key] for key in ("blob_sha","bytes","sha256")},
           "complete historical source identity is never inferred from a current path")
    return inputs.read(C.relative(ROOT,saved["path"]),saved)


def new_derivations(inputs,spec):
    pin=spec["new_complete_derivation"]
    manifest=C.decode(inputs.read(C.relative(ROOT,pin["path"]),pin))
    C.need(manifest["schema"]=="heptatorch.training-unified.complete-source-derivation-parts.v1"
        and manifest["encoding"]=="ordered-utf8-concatenation" and manifest["scope"]=="SOURCE_ONLY",
        "complete new public derivation parts")
    chunks=[];offset=0
    for ordinal,part in enumerate(manifest["parts"]):
        C.need(part["ordinal"]==ordinal and part["offset"]==offset and 0<part["bytes"]<=600000,
               "contiguous whole new derivation parts")
        raw=inputs.read(C.relative(ROOT,part["path"]),part)
        chunks.append(raw);offset+=len(raw)
    raw=b"".join(chunks)
    C.need(C.identity(raw)=={k:manifest["whole"][k] for k in ("bytes","sha256")}
        and git_identity(raw)==manifest["whole"]["blob_sha"],"complete new derivation identity")
    ledger=C.decode(raw)
    C.need(ledger["schema"]=="heptatorch.training-unified.complete-source-derivations.v1"
        and ledger["actual_Python"] is False and ledger["actual_native"] is False
        and ledger["actual_Torch"] is False,"new derivation scope is SOURCE authoring only")
    results=[]
    for row in ledger["rows"]:
        before=exact_text(row["before"]);after=exact_text(row["after"]);forward=before
        for ordinal,edit in enumerate(row["complete_edits"]):
            at=edit["offset"]
            C.need(edit["ordinal"]==ordinal and type(at) is int and 0<=at<=len(forward)
                and forward[at:at+len(edit["before"])]==edit["before"],
                "each complete new coordinate beforeimage")
            forward=forward[:at]+edit["after"]+forward[at+len(edit["before"]):]
        C.need(forward==after,"whole new public forward derivation")
        inverse=after
        for edit in reversed(row["complete_edits"]):
            at=edit["offset"]
            C.need(inverse[at:at+len(edit["after"])]==edit["after"],"complete new inverse afterimage")
            inverse=inverse[:at]+edit["before"]+inverse[at+len(edit["after"]):]
        C.need(inverse==before,"whole new public inverse derivation")
        if row["current"]:
            C.need(inputs.read(C.relative(ROOT,row["path"]),row["after"])==after.encode("utf-8"),
                   "the complete current public body equals this exact final afterimage")
        results.append(dict(label=row["label"],path=row["path"],current=row["current"],
            before={k:row["before"][k] for k in ("blob_sha","bytes","sha256")},
            after={k:row["after"][k] for k in ("blob_sha","bytes","sha256")},
            complete_edits=len(row["complete_edits"]),whole_forward=True,whole_inverse=True))
    for row in ledger["unchanged_complete_files"]:
        inputs.read(C.relative(ROOT,row["path"]),row["whole_before_and_after"])
    C.need(len(results)==manifest["rows"]
        and sum(row["complete_edits"] for row in results)==manifest["complete_edits"],
        "all complete new public derivation rows and edits")
    return ledger,results


def mse_source_controls(inputs,spec,old_runtime,source,new_ledger):
    installed=spec["installed_package"]
    runtime_pin=installed["heptatorch/tensors.py"]
    runtime_path=C.relative(ROOT,runtime_pin["path"])
    runtime_raw=inputs.read(runtime_path,runtime_pin)
    before,after=methods(old_runtime),methods(runtime_raw.decode("utf-8"))
    changed={"Runtime._load#0","Runtime.mse_loss#0"}
    C.need(len(before)==len(after)==158 and list(before)==list(after)
        and all(before[key]==after[key] for key in before if key not in changed)
        and all(before[key]!=after[key] for key in changed),
        "all158 direct methods retained; only exact-image load and MSE implementation changed")
    functional=next(row for row in new_ledger["rows"] if row["label"]=="functional F64 MSE opcode16")
    functional_methods=methods(functional["after"]["complete_utf8"])
    C.need(functional["before"]["complete_utf8"]==old_runtime
        and after["Runtime.mse_loss#0"]==functional_methods["Runtime.mse_loss#0"],
        "complete reviewed F64 MSE implementation is preserved through admission binding")
    policy=source["f64_mse_mean"]
    C.need(policy==spec["f64_mse_mean"] and policy["source"]==SOURCE
        and policy["profile_id"]=="x86-avx2-f64-sum-ilp4-serial-v1"
        and policy["effective_sum_lanes"]==4 and policy["reference_threads"]==1
        and policy["opcode"]==16 and policy["node_kind"]==63292
        and policy["public_wire_lane_argument"] is False,
        "immutable compiled F64 MSE policy, no caller-selected lane backend")
    def module(role):
        pin=spec["mse_modules"][role]
        return inputs.module(C.relative(ROOT,pin["path"]),pin,"mse_SOURCE_"+role)
    def data(role):
        pin=spec["mse_modules"][role]
        return inputs.read(C.relative(ROOT,pin["path"]),pin)
    population=C.decode(data("fixed21"))
    shared=C.decode(data("shared_fixture"))
    C.need(population["case_count"]==len(population["cases"])==21
        and [row["ordinal"] for row in population["cases"]]==list(range(21))
        and len({row["id"] for row in population["cases"]})==21
        and shared["case_count"]==len(shared["cases"])==1,
        "complete unchanged21 reference population and separate shared-Parameter case")
    adapter=module("adapter_controls").run(runtime_path)
    reader=module("mse_reader_controls").run(data("mse_reader"),population)
    profile=module("reference_profile_controls").run(
        data("historical_reference_profile"),data("reference_profile"))
    refusal=module("refusal_controls").run(
        data("native_observer"),data("wire_reader"),data("original_reader"))
    C.need(adapter["count"]==27 and reader["model_cases"]==22 and profile["model_cases"]==14
        and refusal["cases"]==23 and refusal["actual_complete_Owner_parser"] is False
        and all(value["actual_native"] is False and value["actual_Torch"] is False
                for value in (adapter,reader,profile,refusal)),
        "27/22/14/23 exact SOURCE-only method, reader, profile and refusal controls")
    return dict(complete_runtime_direct_methods=list(after),changed_methods=sorted(changed),
        complete_adapter_controls=adapter,complete_MSE_reader_controls=reader,
        complete_reference_profile_controls=profile,complete_Saved_refusal_controls=refusal,
        fixed21_reference_population=population,separate_shared_parameter_population=shared,
        native_MSE_ordinals=list(range(5,19))+[20],reference_only_ordinals=[0,1,2,3,4,19],
        actual_native=False,actual_Torch=False,image_qualified=False)

def check(args):
    spec,inputs=C.sources(args.contract_sha256)
    output=args.output.absolute()
    C.need(output.resolve()==output and not output.exists(),"new complete unified SOURCE report")
    output.mkdir(parents=True)
    report=dict(schema="heptatorch.training-unified.public-source-interface.v1",status="FAIL",
        actual_Python_SOURCE=True,actual_native=False,actual_Torch=False,actual_compiler=False,
        actual_Owner_started=False,native_image=None,full_training_qualified=False,
        full_Optimizer_qualified=False,full_Module_qualified=False,
        old_image_qualification_transferred=False)
    primary=None
    try:
        validate(spec)
        compiled=[]
        all_files=dict(spec["production_files"])
        for path,pin in spec["basis_files"].items():
            C.need(path not in all_files or all_files[path]==pin,"unambiguous complete source identity")
            all_files[path]=pin
        for path,pin in all_files.items():
            if path.endswith(".py"):
                raw=inputs.read(C.relative(ROOT,path),pin)
                compile(raw,str(C.relative(ROOT,path)),"exec",dont_inherit=True,optimize=0)
                compiled.append(dict(path=path,identity=C.identity(raw)))
        ledger,edits=derivations(inputs,spec)
        runtime=next(row for row in ledger["rows"]
            if row["label"]=="complete F64 Runtime to same-image training Runtime")
        before=methods(runtime["before"]["complete_utf8"])
        after=methods(runtime["after"]["complete_utf8"])
        changed=["Tensor.__init__#0","Tensor.retain_grad#0","Runtime._retain_grad#0",
                 "Runtime._matmul#0","Runtime._sum#0","Runtime._as_strided#0",
                 "Runtime._view#0","Runtime._load#0"]
        added=["Tensor.clone#0","Runtime._clone#0","Tensor.cumsum#0","Runtime._cumsum#0"]
        C.need(len(before)==154 and len(after)==158
            and set(after)-set(before)==set(added)
            and [k for k in after if k in before]==list(before),
            "all154 original direct definitions retain order; exactly four public helpers added")
        C.need(all(before[k]==after[k] for k in before if k not in changed)
            and all(before[k]!=after[k] for k in changed),
            "146 complete original methods unchanged; eight explicit functional/admission changes")
        C.need(after["Tensor.grad#0"].lstrip().startswith("@property\n")
            and after["Tensor.grad#1"].lstrip().startswith("@grad.setter\n"),
            "both complete gradient property definitions are retained by occurrence")
        for name in ("_decode","_read","_identity","_need"):
            left=[n for n in ast.parse(runtime["before"]["complete_utf8"]).body
                  if isinstance(n,ast.FunctionDef) and n.name==name]
            right=[n for n in ast.parse(runtime["after"]["complete_utf8"]).body
                   if isinstance(n,ast.FunctionDef) and n.name==name]
            C.need(len(left)==len(right)==1
                and ast.get_source_segment(runtime["before"]["complete_utf8"],left[0])
                    ==ast.get_source_segment(runtime["after"]["complete_utf8"],right[0]),
                "whole unchanged top-level helper including nested pairs: "+name)
        bridge=next(row for row in ledger["rows"]
                    if row["label"]=="typed optimizer bridge same Owner exact3960 admission")
        C.need(methods(bridge["before"]["complete_utf8"])==methods(bridge["after"]["complete_utf8"]),
            "every whole typed optimizer Backend method is unchanged")
        installed=spec["installed_package"]
        def package(name):
            pin=installed["heptatorch/"+name]
            return inputs.read(C.relative(ROOT,pin["path"]),pin)
        source=C.decode(package("profiles/training-source-spec.json"))
        pending=C.decode(package("profiles/training-runtime.json"))
        template=C.decode(package("profiles/training-native-source-contract.json"))
        interface=C.decode(inputs.read(C.relative(ROOT,spec["complete_lowlevel_interface"]["path"]),
                                       spec["complete_lowlevel_interface"]))
        C.need(source["source"]==template["candidate_source"]==
                {key:interface["source"][key] for key in ("bytes","sha256")}==SOURCE
            and source["packing_strategy"]==template["packing_strategy"]==interface["packing_strategy"]
            and interface["complete_counts"]==spec["source_population"]
            and source["new_population"]==dict(interface["complete_counts"],
                probe_all_calls=interface["qualification_only_counts"]["all_calls"],
                probe_external_calls=interface["qualification_only_counts"]["external_calls"])
            and interface["qualification_only_counts"]==dict(core_functions=3991,
                native_definitions=4020,global_exports=4003,all_calls=44977,
                external_calls=32320,objects=64)
            and source["native_image"] is None and source["source_only"] is True
            and pending["activation"] is None and pending["native"] is None
            and template["native_execution_enabled"] is False
            and template["actual_source_qualification"] is None,
            "only this exact3991 composition and packing; no inherited actual qualification")
        C.need(source["original_limits"]["strict_external_calls"]==32768
            and source["original_limits"]["objects"]==64
            and source["original_limits"]["stack_bytes"]==8388608
            and source["original_limits"]["image_bytes"]==16777216,
            "all original hard native limits")
        modules=load_populations(inputs,spec)
        observer_pin=spec["production_files"]["tests/public_tensor_training_f64_mse_main3908_v1/observe.py"]
        observer=inputs.module(C.relative(ROOT,observer_pin["path"]),observer_pin,"training_source_observer")
        for name in spec["population_order"]:
            C.need(observer.names(name,modules)==spec["populations"][name]["names"],
                "entire original or new fixed population order: "+name)
        protocol_pin=spec["production_files"]["tests/public_tensor_training_f64_mse_main3908_v1/protocol_controls.py"]
        protocol=inputs.module(C.relative(ROOT,protocol_pin["path"]),protocol_pin,"training_packet_controls")
        protocol_result=protocol.run(C,inputs,spec)
        controls_pin=spec["interface_controls"]
        controls=inputs.module(C.relative(ROOT,controls_pin["path"]),controls_pin,"training_interface_controls")
        sources={name:inputs.read(C.relative(ROOT,pin["path"]),pin).decode("utf-8")
                 for name,pin in spec["optimizer_sources"].items()}
        archived=C.decode(inputs.read(C.relative(ROOT,spec["archived_adapter"]["path"]),spec["archived_adapter"]))
        interface_result=controls.run(sources,archived["complete_sources"])
        boundary_pin=spec["production_files"]["tests/public_tensor_training_f64_mse_main3908_v1/boundary_controls.py"]
        boundary=inputs.module(C.relative(ROOT,boundary_pin["path"]),boundary_pin,"training_boundary_controls")
        cases_pin=spec["population_modules"]["training_cases"]
        boundary_result=boundary.check(runtime["after"]["complete_utf8"],
            inputs.read(C.relative(ROOT,cases_pin["path"]),cases_pin).decode("utf-8"))
        current_runtime=next(row for row in ledger["rows"]
            if row["label"]=="current3960 Runtime to current3963 cumsum Runtime")
        current_before=methods(current_runtime["before"]["complete_utf8"])
        current_after=methods(current_runtime["after"]["complete_utf8"])
        current_changed=["Tensor.cumsum#0","Runtime._cumsum#0","Runtime._load#0"]
        C.need(len(current_before)==len(current_after)==158
            and list(current_before)==list(current_after)
            and all(current_before[name]==current_after[name] for name in current_before if name not in current_changed)
            and all(current_before[name]!=current_after[name] for name in current_changed),
            "all158 current definitions: only cumsum and exact-image load changed")
        new_ledger,new_edits=new_derivations(inputs,spec)
        mse_result=mse_source_controls(inputs,spec,current_runtime["after"]["complete_utf8"],source,new_ledger)
        cumsum_controls_pin=spec["production_files"]["tests/public_tensor_training_f64_mse_main3908_v1/cumsum_runtime_controls.py"]
        cumsum_controls=inputs.module(C.relative(ROOT,cumsum_controls_pin["path"]),
            cumsum_controls_pin,"training3963_exact_cumsum_controls")
        cumsum_result=cumsum_controls.check(package("tensors.py").decode("utf-8"))
        C.need(cumsum_result["cases"]==24 and cumsum_result["actual_native"] is False
            and cumsum_result["actual_Torch"] is False and cumsum_result["qualification_granted"] is False,
            "24 explicit current3963 Runtime NON_NATIVE postcondition controls")
        reader_pin=spec["production_files"]["tests/public_tensor_training_f64_mse_main3908_v1/training_readback.py"]
        reader=inputs.module(C.relative(ROOT,reader_pin["path"]),reader_pin,"training_source_reader")
        rc_pin=spec["production_files"]["tests/public_tensor_training_f64_mse_main3908_v1/training_reader_controls.py"]
        rc=inputs.module(C.relative(ROOT,rc_pin["path"]),rc_pin,"training_reader_controls")
        reader_result=rc.check(C,reader)
        for label,value in (("protocol",protocol_result),("interface",interface_result),
                            ("boundary",boundary_result),("reader",reader_result)):
            C.need(value["actual_native"] is False and value["actual_Torch"] is False,
                "explicit NON_NATIVE SOURCE controls: "+label)
        C.need(interface_result["actual_tensor_math"] is False
            and interface_result["actual_Owner_started"] is False
            and interface_result["original_complete_result"]["actual_math_qualification"] is False
            and boundary_result["cases"]==20 and reader_result["cases"]==27,
            "all original interface controls and new bounded20/27 model populations")
        refusals=[]
        import copy
        for label,field,value in (
            ("foreign-source","candidate_source",dict(bytes=1,sha256="0"*64)),
            ("wrong-call-population","source_population",dict(spec["source_population"],external_calls=32639)),
            ("old-image-qualification","old_image_qualification_transferred",True),
            ("promoted-native","actual_native_qualification",{}),
            ("source-enables-native","native_execution_enabled",True),
            ("reordered-populations","population_order",list(reversed(spec["population_order"]))),
            ("noncontiguous-clone-claim","clone_contract",dict(spec["clone_contract"],noncontiguous_preserve_format_supported=True)),
            ("default-not-restored","new_training_default_policy",dict(spec["new_training_default_policy"],restore_previous=False)),
            ("unbound-MSE-lanes","f64_mse_mean",dict(spec["f64_mse_mean"],effective_sum_lanes=8))):
            candidate=copy.deepcopy(spec);candidate[field]=value
            try:validate(candidate)
            except ValueError as error:refusals.append(dict(label=label,error=str(error),classification="NON_NATIVE_METADATA"))
            else:raise ValueError("missing source refusal: "+label)
        report.update(status="PASS_COMPLETE_UNIFIED3991_PUBLIC_SOURCE_INTERFACE_ONLY",
            source_contract=C.identity(inputs.read(ROOT/"tools/public_tensor_training_f64_mse_main3908_v1/contract.json")),
            candidate_source=SOURCE,source_population=spec["source_population"],
            complete_compiled_sources=compiled,complete_derivations=edits,
            complete_runtime_direct_methods=mse_result["complete_runtime_direct_methods"],
            complete_new_MSE_derivations=new_edits,complete_MSE_SOURCE_controls=mse_result,
            complete_unchanged_files=ledger["unchanged_complete_files"],
            complete_protocol_controls=protocol_result,complete_interface_controls=interface_result,
            complete_boundary_controls=boundary_result,complete_reader_controls=reader_result,
            complete_current_cumsum_controls=cumsum_result,
            complete_source_refusals=refusals,populations=spec["populations"],
            family_process_isolation=spec["actual_gate"]["family_process_isolation"],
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
