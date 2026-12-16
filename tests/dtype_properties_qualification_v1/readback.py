#!/usr/bin/env python3
"""Complete pure readback of eight exports, both cold chains and independent native/property references."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
CORE = ROOT / "tools/current_runtime/dtype_properties_v1"
BASE = ROOT / "tools/current_runtime/public_dtype_sysv_v1/build.py"
BASE_SHA = "c439f8354c0c2f94f2b3d32d0f7d8590ca5047c5ee5806db47861840c8adf19f"


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def same(left,right):
    return json.dumps(left,sort_keys=True,separators=(",",":"),allow_nan=False) == \
           json.dumps(right,sort_keys=True,separators=(",",":"),allow_nan=False)


def bootstrap():
    raw = BASE.read_bytes()
    need(sha(raw) == BASE_SHA,"whole original complete input and owner reader")
    spec = importlib.util.spec_from_file_location("argument_readback_original_builder",BASE)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw,str(BASE),"exec",dont_inherit=True,optimize=0),value.__dict__)
    need(BASE.read_bytes() == raw,"whole original reader source unchanged")
    return value


def executions(directory,expected,targets,inputs,builder,old_elf,upstream,shared_reader):
    owned = shared_reader.owned
    need([row["label"] for row in expected["processes"]] == [row[0] for row in targets],
         "all actual compiler and standalone shared-linker execution stages in exact order")
    for item,(label,image,payload,output,code) in zip(expected["processes"],targets):
        process_directory = directory / label
        request = inputs.json(process_directory / "request.json")
        need(request == dict(executable=str(image),executable_sha256=sha(inputs.read(image)),
            input=str(process_directory / "stdin.raw"),input_sha256=sha(payload),
            mode="ordinary",arguments=[]),"complete actual filter request matches its exact native image")
        need(inputs.read(request["input"]) == payload,"entire actual filter input")
        argv = [sys.executable,"-I","-S","-B",
                str(upstream / "tools/hia_selfhost_cli_child.py"),"--request",
                str(process_directory / "request.json"),"--sha256",
                sha(inputs.read(process_directory / "request.json"))]
        environment = {"PATH":"/usr/bin:/bin","HOME":str(process_directory),
                       "LANG":"C.UTF-8","LC_ALL":"C.UTF-8","TZ":"UTC"}
        actual = owned(process_directory,item["receipt"],inputs,builder,argv,process_directory,
                       15,upstream,expected=code,environment=environment)
        receipt = item["receipt"]
        need(actual == output and receipt["input_sha256"] == sha(payload)
             and receipt["executable_sha256"] == request["executable_sha256"]
             and receipt["output_sha256"] == sha(actual) and receipt["output_bytes"] == len(actual)
             and receipt["stderr_hex"] == "" and receipt["stdin_mode"] == "ordinary"
             and same(receipt["executable_inspection"],old_elf.static_executable(inputs.read(image)))
             and receipt["native_execution"] ==
                 "execve of kernel ELF; Python setup replaced, not a compiler/runtime dependency",
             "complete standalone compiler/linker raw output and original exec/owner receipt")

def cold(directory,scalar_parent,shared_parent,expected,application,inputs,builder,modules,
         upstream,source,requests):
    directory = Path(directory).resolve(strict=True)
    need(expected["directory"] == str(directory) and expected["scalar_parent"] == str(scalar_parent)
         and expected["shared_parent"] == str(shared_parent),
         "exact one original stock compiler and full shared parent per independent cold")
    cases,elf,old_elf = modules["cases"],modules["elf"],modules["old_elf"]
    shared_reader,controls = modules["shared"],modules["controls"]
    object_path = directory / "public-dtype-properties.o"
    object_raw = inputs.read(object_path)
    inventory = elf.scalar_object(object_raw)
    declared = expected["object"]
    need(declared["path"] == str(object_path) and declared["bytes"] == len(object_raw)
         and declared["sha256"] == sha(object_raw) and same(declared["inspection"],inventory)
         and [row["name"] for row in inventory["exports"]] == list(cases.SYMBOLS),
         "entire actual stock eight-export object and full independent ELF readback")
    compiled = directory / "native/dtype-properties-exports.o"
    need(inputs.read(compiled) == object_raw,"complete actual independently compiled flat object")
    shared_reader.flat(directory / "native","dtype-properties-exports",declared["flat_compile_receipt"],
        inputs,scalar_parent / "seed/B3.image.bin",source,1<<20,1<<20,0,len(object_raw),compiled)
    library = directory / "libheptatorch_dtype_properties.so"
    library_raw = inputs.read(library)
    inspection = elf.shared_library(library_raw,object_raw)
    declared = expected["library"]
    need(declared["path"] == str(library) and declared["bytes"] == len(library_raw)
         and declared["sha256"] == sha(library_raw) and same(declared["inspection"],inspection)
         and declared["production_bytes_from_HIA_only"] is True,
         "every complete native ET_DYN byte, dynamic symbol, relocation refusal and W^X field")
    targets = [
        ("compile-dtype-properties-exports",scalar_parent / "seed/native-compiler",source,object_raw,0),
        ("standalone-dtype-properties-shared-object",shared_parent / "hia-elf-shared-linker",object_raw,library_raw,0),
        ("standalone-invalid",shared_parent / "hia-elf-shared-linker",object_raw+b"\0",b"",2),
    ]
    executions(directory,expected,targets,inputs,builder,old_elf,upstream,shared_reader)
    _,control_proof = controls.derive()
    need(same(expected["object_control_inverse"],control_proof),
         "complete original41 controls and exact current eight-export source inverse")
    raw_cases = [("dtype-properties-shared-object",object_raw,1<<20,128,len(library_raw))]
    raw_cases += [("refuse-"+label,payload,1<<20,128,4294967295)
                  for label,payload in controls.refused_objects(object_raw)]
    raw_cases += [(label,object_raw,capacity,workspace,4294967294)
        for label,capacity,workspace in (
            ("zero-output",0,128),("one-output",1,128),("short-output",len(library_raw)-1,128),
            ("zero-workspace",len(library_raw),0),("one-workspace",len(library_raw),1),
            ("short-workspace",len(library_raw),127))]
    raw_cases += [("exact-output-and-workspace",object_raw,len(library_raw),128,len(library_raw))]
    need(len(raw_cases) == 49 and [row["label"] for row in expected["native_cases"]] == [row[0] for row in raw_cases],
         "every exact original refusal/resource and actual success native call retained")
    for item,(label,payload,capacity,workspace,code) in zip(expected["native_cases"],raw_cases):
        raw = shared_reader.flat(directory / "native",label,item["receipt"],inputs,
            shared_parent / "shared-linker.image.bin",payload,capacity,workspace,0xe3,code)
        if code in (4294967294,4294967295):
            need(raw == b"\xa5"*capacity and item["receipt"]["output_unchanged"] is True,
                 "all actual invalid/no-space paths preserve every output byte")
        else:
            need(raw[:code] == library_raw and raw[code:] == b"\xa5"*(capacity-code),
                 "whole valid native publication and every untouched suffix byte")
    caller_source = inputs.read(HERE / "caller.c")
    need(inputs.read(directory / "caller.c") == inputs.read(directory / "caller.cpp") == caller_source
         and inputs.read(directory / "heptatorch_dtype.h") ==
             inputs.read(ROOT / "tools/current_runtime/public_dtype_rules_v1/heptatorch_dtype.h")
         and inputs.read(directory / "heptatorch_dtype_arguments.h") ==
             inputs.read(ROOT / "tools/current_runtime/public_dtype_arguments_v1/heptatorch_dtype_arguments.h")
         and inputs.read(directory / "heptatorch_dtype_native.h") ==
             inputs.read(ROOT / "tools/current_runtime/dtype_native_domain_v1/heptatorch_dtype_native.h")
         and inputs.read(directory / "dtype_native_domain_v1/heptatorch_dtype_native.h") ==
             inputs.read(ROOT / "tools/current_runtime/dtype_native_domain_v1/heptatorch_dtype_native.h")
         and inputs.read(directory / "dtype_properties_v1/heptatorch_dtype_properties.h") ==
             inputs.read(CORE / "heptatorch_dtype_properties.h"),
         "entire real C/C++ source and all five complete copied headers with original include layout")
    need([row["language"] for row in expected["callers"]] == ["C11","C++17"],
         "both distinct actual foreign compiler/caller languages")
    observed = []
    for row,extension in zip(expected["callers"],("c","cpp")):
        host = Path(row["foreign_compiler"]).resolve(strict=True)
        executable = directory / ("actual-dtype-properties-"+extension)
        flags = ["-std=c11"] if extension == "c" else ["-std=c++17","-fno-exceptions","-fno-rtti"]
        argv = [str(host),*flags,"-O2","-I",str(directory / "dtype_properties_v1"),"-I",str(directory),
                str(directory / ("caller."+extension)),"-ldl","-o",str(executable)]
        need(row["foreign_argv"] == argv,"actual complete C/C++ compilation command")
        need(shared_reader.owned(directory / ("foreign-"+extension),row["foreign_compile"],inputs,builder,
             argv,directory,120,upstream) == b"","complete actual foreign compiler stdout and owned lifetime")
        need(row["executable"] == dict(path=str(executable),**cases.identity(inputs.read(executable)))
             and row["source"] == dict(path=str(directory / ("caller."+extension)),**cases.identity(caller_source)),
             "whole actual compiled caller executable and exact source identity")
        running = directory / ("dynamic-"+extension)
        call_argv = [str(executable),str(library),str(application / "requests.raw"),str(running / "loader")]
        need(row["actual_argv"] == call_argv and row["actual_calls"] == len(requests)*2,
             "actual typed eight-symbol caller command and complete two-load population")
        raw = shared_reader.owned(running,row["actual"],inputs,builder,call_argv,directory,15,upstream)
        phases = cases.decode(raw,requests)
        need(row["actual_raw"] == cases.identity(raw)
             and row["phases_sha256"] == sha(struct.pack("<"+"Q"*len(phases[0]),*phases[0])),
             "every full actual native word retains its exact raw and ordered hash identity")
        mapping = modules["loader"].verify_foreign(running / "loader",library,application / "requests.raw",
            inspection,len(requests),inputs)
        need(same(mapping,row["loader"]),"all actual C/C++ dlsym/dladdr/maps/lifetime fields preserved")
        observed.append(phases)
    need(observed[0] == observed[1],"all C and C++ actual words agree in both real reload phases")
    return dict(directory=str(directory),library=str(library),library_identity=cases.identity(library_raw),
        object_identity=cases.identity(object_raw),foreign_phases=observed,
        invalid_object_controls=41,no_space_controls=6,exact_capacity_controls=1,
        flat_native_calls=50,owned_processes=7,foreign_scalar_calls=4*len(requests),
        original_seven_export_calls=296288,property_calls=4*(len(requests)-74072),
        property_semantic_calls=4*(len(requests)-74072-11500),property_raw_ABI_calls=46000,
        original_five_export_calls=269376,added_native_domain_calls=26912,
        native_domain_semantic_calls=18432,native_domain_raw_ABI_calls=8480,
        actual_export_arities=[2,2,7,2,3,2,2,3],
        original_five_export_ABI_preserved=True,public_bridge_qualification_transferred=False)


def qualify(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated unoptimized complete native-domain pure reader")
    upstream,first,second,shared,reference,native_reference,property_reference,application = [Path(value).resolve(strict=True) for value in
        (args.upstream,args.first,args.second,args.shared,args.reference,args.native_reference,args.property_reference,args.application)]
    output = Path(args.output).absolute()
    need(output == output.resolve() and not output.exists()
         and application != output.parent and application not in output.parents,
         "fresh final output outside the complete frozen producer application")
    output.parent.mkdir(parents=True,exist_ok=True)
    builder = bootstrap()
    inputs = builder.Inputs()
    inputs.read(Path(__file__))
    inputs.read(BASE,dict(sha256=BASE_SHA))
    checker = builder.module(HERE / "check.py","argument_readback_source",inputs)
    checked = checker.check(upstream)
    for path,fact in checked["inputs"].items():
        inputs.read(path,fact)
    modules = {}
    for name in ("cases","controls","loader","native_reference","property_reference"):
        modules[name] = builder.module(HERE / (name+".py"),"native_domain_pure_"+name,inputs)
    modules["parent"] = builder.module(ROOT / "tests/public_dtype_arguments_v1/parent.py",
        "native_domain_pure_complete_parent",inputs)
    modules["elf"] = builder.module(ROOT / "tests/public_dtype_shared_linker_v1/elf.py","argument_pure_ELF",inputs)
    modules["old_elf"] = builder.module(ROOT / "tests/public_dtype_sysv_v1/elf.py","argument_pure_static",inputs)
    modules["shared"] = builder.module(ROOT / "tests/public_dtype_shared_linker_v1/readback.py","argument_whole_helpers",inputs)
    oracle = builder.module(ROOT / "tests/public_dtype_sysv_v1/reference.py","argument_actual_reference_reader",inputs)
    parent,cases = modules["parent"],modules["cases"]
    report = inputs.json(application / "report.json")
    need(report["schema"] == "heptatorch.dtype-properties.native-build.v1"
         and report["status"] == "PASS_COMPLETE_DTYPE_PROPERTIES_TWO_COLD_AND_ACTUAL329"
         and report["native_compiler_executed"] is True and report["actual_native_domain_SysV_qualified"] is True
         and report["actual_thin_Python_bridge_qualified"] is False
         and report["pure_HIA_CPython_frontend_qualified"] is report["public_API_total_qualified"] is False
         and report["native_schema_promoted"] is False and report["production_registry_changed"] is False
         and report["native_reference_directory"] == str(native_reference)
         and report["property_reference_directory"] == str(property_reference)
         and report["actual_dtype_property_SysV_qualified"] is True
         and report["old_image_qualification_transferred"] is False and report["public_qualification"] == "HOLD",
         "the complete eight-export native producer and both independent reference scopes are required")
    property_final,property_packed = modules["property_reference"].read(property_reference,inputs)
    need(property_final["status"] == "READ_COMPLETE329_PROPERTIES_WITH_ORIGINAL_PURE_MAIN",
         "the entire original329 pure main and all private/source/process/result predicates are required")
    property_semantic_count = property_final["population"]["actual_ABI_requests"]
    counts = dict(actual_foreign_scalar_calls=592576+8*(property_semantic_count+11500),
        actual_original_seven_export_calls=592576,actual_property_calls=8*(property_semantic_count+11500),
        actual_property_semantic_calls=8*property_semantic_count,actual_property_raw_ABI_calls=92000,
        actual_independent_property_reference_observations=329,actual_property_reference_owned_processes=1,
        property_raw_ABI_controls_per_load=11500,actual_original_five_export_calls=538752,
        actual_added_native_domain_calls=53824,actual_native_domain_semantic_calls=36864,
        actual_native_domain_raw_ABI_calls=16960,actual_independent_CPP_reference_calls=4608,
        actual_CPP_reference_owned_processes=3,complete_original_public_reference_rows=30186,
        shared_materialized_reference_pairs=4418,additional_undefined_reference_pairs=190,
        native_raw_ABI_controls_per_load=2120,actual_foreign_dlopen_calls=8,
        actual_foreign_dlclose_calls=8,actual_foreign_dlsym_export_calls=64,
        actual_missing_symbol_refusals=8,cold_builds=2,standalone_native_compiler_attempts=2,
        actual_flat_native_calls=100,actual_owned_stage_invocations=14,
        actual_invalid_object_controls=82,actual_no_space_controls=12,actual_exact_capacity_controls=2)
    need(all(type(report[key]) is int and report[key] == value for key,value in counts.items())
         and report["foreign_calls_planned"] == counts["actual_foreign_scalar_calls"]
         and report["original_seven_export_calls_planned"] == 592576
         and report["property_calls_planned"] == counts["actual_property_calls"]
         and report["property_semantic_calls_planned"] == counts["actual_property_semantic_calls"]
         and report["property_raw_ABI_calls_planned"] == counts["actual_property_raw_ABI_calls"]
         and report["original_five_export_calls_planned"] == 538752
         and report["native_domain_calls_planned"] == 53824
         and report["native_domain_semantic_calls_planned"] == 36864
         and report["native_domain_raw_ABI_calls_planned"] == 16960
         and report["actual_export_arities"] == [2,2,7,2,3,2,2,3]
         and report["foreign_languages"] == ["C11","C++17"] and len(report["cold"]) == 2,
         "every original and additional native/reference/control/process denominator remains separate")
    need(all(report[key] is True for key in (
        "original_shared53824_and_scalar26912_gates_before_and_after",
        "original_actual_reference30186_whole_archive_requalified",
        "complete_CPP_reference_before_and_after","complete_public_property_reference_before_and_after",
        "original_public47_ABI_preserved",
        "production_shared_bytes_from_HIA_only","host_test_callers_use_system_compilers",
        "B0_Python_GNU_ld_dependency_retained","all_complete_inputs_unchanged"))
        and all(report[key] is False for key in (
            "production_host_ELF_writer_used","production_host_linker_used_after_B0",
            "original_public_bridge_runtime_invoked","current_builder_starts_Torch_reference",
            "host_assisted_C_API_infrastructure","complete_dtype_property_API_qualified","full_PyTorch_qualified")),
        "all original complete native gates remain required and no public bridge or schema claim transfers")
    need(report["production_shared_scope"] == "HIA eight-export dtype/property library only"
         and report["native_loader_counter_scope"] == "HIA eight-export dtype/property library only",
         "the complete production and loader scope is the exact eight-export HIA library")
    need(same(report["source_preflight"],checked),"all current complete source predicates retained")
    for path,fact in report["inputs"].items():
        inputs.read(path,fact)
    retained = [path.relative_to(application).as_posix() for path in sorted(application.rglob("*"))
        if path.is_file() and path != application / "report.json" and not path.name.endswith(".tmp")]
    need(retained == report["complete_retained_artifact_paths"],
         "every original/new source, object, library, child, raw word, map and observation file retained")
    for phase in ("before","after"):
        _,inverse = parent.derive_shared(phase)
        declared = report["parent_"+phase]
        path = application / ("parent-"+phase+".json")
        need(declared["report"] == str(path) and same(declared["inverse"],inverse),
             "complete original shared/scalar receipt-only source inverse")
        prior = inputs.json(path)
        need(prior["status"] == "PASS_COMPLETE_NATIVE_HIA_SHARED_TWO_COLD_C_CPP_DLOPEN_AND_ACTUAL30186"
             and prior["actual_shared_scalar_calls"] == 53824 and prior["native_children_new_flat"] == 102
             and prior["native_owned_stage_invocations"] == 14,
             "all original raw/reference/private/loader/native gates before and after the new execution")
        for source_path,fact in prior["inputs"].items():
            inputs.read(source_path,fact)
    final_parent_path = output.with_name(output.stem+"-original-shared.json")
    final_parent,final_inverse = parent.qualify("final",upstream,first,second,reference,shared,final_parent_path)
    inputs.read(final_parent_path)
    for path,fact in final_parent["inputs"].items():
        inputs.read(path,fact)
    actual_reference,rows = oracle.read(reference,"dtype-properties-fixture-final")
    for name in ("artifact-metadata.json","capture.json","capture-original-pure.json",
                 "dtype-properties-fixture-before-original-pure.json","dtype-properties-fixture-after-original-pure.json",
                 "dtype-properties-fixture-final-original-pure.json"):
        inputs.read(reference / name)
    need(same(actual_reference,report["actual_reference_before"])
         and same(actual_reference,report["actual_reference_after"])
         and same(rows,inputs.json(application / "actual-reference-rows.json")),
         "all original actual30186/private/source/process/full-archive records remain identical")
    primary = inputs.json(Path(final_parent["whole_original_parent_final"]["actual_primary_records"]))
    need(same(primary,inputs.json(application / "actual-primary-rows.json")),
         "all actual4418 primary expectations retained independently of the HIA rules")
    native_final,packed = modules["native_reference"].read(native_reference,inputs,primary)
    need(native_final["status"] == "PASS_COMPLETE_NATIVE_CPP_REFERENCE_CUSTODY_4608",
         "the whole independent native reference is qualified by current pure readback")
    for phase in ("before","after"):
        path = application / ("native-reference-"+phase+".json")
        need(report["native_reference_"+phase] == dict(path=str(path),**cases.identity(inputs.read(path)))
             and same(inputs.json(path),native_final),
             "every complete producer-time and final C++ custody/data predicate agrees: "+phase)
    need(inputs.read(application / "actual-native-reference-packed.raw") == packed,
         "all actual native reference words remain the complete original fixture input")
    for phase in ("before","after"):
        path = application / ("property-reference-"+phase+".json")
        need(report["property_reference_"+phase] == dict(path=str(path),**cases.identity(inputs.read(path)))
             and same(inputs.json(path),property_final),
             "every complete producer-time and final actual property custody/data predicate agrees: "+phase)
    need(inputs.read(application / "actual-property-reference-packed.raw") == property_packed,
         "all actual property ABI expectations remain the complete original fixture input")
    wire,requests,population = cases.fixtures(rows,primary,packed,property_packed,property_final["population"])
    need(wire == inputs.read(application / "requests.raw")
         and same(requests,inputs.json(application / "requests.json"))
         and population == report["population"]
         and population["complete_original_argument_population"]["raw_ABI_controls"] == 522
         and population["original_native_calls_per_load"] == 67344
         and population["native_domain_semantic_calls_per_load"] == 4608
         and population["native_domain_raw_ABI_controls_per_load"] == 2120
         and population["original_seven_export_calls_per_load"] == 74072
         and population["property_semantic_calls_per_load"] == property_semantic_count
         and population["property_raw_ABI_controls_per_load"] == 11500
         and population["total_native_calls_per_load"] == len(requests)
         and population["total_foreign_calls"] == counts["actual_foreign_scalar_calls"],
         "every original seven-export word and all property/native words are regenerated from complete actual data")
    source = inputs.read(CORE / "exports.hepta")
    verified = []
    for name,scalar_parent,shared_parent,declared in zip(("first","second"),(first,second),
            (shared / "first",shared / "second"),report["cold"]):
        verified.append(cold(application / name,scalar_parent,shared_parent,declared,
            application,inputs,builder,modules,upstream,source,requests))
    left,right = verified
    need(left["object_identity"] == right["object_identity"]
         and left["library_identity"] == right["library_identity"]
         and left["foreign_phases"] == right["foreign_phases"],
         "complete actual two-cold native objects, shared libraries and every foreign word agree")
    for name in ("public-dtype-properties.o","libheptatorch_dtype_properties.so",
                 "caller.c","caller.cpp","heptatorch_dtype.h","heptatorch_dtype_arguments.h",
                 "heptatorch_dtype_native.h","dtype_native_domain_v1/heptatorch_dtype_native.h",
                 "dtype_properties_v1/heptatorch_dtype_properties.h"):
        need(inputs.read(application / "first" / name) == inputs.read(application / "second" / name),
             "all complete cold artifacts agree without projecting addresses or fields: "+name)
    need(sum(row["foreign_scalar_calls"] for row in verified) == counts["actual_foreign_scalar_calls"]
         and sum(row["original_seven_export_calls"] for row in verified) == counts["actual_original_seven_export_calls"]
         and sum(row["property_calls"] for row in verified) == counts["actual_property_calls"]
         and sum(row["property_semantic_calls"] for row in verified) == counts["actual_property_semantic_calls"]
         and sum(row["property_raw_ABI_calls"] for row in verified) == counts["actual_property_raw_ABI_calls"]
         and property_final["population"]["public_observations"] == counts["actual_independent_property_reference_observations"]
         and sum(row["original_five_export_calls"] for row in verified) == counts["actual_original_five_export_calls"]
         and sum(row["added_native_domain_calls"] for row in verified) == counts["actual_added_native_domain_calls"]
         and sum(row["native_domain_semantic_calls"] for row in verified) == counts["actual_native_domain_semantic_calls"]
         and sum(row["native_domain_raw_ABI_calls"] for row in verified) == counts["actual_native_domain_raw_ABI_calls"]
         and sum(row["flat_native_calls"] for row in verified) == counts["actual_flat_native_calls"]
         and sum(row["owned_processes"] for row in verified) == counts["actual_owned_stage_invocations"]
         and sum(row["invalid_object_controls"] for row in verified) == counts["actual_invalid_object_controls"]
         and sum(row["no_space_controls"] for row in verified) == counts["actual_no_space_controls"]
         and sum(row["exact_capacity_controls"] for row in verified) == counts["actual_exact_capacity_controls"]
         and native_final["actual_independent_CPP_calls_observed"] == counts["actual_independent_CPP_reference_calls"]
         and native_final["actual_reference_processes"] == counts["actual_CPP_reference_owned_processes"],
         "every original/additional semantic, raw ABI, native, reference, refusal and resource denominator joins actual records")
    need(same(checker.check(upstream),checked),"complete source preflight unchanged after full pure readback")
    result = dict(schema="heptatorch.dtype-properties.qualification.v1",
        status="PASS_COMPLETE_DTYPE_PROPERTIES_TWO_COLD_AND_ACTUAL329_READBACK",
        **counts,actual_native_domain_SysV_qualified=True,actual_dtype_property_SysV_qualified=True,
        actual_thin_Python_bridge_qualified=False,old_image_qualification_transferred=False,public_qualification="HOLD",
        whole_original_parent_final=final_parent,whole_original_parent_final_inverse=final_inverse,
        actual_original_reference=actual_reference,actual_primary_records=str(application / "actual-primary-rows.json"),
        population=population,actual_cold_libraries=[dict(path=row["library"],**row["library_identity"])
                                                   for row in verified],
        complete_cold_readback=verified,source_preflight=checked,complete_native_reference_readback=native_final,
        native_reference_directory=str(native_reference),actual_export_arities=[2,2,7,2,3,2,2,3],
        complete_property_reference_readback=property_final,property_reference_directory=str(property_reference),
        host_assisted_C_API_infrastructure=False,original_public_bridge_runtime_invoked=False,
        production_shared_scope="HIA eight-export dtype/property library only",
        native_loader_counter_scope="HIA eight-export dtype/property library only",
        all_raw_words_reference_records_loader_maps_and_owned_processes_revalidated=True,
        all_complete_inputs_unchanged=True,original_shared53824_and_scalar26912_retained=True,
        original_actual_reference30186_retained=True,original_public47_ABI_preserved=True,
        complete_dtype_property_API_qualified=False,pure_HIA_CPython_frontend_qualified=False,
        public_API_total_qualified=False,full_PyTorch_qualified=False,native_schema_promoted=False,
        production_registry_changed=False,native_executed=False,Torch_reexecuted=False,
        retained_producer_executed=False,inputs=inputs.recheck())
    builder.dump(output,result)
    print(json.dumps({key:result[key] for key in ("status","actual_foreign_scalar_calls",
        "actual_property_calls","actual_independent_property_reference_observations","native_schema_promoted")},
        sort_keys=True),flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("upstream","first","second","shared","reference","native-reference","property-reference","application","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    qualify(parser.parse_args())


if __name__ == "__main__":
    main()
