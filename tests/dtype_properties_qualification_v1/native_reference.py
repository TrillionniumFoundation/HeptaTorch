#!/usr/bin/env python3
"""Read the complete fresh official-ATen observation without executing retained code."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import shlex
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "tests/dtype_native_domain_v1"
COLLECTOR = HERE / "reference.py"
COLLECTOR_PIN = dict(bytes=23509,sha256="0e7a11760f04a6384979266c02ad3db623385744904657f14c3fb40b2d062448")
CONTRACT_PIN = dict(bytes=9175,sha256="7b2b3bda8866ab7456f6db5b499894ebe0221116332100ab00231cfba709d0e2")


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def module(path, expected, inputs, name):
    raw = inputs.read(path, expected)
    specification = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(specification)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    need(inputs.read(path, expected) == raw, "whole original support source stable during load")
    return result


def dependencies(build, torch_root, output, anchor, inputs):
    commands = inputs.json(build / "compile_commands.json")
    need(type(commands) is list and len(commands) == 1
         and Path(commands[0]["file"]).resolve(strict=True) == HERE / "reference.cpp"
         and Path(commands[0]["directory"]).resolve(strict=True) == build,
         "one complete independent official-ATen translation unit")
    command = shlex.split(commands[0]["command"])
    need("-c" in command and command[command.index("-c") + 1] == str(HERE / "reference.cpp"),
         "exact recorded independent reference compiler source")
    files = list(build.rglob("reference.cpp.o.d"))
    need(len(files) == 1, "one complete actual compiler dependency file")
    dep_path = files[0].resolve(strict=True)
    text = inputs.read(dep_path).decode()
    need(": " in text, "complete GNU dependency target")
    labels = shlex.split(text.split(": ", 1)[1].replace("\\\n", " "))
    need(labels and len(labels) == len(set(labels)), "all unique actual compiler dependency labels")
    copied = output / "header-inputs"
    need(copied.is_dir(), "complete retained compiler-header directory")
    rows, official = [], set()
    for index, label in enumerate(labels):
        selected = Path(label)
        path = (selected if selected.is_absolute() else build / selected).resolve(strict=True)
        raw = inputs.read(path)
        fact = identity(raw)
        member = None
        if path.is_relative_to(torch_root):
            member = "torch/" + path.relative_to(torch_root).as_posix()
            need(member in anchor["members"] and anchor["members"][member]["kind"] == "file"
                 and all(fact[key] == anchor["members"][member][key] for key in ("bytes", "sha256")),
                 "every actual official header equals the full fixed wheel anchor")
            official.add(member)
        saved = copied / (str(index).zfill(6) + ".bin")
        need(saved.is_file(), "each complete original compiler-header copy is retained")
        need(inputs.read(saved) == raw, "complete copied compiler header bytes")
        rows.append(dict(label=label, path=str(path), member=member,
                         copy=str(saved.relative_to(output)), **fact))
    required = {"torch/include/ATen/ops/can_cast.h", "torch/include/ATen/ops/can_cast_ops.h",
        "torch/include/ATen/ops/promote_types.h", "torch/include/ATen/ops/promote_types_ops.h",
        "torch/include/c10/core/ScalarType.h", "torch/include/torch/headeronly/core/ScalarType.h",
        "torch/include/c10/util/Exception.h", "torch/include/torch/csrc/api/include/torch/version.h"}
    need(required <= official, "both actual generated ATen operation headers and complete type/error headers")
    link_files = list(build.rglob("heptatorch_dtype_native_reference.dir/link.txt"))
    need(len(link_files) == 1, "complete actual reference linker command")
    link_command = inputs.read(link_files[0]).decode()
    inputs.read(build / "CMakeCache.txt")
    return dict(compile_commands=commands, compiler_argv=command, dependency_file=str(dep_path),
        dependencies=rows, all_compiler_reported_headers_copied=True,
        official_header_count=len(official), linker_command=link_command)


def read(directory,inputs,primary_rows):
    need("torch" not in sys.modules and not any(name.startswith("torch.") for name in sys.modules),
         "the pure native reference reader never imports Torch")
    directory = Path(directory).resolve(strict=True)
    inputs.read(Path(__file__))
    collector = module(COLLECTOR,COLLECTOR_PIN,inputs,"native_domain_frozen_reference_definitions")
    contract = json.loads(inputs.read(HERE / "reference-contract.json",CONTRACT_PIN))
    need(contract["schema"] == "heptatorch.dtype-native-domain.reference-contract.v1"
         and contract["population"]["calls"] == 4608
         and contract["process_budgets_seconds"] == dict(configure=180,compile=180,observe=180),
         "complete frozen official-ATen source, domain and process contract")
    support = contract["support_sources"]
    for group in ("support_sources","reference_sources"):
        for path,fact in contract[group].items():
            inputs.read(ROOT / path,fact)
    report = inputs.json(directory / "report.json")
    need(report["schema"] == "heptatorch.dtype-native-domain.reference-collection.v1"
         and report["status"] == "OBSERVED_COMPLETE4608_NATIVE_REFERENCE_WITH_FULL_CUSTODY"
         and report["actual_Torch_native_executed"] is True and report["HIA_executed"] is False
         and report["reference_process_attempted"] is True
         and report["native_schema_qualified"] is False and report["public_acceptance_promoted"] is False
         and report["original_public47_population_not_reclassified"] is True
         and report["source_and_observation_only_no_native_schema_qualification"] is True
         and "error" not in report,
         "the complete successful independent C++ collection does not promote native or public acceptance")
    retained = report["complete_inputs"]
    need(type(retained) is dict and retained,"complete original reference input registry")
    for path,fact in retained.items():
        inputs.read(path,fact)
    required = {str(COLLECTOR),str(HERE / "reference-contract.json")}
    required.update(str(ROOT / path) for group in ("support_sources","reference_sources")
                    for path in contract[group])
    need(required <= set(retained),"every frozen collector, support and C++ source is an actual retained input")
    private = report["complete_private_installation_before_and_after"]
    prefix = Path(private["prefix"]).resolve(strict=True)
    wheel = Path(private["wheel"]["path"]).resolve(strict=True)
    need(wheel == prefix / "pytorch-reference-wheel.whl",
         "the complete official wheel belongs to the independently copied private installation")
    manifest_paths = [Path(path) for path,fact in retained.items()
                      if fact["sha256"] == private["copied_manifest_sha256"]]
    need(len(manifest_paths) == 1,"one complete actual copied-private manifest input")
    copied_manifest = manifest_paths[0].resolve(strict=True)
    source_proof = report["complete_original_upstream_sources"]
    source_raw = (canonical(source_proof)+"\n").encode("utf-8")
    source_paths = [Path(path) for path,fact in retained.items() if fact == identity(source_raw)]
    need(len(source_paths) == 1 and source_paths[0].name == "report.json"
         and inputs.read(source_paths[0]) == source_raw,
         "one whole original two-commit source-capture report among the actual collector inputs")
    source_directory = source_paths[0].parent.resolve(strict=True)
    environment_path = "tests/rankn_float_copysign_v1/reference_environment.py"
    upstream_path = "tests/public_dtype_reference_v1/upstream.py"
    environment = module(ROOT / environment_path,support[environment_path],inputs,
                         "native_domain_pure_complete_private_environment")
    upstream = module(ROOT / upstream_path,support[upstream_path],inputs,
                      "native_domain_pure_complete_upstream_sources")
    private_now = environment.verify(prefix,wheel,copied_manifest)
    source_now = upstream.verify(source_directory,inputs)
    need(private_now == private == inputs.json(directory / "private-before.json")
         == inputs.json(directory / "private-after.json")
         and source_now == source_proof == inputs.json(directory / "upstream-before.json")
         == inputs.json(directory / "upstream-after.json"),
         "both complete before/after evidence files and whole original custody predicates are re-evaluated")
    lock = report["private_lock"]
    need(set(lock) == {"path","device","inode","operation","held_before_reference_compilation_and_execution"}
         and lock["path"] == str(prefix / "strict-oracle.lock")
         and type(lock["device"]) is int and lock["device"] >= 0
         and type(lock["inode"]) is int and lock["inode"] > 0
         and lock["operation"] == "LOCK_EX|LOCK_NB"
         and lock["held_before_reference_compilation_and_execution"] is True,
         "the source-bound collector records its private lock before compilation and execution")
    inputs.read(prefix / "strict-oracle.lock")
    tools = report["host_tool_inputs"]
    need(set(tools) == {"cmake","cxx","make"},"all three actual independent host compiler tools")
    for name,fact in tools.items():
        need(set(fact) == {"path","bytes","sha256"}
             and str(Path(fact["path"]).resolve(strict=True)) == fact["path"],
             "complete ordinary compiler tool identity: "+name)
        inputs.read(fact["path"],{key:fact[key] for key in ("bytes","sha256")})
    build = (directory / "build").resolve(strict=True)
    observed = (directory / "observed").resolve(strict=True)
    torch_root = (prefix / "lib/python3.12/site-packages/torch").resolve(strict=True)
    anchor = json.loads(inputs.read(ROOT / "compatibility/pytorch-official-wheel-members.json",
                                   support["compatibility/pytorch-official-wheel-members.json"]))
    custody = dependencies(build,torch_root,directory,anchor,inputs)
    need(custody == report["header_custody"]
         and Path(custody["compiler_argv"][0]).resolve(strict=True) == Path(tools["cxx"]["path"])
         and {path.name for path in (directory / "header-inputs").iterdir()} ==
             {Path(row["copy"]).name for row in custody["dependencies"]},
         "every full actual compiler command, dependency and copied header is re-read without execution")
    cache = inputs.read(build / "CMakeCache.txt").decode("utf-8")
    for name,value in (("CMAKE_CXX_COMPILER",tools["cxx"]["path"]),
                       ("CMAKE_MAKE_PROGRAM",tools["make"]["path"]),
                       ("Torch_DIR",str(torch_root / "share/cmake/Torch")),
                       ("HEPTATORCH_OFFICIAL_TORCH_ROOT",str(torch_root))):
        need(re.findall(r"^"+name+r":[^=\n]+=([^\n]*)$",cache,re.M) == [value],
             "the complete actual CMake cache binds the exact private compiler/configuration: "+name)
    executable = (build / "heptatorch_dtype_native_reference").resolve(strict=True)
    need(report["reference_executable"] == dict(path=str(executable),**identity(inputs.read(executable))),
         "the entire actually compiled independent reference executable is retained")
    link_argv = shlex.split(custody["linker_command"])
    need(link_argv and Path(link_argv[0]).resolve(strict=True) == Path(tools["cxx"]["path"])
         and link_argv.count("-o") == 1,
         "the complete actual reference link command uses the recorded C++ tool")
    linked = Path(link_argv[link_argv.index("-o")+1])
    need((linked if linked.is_absolute() else build / linked).resolve(strict=True) == executable,
         "the actual link command names the whole observed reference executable")
    commands = [
        ("configure",[tools["cmake"]["path"],"-G","Unix Makefiles","-S",str(HERE),"-B",str(build),
            "-DCMAKE_CXX_COMPILER="+tools["cxx"]["path"],
            "-DCMAKE_MAKE_PROGRAM="+tools["make"]["path"],"-DCMAKE_BUILD_TYPE=Release",
            "-DCMAKE_EXPORT_COMPILE_COMMANDS=ON","-DHEPTATORCH_OFFICIAL_TORCH_ROOT="+str(torch_root)]),
        ("compile",[tools["cmake"]["path"],"--build",str(build),"--target",
            "heptatorch_dtype_native_reference","--parallel","1"]),
        ("observe",[str(executable),"--output",str(observed)]),
    ]
    processes = report["process_receipts"]
    need(type(processes) is list and [row["stage"] for row in processes] == [row[0] for row in commands],
         "all three actual independent reference stages in original order")
    for process,(stage,argv) in zip(processes,commands):
        receipt = process["receipt"]
        process_directory = directory / "execution" / stage
        need(set(process) == {"stage","receipt","identity"} and receipt["argv"] == argv
             and receipt["timeout_seconds"] == contract["process_budgets_seconds"][stage]
             and receipt["stderr_mirrored"] is True
             and receipt["termination_method"] == "exact-PID-starttime-and-pidfd-signals"
             and type(receipt["pid"]) is int and receipt["pid"] > 0
             and process["identity"] == collector.completed(receipt,process_directory,inputs,stage == "observe")
             and {path.name for path in process_directory.iterdir()} ==
                 {"runner.stdout","runner.stderr","runner.json"},
             "each whole original owned receipt, exact argv/budget and both complete streams are re-admitted")
        tracked = receipt["tracked_processes"]
        need(type(tracked) is list and tracked
             and len({row["pid"] for row in tracked}) == len(tracked)
             and all(set(row) == {"pid","state","ppid","process_group","session","start_ticks"}
                 and all(type(row[key]) is int for key in ("pid","ppid","process_group","session","start_ticks"))
                 for row in tracked)
             and sum(row["pid"] == receipt["pid"] for row in tracked) == 1,
             "all original process identities and the one actually owned root remain in the receipt")
    actual = inputs.json(observed / "report.json")
    observation_receipt = processes[2]["receipt"]
    root_process = next(row for row in observation_receipt["tracked_processes"]
                        if row["pid"] == observation_receipt["pid"])
    need(actual == report["reference_record"] and actual["pid"] == observation_receipt["pid"]
         and actual["ppid"] == root_process["ppid"]
         and type(actual["glibcxx_cxx11_abi"]) is int and actual["glibcxx_cxx11_abi"] in (0,1)
         and inputs.read(directory / "execution/observe/runner.stdout") ==
             b'{"actual_ATen_calls":4608,"unexpected_exceptions":0}\n',
         "the complete actual C++ report and stdout belong to the exact observed child")
    for key in ("compiler_version_hex","torch_version_macro_hex"):
        decoded = bytes.fromhex(actual[key])
        need(decoded and decoded.hex() == actual[key],
             "every complete actual compiler/Torch version macro byte is retained: "+key)
    packed,population = collector.records(observed,contract,inputs)
    mapped = collector.mapped_libraries(observed,torch_root,anchor,inputs)
    need(population == report["population"] and mapped == report["mapped_libraries"]
         and identity(packed) == report["actual_packed"]
         and inputs.read(directory / "actual-packed.raw") == packed and len(packed) == 184320,
         "all4608 actual records, native result/error words and complete mapped-library proofs agree")
    need(type(primary_rows) is list and len(primary_rows) == 4418,
         "all original independently observed materialized public dtype pairs are required")
    primary = {}
    for row in primary_rows:
        need(set(row) == {"actual_index","request","packed","complete_actual_row"}
             and type(row["request"]) is list and len(row["request"]) == 3
             and all(type(value) is int for value in row["request"])
             and row["request"][0] in (0,1)
             and all(0 <= value < 47 for value in row["request"][1:])
             and type(row["packed"]) is int and 0 <= row["packed"] < 2**64
             and type(row["actual_index"]) is int and 0 <= row["actual_index"] < 30186,
             "each complete original primary row retains its original public observation index")
        request = tuple(row["request"])
        need(request not in primary,"every original materialized request is independently indexed once")
        primary[request] = row
    need(set(primary) == {(api,left,right) for api in range(2)
                         for left in range(47) for right in range(47)},
         "the entire original two-by47-by47 materialized population is retained")
    matches = []
    for index,api,left,right,word in struct.iter_unpack("<5Q",packed):
        if left < 47 and right < 47:
            original = primary[(api,left,right)]
            need(original["packed"] == word,
                 "actual independent C++ and original public Torch observations agree for every shared request")
            matches.append(dict(request=[api,left,right],actual_native_reference_index=index,
                original_public_actual_index=original["actual_index"],actual_packed=word))
    need(len(matches) == 4418 and population["additional_undefined_calls"] == 190,
         "all shared materialized pairs and all190 additional Undefined-containing pairs remain separate")
    for path,fact in retained.items():
        inputs.read(path,fact)
    need("torch" not in sys.modules and not any(name.startswith("torch.") for name in sys.modules),
         "complete pure reference readback imported no Torch or retained executable")
    proof = dict(schema="heptatorch.dtype-native-domain.reference-readback.v1",
        status="PASS_COMPLETE_NATIVE_CPP_REFERENCE_CUSTODY_4608",
        complete_collection_report=report,complete_reference_report=actual,
        complete_private_before=inputs.json(directory / "private-before.json"),
        complete_private_after=inputs.json(directory / "private-after.json"),
        complete_upstream_before=inputs.json(directory / "upstream-before.json"),
        complete_upstream_after=inputs.json(directory / "upstream-after.json"),
        complete_compiler_custody=custody,complete_mapped_libraries=mapped,
        complete_actual_rows=identity(inputs.read(observed / "rows.jsonl")),
        complete_actual_packed=identity(packed),population=population,
        complete_original_primary_rows=identity((canonical(primary_rows)+"\n").encode("utf-8")),
        every_materialized_request_match=matches,
        copied_manifest=dict(path=str(copied_manifest),**identity(inputs.read(copied_manifest))),
        complete_source_evidence_directory=str(source_directory),
        complete_original_collector_inputs_reverified=len(retained),
        original_public_actual_indices_not_used_as_native_row_indices=True,
        actual_independent_CPP_calls_observed=4608,original_materialized_pairs_crosschecked=4418,
        separate_added_undefined_pairs=190,actual_reference_processes=3,
        every_original_process_receipt_and_stream_bound=True,
        every_original_header_predicate_retained=True,all_header_copies_read_without_rewriting=True,
        current_reader_native_executed=False,current_reader_Torch_executed=False,
        retained_executable_started=False,native_schema_promoted=False,public_acceptance_promoted=False)
    return proof,packed

