#!/usr/bin/env python3
"""Complete pure readback of eleven exports, all original dtype calls and independent layout/format observations."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
TESTS = ROOT / "tests/public_dtype_object_v1"
CORE = ROOT / "tools/current_runtime/layout_memory_format_value_v1"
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
         upstream,source,requests,population):
    directory = Path(directory).resolve(strict=True)
    need(expected["directory"] == str(directory) and expected["scalar_parent"] == str(scalar_parent)
         and expected["shared_parent"] == str(shared_parent),
         "exact one original stock compiler and full shared parent per independent cold")
    cases,elf,old_elf = modules["cases"],modules["elf"],modules["old_elf"]
    shared_reader,controls = modules["shared"],modules["controls"]
    object_path = directory / "public-layout-memory-format.o"
    object_raw = inputs.read(object_path)
    inventory = elf.scalar_object(object_raw)
    declared = expected["object"]
    need(declared["path"] == str(object_path) and declared["bytes"] == len(object_raw)
         and declared["sha256"] == sha(object_raw) and same(declared["inspection"],inventory)
         and [row["name"] for row in inventory["exports"]] == list(cases.SYMBOLS),
         "entire actual stock eleven-export object and full independent ELF readback")
    compiled = directory / "native/layout-memory-format-exports.o"
    need(inputs.read(compiled) == object_raw,"complete actual independently compiled flat object")
    shared_reader.flat(directory / "native","layout-memory-format-exports",declared["flat_compile_receipt"],
        inputs,scalar_parent / "seed/B3.image.bin",source,1<<20,1<<20,0,len(object_raw),compiled)
    library = directory / "libheptatorch_layout_memory_format.so"
    library_raw = inputs.read(library)
    inspection = elf.shared_library(library_raw,object_raw)
    declared = expected["library"]
    need(declared["path"] == str(library) and declared["bytes"] == len(library_raw)
         and declared["sha256"] == sha(library_raw) and same(declared["inspection"],inspection)
         and declared["production_bytes_from_HIA_only"] is True,
         "every complete native ET_DYN byte, dynamic symbol, relocation refusal and W^X field")
    targets = [
        ("compile-layout-memory-format-exports",scalar_parent / "seed/native-compiler",source,object_raw,0),
        ("standalone-layout-memory-format-shared-object",shared_parent / "hia-elf-shared-linker",object_raw,library_raw,0),
        ("standalone-invalid",shared_parent / "hia-elf-shared-linker",object_raw+b"\0",b"",2),
    ]
    executions(directory,expected,targets,inputs,builder,old_elf,upstream,shared_reader)
    _,control_proof = controls.derive()
    need(same(expected["object_control_inverse"],control_proof),
         "complete original41 controls and exact current eleven-export source inverse")
    raw_cases = [("layout-memory-format-shared-object",object_raw,1<<20,128,len(library_raw))]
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
             inputs.read(ROOT / "tools/current_runtime/dtype_properties_v1/heptatorch_dtype_properties.h")
         and inputs.read(directory / "public_dtype_object_v1/heptatorch_dtype_object.h") ==
             inputs.read(ROOT / "tools/current_runtime/public_dtype_object_v1/heptatorch_dtype_object.h")
         and inputs.read(directory / "layout_memory_format_value_v1/heptatorch_layout_memory_format_value.h") ==
             inputs.read(CORE / "heptatorch_layout_memory_format_value.h"),
         "entire real C/C++ source and all seven complete copied headers with original include layout")
    need([row["language"] for row in expected["callers"]] == ["C11","C++17"],
         "both distinct actual foreign compiler/caller languages")
    observed = []
    for row,extension in zip(expected["callers"],("c","cpp")):
        host = Path(row["foreign_compiler"]).resolve(strict=True)
        executable = directory / ("actual-layout-memory-format-"+extension)
        flags = ["-std=c11"] if extension == "c" else ["-std=c++17","-fno-exceptions","-fno-rtti"]
        argv = [str(host),*flags,"-O2","-I",str(directory / "layout_memory_format_value_v1"),
                "-I",str(directory / "public_dtype_object_v1"),"-I",str(directory),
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
             "actual typed eleven-symbol caller command and complete two-load population")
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
    call_host,object_host = modules["call_host"],modules["object_host"]
    call_proof = call_host.verify(directory,expected["call_adapter"],inputs,builder,shared_reader,upstream)
    object_proof = object_host.verify(directory,expected["object_adapter"],inputs,builder,shared_reader,upstream)
    call_binary,object_binary = expected["call_adapter"]["binary"],expected["object_adapter"]["binary"]
    completed = {}
    for label,script in (("arguments","capture.py"),("objects","object_capture.py")):
        argv = [str(Path(sys.executable).resolve()),"-I","-S","-B",str(TESTS / script),
            "--library",str(library),"--sha256",sha(library_raw),
            "--call-adapter",call_binary["path"],"--call-adapter-sha256",call_binary["sha256"],
            "--object-adapter",object_binary["path"],"--object-adapter-sha256",object_binary["sha256"],
            "--output",str(directory / label)]
        recorded = expected[label]
        need(recorded["actual_argv"] == argv,"whole actual public frontend owned argv")
        stdout = shared_reader.owned(directory / (label+"-process"),recorded["actual"],inputs,
            builder,argv,directory,180,upstream)
        need(recorded["actual_stdout"] == cases.identity(stdout),"every actual frontend stdout byte remains bound")
        if label == "arguments":
            conclusion = modules["compare"].bridge(directory / label,library,inspection,
                modules["public_reference_rows"],modules["primary_rows"],modules["argument_cases"],
                modules["loader"],modules["capture"],inputs,call_binary,object_binary,
                modules["object_words"],modules["traces"])
            pid = conclusion["observed_report"]["pid"]
        else:
            conclusion = modules["object_readback"].read(directory / label,library,inspection,
                modules["object_reference_directory"],modules["object_reference_proof"],
                modules["object_words"],modules,inputs,call_binary,object_binary)
            pid = conclusion["complete_actual_report"]["process"]["pid"]
        need(pid == recorded["actual"]["qualification_pid"] and same(conclusion,recorded["qualification"]),
             "complete actual observation, original process lifetime and independently regenerated qualification agree")
        completed[label] = conclusion
    return dict(directory=str(directory),library=str(library),library_identity=cases.identity(library_raw),
        complete_call_adapter=call_proof,complete_object_adapter=object_proof,
        complete_argument_readback=completed["arguments"],complete_object_readback=completed["objects"],
        actual_object_callback_calls=completed["objects"]["actual_object_native_calls"]+
            completed["arguments"]["complete_object_native_trace"]["actual_object_native_calls"],

        object_identity=cases.identity(object_raw),foreign_phases=observed,
        invalid_object_controls=41,no_space_controls=6,exact_capacity_controls=1,
        flat_native_calls=50,owned_processes=11,foreign_scalar_calls=4*len(requests),
        original_seven_export_calls=296288,property_calls=4*(population["property_semantic_calls_per_load"]+11500),
        property_semantic_calls=4*population["property_semantic_calls_per_load"],property_raw_ABI_calls=46000,
        metadata_calls=4*(population["metadata_semantic_calls_per_load"]+9710),
        metadata_semantic_calls=4*population["metadata_semantic_calls_per_load"],metadata_raw_ABI_calls=38840,
        original_nine_export_calls=386676,
        layout_memory_format_calls=4*(population["layout_memory_format_semantic_calls_per_load"]+9916),
        layout_memory_format_semantic_calls=4*population["layout_memory_format_semantic_calls_per_load"],
        layout_memory_format_raw_ABI_calls=39664,
        original_five_export_calls=269376,added_native_domain_calls=26912,
        native_domain_semantic_calls=18432,native_domain_raw_ABI_calls=8480,
        actual_export_arities=[2,2,7,2,3,2,2,3,3,3,3],
        original_five_export_ABI_preserved=True,public_bridge_qualification_transferred=False)


def qualify(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated unoptimized complete native-domain pure reader")
    upstream,first,second,shared,reference,native_reference,property_reference,object_reference,layout_reference,application = [Path(value).resolve(strict=True) for value in
        (args.upstream,args.first,args.second,args.shared,args.reference,args.native_reference,args.property_reference,args.object_reference,args.layout_reference,args.application)]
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
    for name in ("cases","controls","loader","actual"):
        modules[name] = builder.module(HERE / (name+".py"),"layout_memory_format_pure_"+name,inputs)
    for name in ("object_reference","capture","compare","object_capture","object_readback",
                 "observations","surface","traces"):
        modules[name] = builder.module(TESTS / (name+".py"),"object_pure_"+name,inputs)
    modules["layout_reference"] = builder.module(
        ROOT / "tests/layout_memory_format_reference_v1/readback.py",
        "layout_memory_format_whole_fresh_reference_readback",inputs)
    for name in ("native_reference","property_reference"):
        modules[name] = builder.module(ROOT / "tests/dtype_properties_qualification_v1" / (name+".py"),
            "object_whole_original_reference_"+name,inputs)
    modules["argument_cases"] = builder.module(ROOT / "tests/public_dtype_arguments_v1/cases.py",
        "object_whole_original_argument_cases",inputs)
    modules["call_host"] = builder.module(ROOT / "tests/public_dtype_arguments_v1/host_adapter.py",
        "object_whole_original_host_call_adapter",inputs)
    modules["object_host"] = builder.module(TESTS / "host_adapter.py","object_host_adapter_reader",inputs)
    modules["parent"] = builder.module(HERE / "parent.py",
        "native_domain_pure_complete_parent",inputs)
    modules["elf"] = builder.module(ROOT / "tests/public_dtype_shared_linker_v1/elf.py","argument_pure_ELF",inputs)
    modules["old_elf"] = builder.module(ROOT / "tests/public_dtype_sysv_v1/elf.py","argument_pure_static",inputs)
    modules["shared"] = builder.module(ROOT / "tests/public_dtype_shared_linker_v1/readback.py","argument_whole_helpers",inputs)
    oracle = builder.module(ROOT / "tests/public_dtype_sysv_v1/reference.py","argument_actual_reference_reader",inputs)
    parent,cases = modules["parent"],modules["cases"]
    report = inputs.json(application / "report.json")
    need(report["schema"] == "heptatorch.layout-memory-format.native-build.v1"
         and report["status"] == "PASS_COMPLETE_LAYOUT_MEMORY_FORMAT_TWO_COLD_NATIVE_WITH_ORIGINAL_DTYPE_OBJECT_LIFETIMES"
         and report["native_compiler_executed"] is True and report["actual_native_domain_SysV_qualified"] is True
         and report["actual_thin_Python_bridge_qualified"] is True
         and report["pure_HIA_CPython_frontend_qualified"] is report["public_API_total_qualified"] is False
         and report["native_schema_promoted"] is False and report["production_registry_changed"] is False
         and report["native_reference_directory"] == str(native_reference)
         and report["property_reference_directory"] == str(property_reference)
         and report["object_reference_directory"] == str(object_reference)
         and report["layout_memory_format_reference_directory"] == str(layout_reference)
         and report["actual_dtype_property_SysV_qualified"] is True
         and report["actual_layout_memory_format_SysV_qualified"] is True
         and report["old_image_qualification_transferred"] is False and report["public_qualification"] == "HOLD",
         "the complete eleven-export native producer and all independent reference scopes are required")
    property_final,property_packed = modules["property_reference"].read(property_reference,inputs)
    need(property_final["status"] == "READ_COMPLETE329_PROPERTIES_WITH_ORIGINAL_PURE_MAIN",
         "the entire original329 pure main and all private/source/process/result predicates are required")
    need(all(report[key] is True for key in (
        "original_shared53824_and_scalar26912_gates_before_and_after",
        "original_actual_reference30186_whole_archive_requalified",
        "complete_CPP_reference_before_and_after","complete_public_property_reference_before_and_after",
        "original_public47_ABI_preserved","complete_object_reference_before_and_after",
        "complete_layout_memory_format_reference_before_and_after",
        "original30186_argument_recipes_run_with_actual_C_API_dtype_objects","host_assisted_C_API_infrastructure",
        "production_shared_bytes_from_HIA_only","host_test_callers_use_system_compilers",
        "B0_Python_GNU_ld_dependency_retained","all_complete_inputs_unchanged"))
        and all(report[key] is False for key in (
            "production_host_ELF_writer_used","production_host_linker_used_after_B0",
            "original_public_bridge_runtime_invoked","current_builder_starts_Torch_reference",
            "complete_dtype_property_API_qualified","full_PyTorch_qualified",
            "complete_dtype_object_API_qualified","global_torch_installation_or_pickle_qualified",
            "layout_memory_format_CPython_frontend_qualified","Tensor_layout_or_memory_format_backend_qualified",
            "public_acceptance_promoted")),
        "all original complete native gates remain required and no public bridge or schema claim transfers")
    need(report["production_shared_scope"] == "HIA eleven-export dtype/property/layout/memory-format scalar library only"
         and report["native_loader_counter_scope"] == "HIA eleven-export foreign callers and unchanged seven-symbol dtype frontend contexts recorded separately",
         "the complete production and loader scope is the exact eleven-export HIA library")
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
    actual_reference,rows = oracle.read(reference,"layout-memory-format-fixture-final")
    for name in ("artifact-metadata.json","capture.json","capture-original-pure.json",
                 "layout-memory-format-fixture-before-original-pure.json","layout-memory-format-fixture-after-original-pure.json",
                 "layout-memory-format-fixture-final-original-pure.json"):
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
    object_final,object_properties = modules["object_reference"].read(object_reference,inputs)
    need(object_final["status"] == "READ_COMPLETE329_PROPERTIES_AND_OBJECT_SURFACE_WITH_FULL_PURE_MAIN"
         and object_properties == property_packed,
         "all fresh additional object/property reference results match the complete original329 reference")
    object_packed,object_population = modules["surface"].metadata(
        object_final["complete_actual_object_surface"],native_reference,native_final,inputs)
    for phase in ("before","after"):
        path = application / ("object-reference-"+phase+".json")
        need(report["object_reference_"+phase] == dict(path=str(path),**cases.identity(inputs.read(path)))
             and same(inputs.json(path),object_final),
             "every complete producer-time and final object custody and actual observation agrees")
    need(inputs.read(application / "actual-object-reference-packed.raw") == object_packed,
         "every independently observed object metadata expectation byte is retained")
    layout_final,layout_observations = modules["layout_reference"].read(layout_reference,inputs)
    need(layout_final["schema"] == "heptatorch.layout-memory-format.reference-readback.v1"
         and layout_final["status"] == "PASS_COMPLETE_LAYOUT_MEMORY_FORMAT_REFERENCE_CUSTODY",
         "complete independent C++/Python outcomes, warnings and private/source/process custody")
    layout_packed,layout_population = modules["actual"].metadata(layout_observations)
    for phase in ("before","after"):
        path = application / ("layout-reference-"+phase+".json")
        need(report["layout_memory_format_reference_"+phase] ==
                 dict(path=str(path),**cases.identity(inputs.read(path)))
             and same(inputs.json(path),layout_final),
             "every complete producer-time and final layout/format custody predicate agrees: "+phase)
    need(same(inputs.json(application / "actual-layout-memory-format-reference.json"),layout_observations)
         and inputs.read(application / "actual-layout-memory-format-reference-packed.raw") == layout_packed,
         "every complete actual observation and independently regenerated layout/format ABI byte is retained")
    property_semantic_count = property_final["population"]["actual_ABI_requests"]
    metadata_semantic_count = object_population["actual_metadata_ABI_requests"]
    layout_semantic_count = layout_population["actual_metadata_ABI_requests"]
    counts = dict(actual_foreign_scalar_calls=592576+8*(property_semantic_count+11500)+8*(metadata_semantic_count+9710)
            +8*(layout_semantic_count+9916),
        actual_original_seven_export_calls=592576,actual_property_calls=8*(property_semantic_count+11500),
        actual_property_semantic_calls=8*property_semantic_count,actual_property_raw_ABI_calls=92000,
        actual_independent_property_reference_observations=329,actual_property_reference_owned_processes=1,
        property_raw_ABI_controls_per_load=11500,actual_original_five_export_calls=538752,
        actual_added_native_domain_calls=53824,actual_native_domain_semantic_calls=36864,
        actual_native_domain_raw_ABI_calls=16960,actual_independent_CPP_reference_calls=4608,
        actual_CPP_reference_owned_processes=3,complete_original_public_reference_rows=30186,
        shared_materialized_reference_pairs=4418,additional_undefined_reference_pairs=190,
        native_raw_ABI_controls_per_load=2120,actual_foreign_dlopen_calls=8,
        actual_foreign_dlclose_calls=8,actual_foreign_dlsym_export_calls=88,
        actual_missing_symbol_refusals=8,cold_builds=2,standalone_native_compiler_attempts=2,
        actual_flat_native_calls=100,actual_owned_stage_invocations=22,
        original_native_owned_stage_invocations=14,actual_host_adapter_compile_processes=4,
        actual_argument_and_object_owned_processes=4,actual_public_argument_calls=60372,
        actual_original_argument_trace_calls=723732,actual_object_property_observations=658,
        actual_object_controls=2504,actual_surviving_owner_controls=8,actual_partial_construction_controls=12,
        actual_object_frontend_dlopen_calls=12,actual_object_frontend_dlclose_calls=12,
        actual_object_frontend_dlsym_export_calls=84,
        actual_metadata_semantic_foreign_calls=8*metadata_semantic_count,
        actual_metadata_raw_ABI_foreign_calls=77680,
        actual_metadata_foreign_calls=8*(metadata_semantic_count+9710),
        actual_object_reference_owned_processes=1,
        actual_independent_object_reference_property_observations=329,
        actual_independent_object_reference_controls=1252,actual_independent_object_reference_names=57,
        actual_original_nine_export_calls=773352,
        actual_layout_memory_format_semantic_foreign_calls=8*layout_semantic_count,
        actual_layout_memory_format_raw_ABI_foreign_calls=79328,
        actual_layout_memory_format_foreign_calls=8*(layout_semantic_count+9916),
        actual_independent_layout_memory_format_CPP_observations=len(layout_observations["cpp_rows"]),
        actual_independent_layout_memory_format_Python_observations=len(layout_observations["python_rows"]),
        actual_independent_layout_memory_format_binding_names=layout_population["actual_namespace_names"],
        layout_memory_format_raw_ABI_controls_per_load=9916,
        actual_invalid_object_controls=82,actual_no_space_controls=12,actual_exact_capacity_controls=2)
    need(all(type(report[key]) is int and report[key] == value for key,value in counts.items())
         and report["foreign_calls_planned"] == counts["actual_foreign_scalar_calls"]
         and report["original_seven_export_calls_planned"] == 592576
         and report["property_calls_planned"] == counts["actual_property_calls"]
         and report["property_semantic_calls_planned"] == counts["actual_property_semantic_calls"]
         and report["property_raw_ABI_calls_planned"] == counts["actual_property_raw_ABI_calls"]
         and report["metadata_calls_planned"] == counts["actual_metadata_foreign_calls"]
         and 592576+counts["actual_property_calls"]+counts["actual_metadata_foreign_calls"]
             == counts["actual_original_nine_export_calls"]
         and report["layout_memory_format_calls_planned"] == counts["actual_layout_memory_format_foreign_calls"]
         and report["layout_memory_format_semantic_calls_planned"] ==
             counts["actual_layout_memory_format_semantic_foreign_calls"]
         and report["layout_memory_format_raw_ABI_calls_planned"] ==
             counts["actual_layout_memory_format_raw_ABI_foreign_calls"]
         and report["original_five_export_calls_planned"] == 538752
         and report["native_domain_calls_planned"] == 53824
         and report["native_domain_semantic_calls_planned"] == 36864
         and report["native_domain_raw_ABI_calls_planned"] == 16960
         and report["actual_export_arities"] == [2,2,7,2,3,2,2,3,3,3,3]
         and report["foreign_languages"] == ["C11","C++17"] and len(report["cold"]) == 2,
         "every original and additional native/reference/control/process denominator remains separate")
    modules.update(object_words=modules["traces"].expectations(property_packed,object_packed),
        object_reference_directory=object_reference,object_reference_proof=object_final,
        public_reference_rows=rows,primary_rows=primary)
    wire,requests,population = cases.fixtures(rows,primary,packed,property_packed,
        property_final["population"],object_packed,object_population,layout_packed,layout_population)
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
         and population["metadata_semantic_calls_per_load"] == metadata_semantic_count
         and population["metadata_raw_ABI_controls_per_load"] == 9710
         and population["original_nine_export_calls_per_load"] == 96669
         and population["original_nine_export_foreign_calls"] == counts["actual_original_nine_export_calls"]
         and population["layout_memory_format_semantic_calls_per_load"] == layout_semantic_count
         and population["layout_memory_format_raw_ABI_controls_per_load"] == 9916
         and population["layout_memory_format_semantic_foreign_calls"] ==
             counts["actual_layout_memory_format_semantic_foreign_calls"]
         and population["layout_memory_format_raw_ABI_foreign_calls"] ==
             counts["actual_layout_memory_format_raw_ABI_foreign_calls"]
         and population["layout_memory_format_foreign_calls"] == counts["actual_layout_memory_format_foreign_calls"]
         and same(population["complete_actual_layout_memory_format_population"],layout_population)
         and population["layout_memory_format_values_from_source_model"] is False
         and population["raw_layout_memory_format_controls_passed_to_Torch"] == 0
         and population["total_native_calls_per_load"] == len(requests)
         and population["total_foreign_calls"] == counts["actual_foreign_scalar_calls"],
         "every original nine-export word and all layout/format words are regenerated from complete actual data")
    source = inputs.read(CORE / "exports.hepta")
    verified = []
    for name,scalar_parent,shared_parent,declared in zip(("first","second"),(first,second),
            (shared / "first",shared / "second"),report["cold"]):
        verified.append(cold(application / name,scalar_parent,shared_parent,declared,
            application,inputs,builder,modules,upstream,source,requests,population))
    left,right = verified
    need(left["object_identity"] == right["object_identity"]
         and left["library_identity"] == right["library_identity"]
         and left["foreign_phases"] == right["foreign_phases"],
         "complete actual two-cold native objects, shared libraries and every foreign word agree")
    for name in ("public-layout-memory-format.o","libheptatorch_layout_memory_format.so",
                 "caller.c","caller.cpp","heptatorch_dtype.h","heptatorch_dtype_arguments.h",
                 "heptatorch_dtype_native.h","dtype_native_domain_v1/heptatorch_dtype_native.h",
                 "dtype_properties_v1/heptatorch_dtype_properties.h",
                 "public_dtype_object_v1/heptatorch_dtype_object.h",
                 "layout_memory_format_value_v1/heptatorch_layout_memory_format_value.h","arguments/native-calls.raw",
                 "arguments/object-calls.raw","objects/native-calls.raw","objects/object-calls.raw"):
        need(inputs.read(application / "first" / name) == inputs.read(application / "second" / name),
             "all complete cold artifacts agree without projecting addresses or fields: "+name)
    for key in ("call_adapter","object_adapter"):
        first_adapter,second_adapter = report["cold"][0][key],report["cold"][1][key]
        need(inputs.read(first_adapter["binary"]["path"]) == inputs.read(second_adapter["binary"]["path"])
             and inputs.read(first_adapter["source"]["path"]) == inputs.read(second_adapter["source"]["path"])
             and first_adapter["profile"] == second_adapter["profile"],
             "both independently compiled whole host adapters and profiles agree")
    need(sum(row["actual_object_callback_calls"] for row in verified) == report["actual_object_callback_calls"],
         "every object/native callback count comes from full independently reread raw streams")
    need(sum(row["foreign_scalar_calls"] for row in verified) == counts["actual_foreign_scalar_calls"]
         and sum(row["original_seven_export_calls"] for row in verified) == counts["actual_original_seven_export_calls"]
         and sum(row["property_calls"] for row in verified) == counts["actual_property_calls"]
         and sum(row["property_semantic_calls"] for row in verified) == counts["actual_property_semantic_calls"]
         and sum(row["property_raw_ABI_calls"] for row in verified) == counts["actual_property_raw_ABI_calls"]
         and sum(row["metadata_calls"] for row in verified) == counts["actual_metadata_foreign_calls"]
         and sum(row["metadata_semantic_calls"] for row in verified) == counts["actual_metadata_semantic_foreign_calls"]
         and sum(row["metadata_raw_ABI_calls"] for row in verified) == counts["actual_metadata_raw_ABI_foreign_calls"]
         and sum(row["original_nine_export_calls"] for row in verified) == counts["actual_original_nine_export_calls"]
         and sum(row["layout_memory_format_calls"] for row in verified) ==
             counts["actual_layout_memory_format_foreign_calls"]
         and sum(row["layout_memory_format_semantic_calls"] for row in verified) ==
             counts["actual_layout_memory_format_semantic_foreign_calls"]
         and sum(row["layout_memory_format_raw_ABI_calls"] for row in verified) ==
             counts["actual_layout_memory_format_raw_ABI_foreign_calls"]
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
    result = dict(schema="heptatorch.layout-memory-format.qualification.v1",
        status="PASS_COMPLETE_LAYOUT_MEMORY_FORMAT_TWO_COLD_NATIVE_WITH_ORIGINAL_DTYPE_OBJECT_LIFETIMES_READBACK",
        **counts,actual_native_domain_SysV_qualified=True,actual_dtype_property_SysV_qualified=True,
        actual_layout_memory_format_SysV_qualified=True,
        actual_thin_Python_bridge_qualified=True,old_image_qualification_transferred=False,public_qualification="HOLD",
        whole_original_parent_final=final_parent,whole_original_parent_final_inverse=final_inverse,
        actual_original_reference=actual_reference,actual_primary_records=str(application / "actual-primary-rows.json"),
        population=population,actual_cold_libraries=[dict(path=row["library"],**row["library_identity"])
                                                   for row in verified],
        complete_cold_readback=verified,source_preflight=checked,complete_native_reference_readback=native_final,
        native_reference_directory=str(native_reference),actual_export_arities=[2,2,7,2,3,2,2,3,3,3,3],
        complete_property_reference_readback=property_final,property_reference_directory=str(property_reference),
        host_assisted_C_API_infrastructure=True,original_public_bridge_runtime_invoked=False,
        complete_object_reference_readback=object_final,object_reference_directory=str(object_reference),
        complete_actual_object_metadata_population=object_population,
        complete_layout_memory_format_reference_readback=layout_final,
        layout_memory_format_reference_directory=str(layout_reference),
        complete_actual_layout_memory_format_population=layout_population,
        complete_layout_memory_format_reference_before_and_after=True,
        layout_memory_format_CPython_frontend_qualified=False,
        Tensor_layout_or_memory_format_backend_qualified=False,
        actual_object_callback_calls=report["actual_object_callback_calls"],
        complete_dtype_object_API_qualified=False,global_torch_installation_or_pickle_qualified=False,
        public_acceptance_promoted=False,
        production_shared_scope="HIA eleven-export dtype/property/layout/memory-format scalar library only",
        native_loader_counter_scope="HIA eleven-export foreign callers and unchanged seven-symbol dtype frontend contexts recorded separately",
        all_raw_words_reference_records_loader_maps_and_owned_processes_revalidated=True,
        all_complete_inputs_unchanged=True,original_shared53824_and_scalar26912_retained=True,
        original_actual_reference30186_retained=True,original_public47_ABI_preserved=True,
        complete_dtype_property_API_qualified=False,pure_HIA_CPython_frontend_qualified=False,
        public_API_total_qualified=False,full_PyTorch_qualified=False,native_schema_promoted=False,
        production_registry_changed=False,native_executed=False,Torch_reexecuted=False,
        retained_producer_executed=False,inputs=inputs.recheck())
    builder.dump(output,result)
    print(json.dumps({key:result[key] for key in ("status","actual_foreign_scalar_calls",
        "actual_property_calls","actual_independent_property_reference_observations",
        "actual_layout_memory_format_foreign_calls","native_schema_promoted")},
        sort_keys=True),flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("upstream","first","second","shared","reference","native-reference","property-reference","object-reference","layout-reference","application","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    qualify(parser.parse_args())


if __name__ == "__main__":
    main()
