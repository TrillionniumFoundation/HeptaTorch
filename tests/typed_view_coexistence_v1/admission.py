"""Pure admission of explicit2492 coexistence and its whole2487 parent across four original-limit cold images."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import struct

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_path = ROOT / "tests/public_leaf_canonical_handle_v1/common.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "88a50503bdc7c8e224d932347b695557f57d982c33a0c9d02e83205903ba7777":
    raise AssertionError("whole common admission source")
_spec = importlib.util.spec_from_file_location("leaf_admission_common", _path)
common = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
need, identity = common.need, common.identity
TOOL = ROOT / "tools/current_runtime/typed_view_coexistence_v1"
BUILD_SHA = "a4525fea478009613267b91fce98e331ca26acc0285d7a0d409f6ea881a5f5e7"
COMPOSE_SHA = "6e846b2ba9feb5be71ac904fb16d9cd8d0f89190a61f14717357d9ff6a342563"
BUILDER = common.load(TOOL / "build.py", "leaf_actual_cold_builder", BUILD_SHA)
COMPOSER = common.load(TOOL / "compose.py", "leaf_complete_source_constructor", COMPOSE_SHA)


def argument(argv, flag):
    need(argv.count(flag) == 1, "one literal actual command option")
    return argv[argv.index(flag) + 1]


def stages(inputs, root, report):
    rows = report["processes"]
    need(len(rows) == 4 and [row["label"] for row in rows] == ["compose","partition","cold-a","cold-b"],
         "all four actual complete build stages")
    python = rows[0]["argv"][0]
    parent = report["complete_source_proof"]["parent_path"]
    compiler = argument(rows[2]["argv"], "--compiler")
    linker = argument(rows[2]["argv"], "--linker")
    selected = root / "composed" / ("parent.hepta" if report["side"] == "parent" else "aggregate.hepta")
    common_argv = [python,"-I","-S","-B"]
    wanted = [
        [*common_argv,str(TOOL / "compose.py"),"--profile","2492","--source",parent,"--output",str(root / "composed")],
        [*common_argv,str(ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py"),
         "--runtime",str(selected),"--rng",str(ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta"),
         "--owners",str(ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta"),
         "--name",BUILDER.PROFILE,"--prefix",BUILDER.PREFIX,"--output",str(root / "source")],
    ]
    for label in ("cold-a","cold-b"):
        wanted.append([*common_argv,str(ROOT / "tools/current_runtime/linker_image16_v1/portable.py"),
            "--manifest",str(root / "source/manifest.json"),"--source-root",str(root / "source"),
            "--compiler",compiler,"--linker",linker,"--output",str(root / label)])
    for row, argv, timeout in zip(rows, wanted, (600,600,7200,7200)):
        destination = root / "processes" / row["label"]
        need(row == inputs.json(destination / "process.json")
             and row["argv"] == argv and row["cwd"] == str(ROOT)
             and row["timeout_seconds"] == timeout and row["started"] is True
             and row["pid"] > 0 and row["exit_code"] == 0 and row["timed_out"] is False
             and row["stdout_EOF"] is row["stderr_EOF"] is True
             and row["stdout"] == identity(inputs.read(destination / "stdout.bin"))
             and row["stderr"] == identity(inputs.read(destination / "stderr.bin"))
             and inputs.read(destination / "stderr.bin") == b"",
             "entire actual host process, command, deadline, stdout, stderr and EOF")
    paths = {TOOL / "build.py",Path(python).resolve(strict=True),Path(parent),
             Path(compiler),Path(linker),*[ROOT / path for path in BUILDER.PINS]}
    snapshots = report["complete_inputs"]
    need(set(snapshots) == {str(path) for path in paths}, "entire actual cold input census")
    for path in paths:
        raw = inputs.read(path)
        fact = snapshots[str(path)]
        need(identity(raw) == {key:fact[key] for key in ("bytes","sha256")}
             and fact["path"] == "inputs/" + identity(raw)["sha256"] + ".bin"
             and fact["mode"] == stat.S_IMODE(path.stat().st_mode)
             and inputs.read(root / fact["path"]) == raw
             and stat.S_IMODE((root / fact["path"]).stat().st_mode) == 0o400,
             "all original complete input snapshots and actual modes")
    need(identity(inputs.read(Path(compiler)))["sha256"] == BUILDER.COMPILER
         and identity(inputs.read(Path(linker)))["sha256"] == BUILDER.LINKER,
         "same fixed actual compiler and linker bytes")
    return dict(python=python, compiler=compiler, linker=linker, selected_source=str(selected))


def cold(inputs, root, label, manifest, source, implementation, inspector, image_proof, function_count):
    directory = root / label
    report_raw = inputs.read(directory / "build.json")
    report = json.loads(report_raw)
    need(report["schema"] == "heptatorch.complete-runtime-build.v1"
         and report["status"] == "PASS_NATIVE_BUILD_ONLY"
         and report["all_inputs_unchanged"] is True and report["objects_reused"] is False
         and report["result_executable_executed"] is False and report["torch_executed"] is False
         and report["historical_runtime_executed"] is False
         and report["runtime_qualified"] is False and report["full_pytorch_rewrite_complete"] is False
         and report["compiler_sha256"] == BUILDER.COMPILER
         and report["linker_sha256"] == BUILDER.LINKER
         and report["limits"] == implementation.LIMITS
         and report["linker_image16_derivation"] == image_proof
         and report["functions"] == function_count and report["units_planned"] == 44
         and report["source_sha256"] == identity(source)["sha256"]
         and report["profile"] == BUILDER.PROFILE
         and report["manifest_sha256"] == identity(inputs.read(root / "source/manifest.json"))["sha256"]
         and len(report["units"]) == 44 and len(report["processes"]) == 45
         and report["link_exit"] == 0, "all original complete cold-build predicates")
    need(inputs.read(directory / "manifest.json") == inputs.read(root / "source/manifest.json")
         and inputs.read(directory / "runtime.hepta") == source,
         "entire original cold source and manifest copies")
    checked_source, checked_units, summary = implementation.check_sources(manifest, root / "source", inputs.read)
    need(checked_source == source and all(report[key] == value for key,value in summary.items()),
         "entire original source/module/ABI/limits reader replayed")
    objects, views, units = [], [], []
    for (entry, raw_source, parsed), actual, process in zip(checked_units, report["units"], report["processes"][:-1]):
        name = entry["name"]
        obj = inputs.read(directory / (name + ".o"))
        need(inputs.read(directory / (name + ".hepta")) == raw_source
             and actual == dict(name=name, source_sha256=identity(raw_source)["sha256"],
                 object_sha256=identity(obj)["sha256"], object_bytes=len(obj),
                 functions=parsed["functions"], blocks=parsed["blocks"], instructions=parsed["instructions"],
                 compiler_exit=0, compiler_stderr_bytes=0),
             "every whole original unit, parsed body count and actual compiled object")
        need(len(obj) <= implementation.LIMITS["object_bytes"] and len(obj) >= 64
             and obj[:6] == b"\x7fELF\x02\x01" and struct.unpack_from("<H",obj,16)[0] == 1
             and struct.unpack_from("<H",obj,18)[0] == 62, "complete actual relocatable x86-64 object")
        need(process["name"] == name and process["input_sha256"] == identity(raw_source)["sha256"]
             and process["input_bytes"] == len(raw_source)
             and process["stdout_sha256"] == identity(obj)["sha256"] and process["stdout_bytes"] == len(obj),
             "actual native compiler input and complete output")
        objects.append(obj)
        views.append(inspector.inspect(raw_source,obj))
        units.append(dict(name=name,source=identity(raw_source),object=identity(obj)))
    budget = inspector.longest(views)
    need(budget["maximum_path_bytes"] <= implementation.LIMITS["stack_path_bytes"]
         and report["stack"] == {key:value for key,value in budget.items() if key != "per_function_path_bytes"},
         "entire original native stack-path reader independently replayed")
    request = b"HIACGS01" + struct.pack("<3Q",len(objects),4,0) + b"step"
    request += b"".join(struct.pack("<Q",len(obj)) + obj for obj in objects)
    need(inputs.read(directory / "link.request.bin") == request
         and len(request) <= implementation.LIMITS["link_bytes"], "complete actual original native link input")
    image = inputs.read(directory / "heptatorch")
    need(identity(image) == dict(bytes=report["native_bytes"],sha256=report["native_sha256"])
         and stat.S_IMODE((directory / "heptatorch").stat().st_mode) == 0o500
         and len(image) <= implementation.LIMITS["image_bytes"] and image[:6] == b"\x7fELF\x02\x01"
         and struct.unpack_from("<H",image,16)[0] == 2
         and struct.unpack_from("<H",image,18)[0] == 62, "complete actual executable and original mode/size gates")
    link = report["processes"][-1]
    need(link["name"] == "link" and link["input_sha256"] == identity(request)["sha256"]
         and link["input_bytes"] == len(request)
         and link["stdout_bytes"] == len(image) and link["stdout_sha256"] == identity(image)["sha256"],
         "actual complete native link output equals admitted ELF")
    for process in report["processes"]:
        need(process["started"] is True and process["exit_code"] == 0
             and process["stdout_EOF"] is process["stderr_EOF"] is True
             and process["stderr_bytes"] == 0 and process["stderr_sha256"] == identity(b"")["sha256"]
             and not process.get("timed_out",False)
             and inputs.read(directory / (process["name"] + ".stderr")) == b"",
             "all45 complete actual native compiler/link receipts retain original deadlines and EOF")
    for path, fact in report["inputs"].items():
        inputs.read(Path(path), fact)
    need(inputs.read(directory / "toolchain/stack-module-compiler",BUILDER.COMPILER)
         and inputs.read(directory / "toolchain/stack-linker-session",BUILDER.LINKER),
         "complete exact native tool copies")
    return dict(report=identity(report_raw), native=identity(image), units=units,
                stack=report["stack"], limits=report["limits"],
                native_compile_link_processes=45), objects, image, report


def side(inputs, root, name, partition, implementation, inspector, image_proof):
    report_raw = inputs.read(root / "candidate.json")
    report = json.loads(report_raw)
    selected = BUILDER.PARENT if name == "parent" else BUILDER.CURRENT
    function_count = 2487 if name == "parent" else 2492
    need(report["schema"] == "heptatorch.typed-view-coexistence.cold-build.v1"
         and report["status"] == "PASS_COMPLETE_EXPLICIT2492_SIDE_TWO_COLD_BUILDS_ONLY"
         and report["side"] == name and report["profile"] == BUILDER.PROFILE
         and report["selected_parent_profile"] == "2492"
         and report["compiler_sha256"] == BUILDER.COMPILER and report["linker_sha256"] == BUILDER.LINKER
         and report["source"] == selected and report["original_source"] == BUILDER.PARENT
         and report["candidate_source"] == BUILDER.CURRENT
         and report["functions"] == function_count and report["parent_functions"] == 2487
         and report["complete_object_count"] == 44 and report["native_tool_processes"] == 90
         and report["all_inputs_unchanged"] is report["complete_objects_and_native_reproduced"] is True
         and report["complete_original_portable_source_object_stack_and_process_predicates_executed"] is True
         and all(report[key] is False for key in ("native_runtime_executed","actual_Torch_executed",
             "historical_runtime_or_objects_reused","numerical_qualification_transferred",
             "saved_failure_cause_confirmed","runtime_qualified","full_pytorch_rewrite_complete"))
         and report["public_qualification"] == "HOLD", "complete two-cold side report and honest scope")
    base_parent = inputs.read(root / "composed/parent.hepta",BUILDER.PARENT)
    parent, candidate, proof = COMPOSER.compose(base_parent,"2492")
    need(inputs.read(root / "composed/parent.hepta",BUILDER.PARENT) == parent
         and inputs.read(root / "composed/aggregate.hepta",BUILDER.CURRENT) == candidate,
         "both complete guarded aggregates reconstructed with every original scope and wrapper inverse")
    proof_raw = inputs.read(root / "composed/source-admission.json")
    actual_proof = json.loads(proof_raw)
    need(set(actual_proof) == set(proof) |
             {"parent_path","complete_parent_copy","complete_candidate_path","producer"}
         and all(actual_proof[key] == value for key,value in proof.items())
         and actual_proof["complete_parent_copy"] == "parent.hepta"
         and actual_proof["complete_candidate_path"] == "aggregate.hepta"
         and actual_proof == report["complete_source_proof"]
         and report["complete_source_admission"] == identity(proof_raw),
         "entire actual two-layer constructor proof and every complete original and added body")
    inputs.read(Path(actual_proof["parent_path"]),BUILDER.PARENT)
    BUILDER.historical_complete2487_source_proof(proof["complete_prior_scoped2487_source_admission"])
    for filename in ("compose.py","source-edits.json","gateways.hepta","protocol.json"):
        fact = BUILDER.PINS["tools/current_runtime/typed_view_coexistence_v1/" + filename]
        need(actual_proof["producer"][filename] == fact
             and inputs.read(root / "composed/producer" / filename,fact) == inputs.read(TOOL / filename,fact),
             "complete actual guarded source constructor snapshots")
    process_inputs = stages(inputs,root,report)
    source = parent if name == "parent" else candidate
    need(report["selected_source_path"] == process_inputs["selected_source"]
         and inputs.read(root / "source/runtime.hepta") == source, "selected actual side's entire source")
    rng = inputs.read(ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta")
    owners = inputs.read(ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta")
    units = partition.partition(source,rng,owners,BUILDER.PREFIX)
    parsed = implementation.parse_source(source)
    manifest = dict(schema="heptatorch.complete-runtime-source.v1",name=BUILDER.PROFILE,
        runtime=dict(path="runtime.hepta",sha256=identity(source)["sha256"],
                     **{key:parsed[key] for key in ("functions","blocks","instructions")}),
        units=[dict(name=unit,path="units/" + unit + ".hepta",sha256=identity(raw)["sha256"]) for unit,raw in units])
    manifest_raw = inputs.read(root / "source/manifest.json")
    need(len(units) == 44 and implementation.json_bytes(manifest) == manifest_raw
         and report["manifest"] == identity(manifest_raw), "entire original44-unit partition regenerated")
    for unit,raw in units:
        need(inputs.read(root / "source/units" / (unit + ".hepta")) == raw, "complete exact original unit source")
    _,_,summary = implementation.check_sources(manifest,root / "source",inputs.read)
    partition_report = inputs.json(root / "source/partition.json")
    need(partition_report["schema"] == "heptatorch.complete-runtime-partition.v1"
         and partition_report["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
         and all(partition_report[key] == value for key,value in summary.items())
         and partition_report["manifest_sha256"] == identity(manifest_raw)["sha256"]
         and partition_report["compiler_executed"] is partition_report["runtime_executed"] is False
         and partition_report["original_unit_pins_reproduced"] is False,
         "complete original source-only partition receipt")
    for path,digest in partition_report["inputs"].items():
        inputs.read(Path(path),digest)
    records, objects, images, reports = [], [], [], []
    for label in ("cold-a","cold-b"):
        record, obj, image, cold_report = cold(inputs,root,label,manifest,source,implementation,inspector,image_proof,function_count)
        records.append(record);objects.append(obj);images.append(image);reports.append(cold_report)
    need(objects[0] == objects[1] and images[0] == images[1]
         and reports[0]["units"] == reports[1]["units"]
         and records[0]["stack"] == records[1]["stack"] and records[0]["limits"] == records[1]["limits"],
         "both full native images, every object and all original stack/limit results reproduce")
    need(report["native"] == identity(images[0]) and len(report["cold_builds"]) == 2,
         "selected whole image identity and complete cold records")
    for label, recorded, actual, cold_report in zip(("cold-a","cold-b"),report["cold_builds"],records,reports):
        need(recorded == dict(label=label,report=actual["report"],source_sha256=identity(source)["sha256"],
            native=actual["native"],units=cold_report["units"],stack=actual["stack"],limits=actual["limits"]),
            "all actual cold report fields match side producer")
    first_stat = (root / "cold-a/heptatorch").stat()
    second_stat = (root / "cold-b/heptatorch").stat()
    need((first_stat.st_dev,first_stat.st_ino) != (second_stat.st_dev,second_stat.st_ino)
         and first_stat.st_nlink == second_stat.st_nlink == 1,
         "two separately written actual cold executable inodes")
    return dict(root=str(root),side=name,source=selected,native=identity(images[0]),
        complete_side_report=identity(report_raw),source_admission=identity(proof_raw),
        complete_actual_source_proof=actual_proof,manifest=identity(manifest_raw),
        cold_builds=records,whole_source_inverse_replayed=True,
        native_compile_link_processes=90), units, objects[0], images[0]


def canonical_parent_source(inputs):
    historical_base = BUILDER.PINS["reports/public_leaf_canonical_handle_v1/candidate2440.hepta"]
    directory = ROOT / "tools/current_runtime/public_leaf_canonical_handle_v1"
    original_path = ROOT / "reports/f32_factory_explicit_modes_v1/original2440.hepta"
    canonical_path = ROOT / "reports/public_leaf_canonical_handle_v1/candidate2440.hepta"
    for filename in ("compose.py", "source-edits.json", "leaf_enable.hepta"):
        relative = (directory / filename).relative_to(ROOT).as_posix()
        inputs.read(directory / filename, BUILDER.PINS[relative])
    original = inputs.read(original_path, BUILDER.PINS[original_path.relative_to(ROOT).as_posix()])
    constructor = common.load(directory / "compose.py", "scope64_complete_original_canonical_constructor",
        BUILDER.PINS["tools/current_runtime/public_leaf_canonical_handle_v1/compose.py"])
    canonical_source, proof = constructor.compose(original, "2440")
    need(canonical_source == inputs.read(canonical_path, historical_base)
         and identity(canonical_source) == historical_base
         and proof["schema"] == "heptatorch.public-leaf-canonical-handle.source-admission.v1"
         and proof["status"] == "SOURCE_ONLY_CANONICAL_LEAF_HANDLE_DERIVED"
         and proof["source"] == historical_base
         and proof["original_source"] == identity(original)
         and proof["functions"] == 2440 and proof["unchanged_function_count"] == 2439
         and len(proof["complete_leaf_dependencies"]) == 28
         and len(proof["local_edits"]) == 3 and len(proof["whole_source_edits"]) == 1
         and all(proof[key] is True for key in ("whole_forward", "whole_position_inverse",
             "whole_global_inverse", "original_validation_and_requires_grad_write_preserved"))
         and all(proof[key] is False for key in ("Owner_layout_changed", "Owner_header_fields_added",
             "function_arity_changed", "command_format_or_version_changed", "host_response_projection_used",
             "transaction_or_post_sync_changed", "compiler_executed", "native_executed", "Torch_executed",
             "saved_failure_cause_confirmed", "previous_qualification_transferred", "runtime_qualified")),
         "whole original2440 to canonical2440 source constructor and every original leaf inverse")
    return dict(original_source=identity(original), canonical_source=identity(canonical_source),
                complete_original_constructor_proof=proof,
                original_constructor=identity(inputs.read(directory / "compose.py")),
                native_executed=False, old_runtime_qualification_transferred=False)


def complete_legacy_parent_source(inputs):
    directory = ROOT / "tools/current_runtime/legacy_autograd_session_v1"
    canonical_path = ROOT / "reports/legacy_autograd_session_v1/original2483.hepta"
    base_path = ROOT / "reports/scoped_complete2487_v1/original2487.hepta"
    for relative in COMPOSER.SUPPORT:
        inputs.read(ROOT / relative,BUILDER.PINS[relative])
    constructor_path = directory / "compose.py"
    constructor_pin = BUILDER.PINS[constructor_path.relative_to(ROOT).as_posix()]
    inputs.read(constructor_path,constructor_pin)
    constructor = common.load(constructor_path,"complete2487_original_legacy_constructor",constructor_pin)
    canonical_source = inputs.read(canonical_path,BUILDER.PINS[canonical_path.relative_to(ROOT).as_posix()])
    base_source,proof = constructor.compose(canonical_source)
    need(base_source == inputs.read(base_path,BUILDER.BASE_PARENT)
         and identity(base_source) == BUILDER.BASE_PARENT
         and proof["source"] == BUILDER.BASE_PARENT
         and proof["original_source"] == identity(canonical_source),
         "whole original canonical2483 to current2487 ancestry reconstructed and byte-identical")
    BUILDER.historical_legacy_source_proof(proof)
    for relative,fact in proof["complete_support_sources"].items():
        need(relative in BUILDER.PINS and fact == BUILDER.PINS[relative],
             "all complete original legacy constructor support identities remain fixed")
        inputs.read(ROOT / relative,fact)
    return dict(original_canonical_source=identity(canonical_source),base_source=identity(base_source),
                complete_original_constructor_proof=proof,original_constructor=identity(inputs.read(constructor_path)),
                native_executed=False,old_runtime_qualification_transferred=False)


def admit(parent_build,candidate_build):
    parent_build,candidate_build = Path(parent_build).resolve(strict=True),Path(candidate_build).resolve(strict=True)
    need(parent_build != candidate_build and parent_build not in candidate_build.parents
         and candidate_build not in parent_build.parents, "separate complete cold side directories")
    before = {name:common.inventory(path) for name,path in (("parent",parent_build),("candidate",candidate_build))}
    inputs = common.Inputs()
    inputs.read(Path(__file__).resolve())
    inputs.read(Path(common.__file__).resolve(), "88a50503bdc7c8e224d932347b695557f57d982c33a0c9d02e83205903ba7777")
    original_canonical_source = canonical_parent_source(inputs)
    original_legacy_source = complete_legacy_parent_source(inputs)
    inputs.read(TOOL / "build.py",BUILD_SHA)
    for path,fact in BUILDER.PINS.items():
        inputs.read(ROOT / path,fact)
    partition = common.load(ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py",
                            "leaf_original_partition",BUILDER.PINS["tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py"])
    image_wrapper = common.load(ROOT / "tools/current_runtime/linker_image16_v1/portable.py",
                               "leaf_original_image16",BUILDER.PINS["tools/current_runtime/linker_image16_v1/portable.py"])
    implementation, derived_body, image_proof = image_wrapper.module()
    inspector = common.load(ROOT / "tools/stack_budget/inspect_stack.py","leaf_original_stack",
                            BUILDER.PINS["tools/stack_budget/inspect_stack.py"])
    records, source_units, objects, images = {}, {}, {}, {}
    for name,root in (("parent",parent_build),("candidate",candidate_build)):
        records[name],source_units[name],objects[name],images[name] = side(
            inputs,root,name,partition,implementation,inspector,image_proof)
    for record in records.values():
        proof = record["complete_actual_source_proof"]
        prior = proof["complete_prior_scoped2487_source_admission"]
        need(prior["complete_prior_legacy_source_admission"] ==
                 original_legacy_source["complete_original_constructor_proof"]
             and prior["complete_original_canonical2440_source_admission"] ==
                 original_canonical_source["complete_original_constructor_proof"],
             "both complete cold-side proofs retain the same fully replayed current2487 and historical2440 ancestry")
    need([name for name,_ in source_units["parent"]] == [name for name,_ in source_units["candidate"]],
         "same44 complete unit names and grouping")
    changed = []
    for (name,old),(_,new),old_object,new_object in zip(
            source_units["parent"],source_units["candidate"],objects["parent"],objects["candidate"]):
        if old == new:
            need(old_object == new_object, "unchanged complete source unit reproduces the exact same object")
        else:
            changed.append(name)
            need(old_object != new_object, "changed explicit scope unit has distinct actual compiled object")
    need(changed == [BUILDER.PREFIX + "_" + str(index).zfill(2) for index in range(42)]
         and images["parent"] != images["candidate"],
         "all42 regrouped core source/object units and different complete paired native images")

    inode_keys = [(path.stat().st_dev,path.stat().st_ino) for root in (parent_build,candidate_build)
                  for path in (root / "cold-a/heptatorch",root / "cold-b/heptatorch")]
    need(len(set(inode_keys)) == 4, "four separate fresh cold executable inodes")
    complete_inputs = inputs.finish()
    after = {name:common.inventory(path) for name,path in (("parent",parent_build),("candidate",candidate_build))}
    need(before == after, "entire four-cold evidence inventories unchanged during full reader replay")
    return dict(schema="heptatorch.typed-view-coexistence.paired-build-admission.v1",
        status="PASS_COMPLETE_EXPLICIT2492_PAIRED_SOURCE_FOUR_COLD_IMAGES_AND_ORIGINAL_BUILD_READERS",
        sides=records,complete_input_bindings=complete_inputs,complete_cold_inventories=after,
        unchanged_source_and_object_units=2,changed_source_and_object_units=changed,
        complete_original_canonical_parent_derivation=original_canonical_source,
        complete_legacy2487_base_derivation=original_legacy_source,
        complete_objects_read=176,native_compile_link_processes=180,
        complete_original_image16_derivation=image_proof,complete_actual_build_implementation=identity(derived_body),
        original_compiler_limits_unchanged=True,original_stack_limits_unchanged=True,
        native_executed_by_reader=False,Torch_executed_by_reader=False,
        old_runtime_qualification_transferred=False,runtime_qualified=False,public_qualification="HOLD")
