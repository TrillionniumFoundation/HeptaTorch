"""Full weighted3483 current cold admission, with the entire original3471 reader executed first."""
import hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
WEIGHTED_SOURCE={'bytes': 11372821, 'sha256': '5d5d7f951cc5193d2f61d491ceaf4f222b0ab7955591badc6b71b9ef2f7d244d'}
WEIGHTED_NATIVE={'bytes': 12791808, 'sha256': '51216ad7edc4a46f55050170744de4a8afc1192980fee21146cccb4b00540cf0'}
WEIGHTED_PAIR={'bytes': 41330, 'sha256': 'c6ef102b4510072b94df19b0008105168bcc33df309471a25b75b0060d17b846'}
PARENT_SOURCE=dict(bytes=11316532,sha256="5df78f18e9d8296457ecd1a226485342dd83ccb4a39f6af26b8ec751cad25c6f")
PARENT_NATIVE=dict(bytes=12734464,sha256="06c37b7cd5300cbd17e0b13b734ee9f2d98c6b367a11b93a650c093fbd745f6f")
PARENT_PAIR=dict(bytes=35298,sha256="5587640030643d50ce8296951293ea7dc0ce2443c13477ba2d9b62b3c18770e5")
PARENT_PROOF=dict(bytes=123315,sha256="0720fdf70bdde93d8b8834a0240bc75415fa12de8dcedf596367bf26fe1c037a")
def whole_inverse(old,new,rule,need,pin):
    need(pin(old)==rule["original"] and pin(new)==rule["candidate"] and rule["whole_file_inverse"] is True,"whole current producer inverse pins")
    forward=old.decode();back=new.decode()
    for edit in rule["edits"]:
        need(forward.count(edit["before"])==edit["occurrences"],"whole current producer forward cardinality")
        forward=forward.replace(edit["before"],edit["after"])
    for edit in reversed(rule["edits"]):
        need(back.count(edit["after"])==edit["occurrences"],"whole current producer inverse cardinality")
        back=back.replace(edit["after"],edit["before"])
    need(forward.encode()==new and back.encode()==old,"every original producer byte restored")

def saved_geometry_inverse(old,new,rule,need,pin):
    need(pin(old)==rule["original"] and pin(new)==rule["derived"] and rule["whole_original_inverse"] is True,"whole Saved geometry producer inverse pins")
    forward=old.decode();back=new.decode()
    for e in rule["edits"]:
        need(forward.count(e["before"])==e["count"],"whole successor forward cardinality");forward=forward.replace(e["before"],e["after"])
    for e in reversed(rule["edits"]):
        need(back.count(e["after"])==e["count"],"whole successor reverse cardinality");back=back.replace(e["after"],e["before"])
    need(forward.encode()==new and back.encode()==old,"complete original current3483 cold source recovered")

def admit(paired_root,expected_native,read,pin,need,*,expected_pair):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated complete paired reader")
    outer=Path(paired_root)
    need(expected_native==WEIGHTED_NATIVE and expected_pair==WEIGHTED_PAIR,"new actual3483 image and complete pair identity")
    ledger,modes,stable={},{},{}
    stat_fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
    def bind(path, wanted=None):
        path = Path(path)
        need(path.is_absolute() and ".." not in path.parts, "absolute complete physical input")
        first = path.lstat()
        need(stat.S_ISREG(first.st_mode) and first.st_nlink == 1 and not path.is_symlink(),
             "ordinary single-link complete file " + str(path))
        raw = read(path)
        last = path.lstat()
        need(isinstance(raw, bytes) and len(raw) == first.st_size and
             all(getattr(first, k) == getattr(last, k) for k in stat_fields),
             "stable complete file read " + str(path))
        identity = pin(raw)
        need(identity == dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()),
             "independent complete-byte identity " + str(path))
        if wanted is not None:
            need(identity == {k: wanted[k] for k in ("bytes", "sha256")},
                 "entire expected file " + str(path))
        key = str(path)
        physical = tuple(getattr(last, k) for k in stat_fields)
        need(ledger.setdefault(key, identity) == identity and
             modes.setdefault(key, stat.S_IMODE(last.st_mode)) == stat.S_IMODE(last.st_mode) and
             stable.setdefault(key, physical) == physical, "unchanged complete physical input " + key)
        return raw

    def load(name, path):
        raw = bind(path)
        spec = importlib.util.spec_from_file_location(name, path)
        value = importlib.util.module_from_spec(spec)
        sys.modules[name] = value
        spec.loader.exec_module(value)
        need(bind(path) == raw, "whole frozen reader unchanged after import")
        return value

    def inventory(directory, exclude_report=False):
        d = Path(directory)
        need(stat.S_ISDIR(d.lstat().st_mode) and not d.is_symlink(), "ordinary complete inventory root")
        result = {}
        for path in sorted(d.rglob("*")):
            item = path.lstat()
            need(not path.is_symlink(), "no indirect product or directory")
            if stat.S_ISDIR(item.st_mode):
                continue
            need(stat.S_ISREG(item.st_mode) and item.st_nlink == 1, "only complete regular single-link products")
            raw = bind(path)
            if not (exclude_report and path == d / "build.json"):
                result[path.relative_to(d).as_posix()] = dict(mode=stat.S_IMODE(item.st_mode), **pin(raw))
        return result
    here=Path(__file__).resolve().parent
    bind(Path(__file__).resolve())
    lock=json.loads(bind(here/"weighted3483-complete-physical-lock.json"))
    need(lock["schema"]=="heptatorch.class-index-weighted.saved-geometry3483.complete-physical-lock.v2" and
         outer==Path("/tmp/HeptaTorch-class-index-weighted-saved3483-native-H-v2/native-sampled-v2"),"exact frozen current paired root")
    root=outer.parent;repository=root/"repository"
    package=repository/"tools/current_runtime/class_index_weighted_saved_geometry_v2"
    source_root=Path("/tmp/HeptaTorch-class-index-weighted-saved3483-source-H-v2")
    source_repository=source_root/"repository"
    source_package=source_repository/"tools/current_runtime/class_index_weighted_saved_geometry_v2"
    source_work=source_root/"source-v1";paired=outer/"build";builder=paired/"builder"
    original=load("weighted3483_whole_original3471_paired",here/"basis-native3483-v1/basis-native3471/paired_admission.py")
    need(pin(bind(here/"basis-native3483-v1/basis-native3471/paired_admission.py"))==lock["original_paired_reader"],"whole original3471 reader")
    _process=original._process
    LIMITS=original.LIMITS;RESOURCE=original.RESOURCE;SUPERVISOR=original.SUPERVISOR
    JOINT_RESOURCE_LIMITS=original.JOINT_RESOURCE_LIMITS
    predecessor=original.admit(Path("/tmp/HeptaTorch-joint-training3471-H-v1/native-sampled-v1"),PARENT_NATIVE,bind,pin,need,expected_pair=PARENT_PAIR)
    need(predecessor["source"]==PARENT_SOURCE and predecessor["functions"]==3471 and
         predecessor["numerical_qualification_transferred"] is False and predecessor["numerical_qualification_granted"] is False,
         "complete original3471 admission executed without numerical transfer")
    source_authority=original._joint_authority(lock["source_authority"],lock["source_streams"],lock["source_launch"],"1a289db0dbd-774e-5c2e",need,pin)
    paired_authority=original._joint_authority(lock["paired_authority"],lock["paired_streams"],lock["paired_launch"],"1a289e022fd-774e-5c6a",need,pin)
    for relative,wanted in lock["current_package"].items():
        local=bind(here/"current-source"/relative,wanted)
        need(bind(package/relative,wanted)==local and modes[str(package/relative)]==0o644,"all complete frozen current producer files")
    source_config_raw=bind(source_root/"request-config.json")
    source_config=json.loads(source_config_raw)
    need({k:v for k,v in source_config.items() if k!="files"}==lock["source_request_metadata"] and
         set(source_config["files"])==set(lock["source_hydration_pins"]) and len(source_config["files"])==16,
         "whole actual weighted source request metadata and exact sixteen-file hydration")
    expected_source_inputs={}
    for name,row in source_config["files"].items():
        raw=bind(source_package/name,lock["source_hydration_pins"][name])
        need(row["pin"]==pin(raw) and row["content"].encode()==raw and raw==bind(package/name) and modes[str(source_package/name)]==0o644,
             "complete actual source file and separately hydrated cold source agree")
        expected_source_inputs[str(source_package/name)]=pin(raw)
    parent=Path(source_config["parent"]);supervisor=Path(source_config["supervisor"])
    need(source_config["source"]==WEIGHTED_SOURCE and source_config["parent_pin"]==PARENT_SOURCE and source_config["supervisor_pin"]==SUPERVISOR,
         "complete current source and original parent identities")
    parent_raw=bind(parent,PARENT_SOURCE);bind(supervisor,SUPERVISOR)
    expected_source_inputs[str(parent)]=PARENT_SOURCE;expected_source_inputs[str(supervisor)]=SUPERVISOR
    source_inputs_raw=bind(source_root/"complete-inputs.json")
    need(json.loads(source_inputs_raw)==expected_source_inputs and len(expected_source_inputs)==18,"exact eighteen complete source-process inputs before output creation")
    source_raw=bind(source_work/"aggregate.hepta",WEIGHTED_SOURCE)
    source_proof_raw=bind(source_work/"source-admission.json",lock["source_proof"])
    source_proof=json.loads(source_proof_raw)
    composer=load("weighted3483_current_complete_source",package/"compose.py")
    files=composer.source_inputs()
    need({n:pin(b) for n,b in files.items()}==source_proof["source_inputs"]==lock["source_hydration_pins"],"complete weighted source producer input set")
    rebuilt,reproof,current=composer.generate(parent_raw)
    controls=composer.negative_controls(parent_raw,rebuilt,current)
    need(rebuilt==source_raw and reproof==source_proof["proof"] and controls==source_proof["negative_controls"] and
         len(controls)==19 and reproof["whole_previous_source_inverse"] is True and all(r["status"]=="REJECTED" for r in controls),"whole current source, all inverse and all source rejection controls replayed")
    need(source_proof["schema"]=="heptatorch.class-index-weighted.saved-geometry.source.v2" and source_proof["status"]=="PASS_COMPLETE_CLASS_INDEX_WEIGHTED_SOURCE_ONLY" and
         source_proof["functions"]==3483 and source_proof["source"]==WEIGHTED_SOURCE and source_proof["all_inputs_unchanged"] is True and
         source_proof["parent_input"]==dict(path=str(parent),compressed=False,**PARENT_SOURCE) and
         all(source_proof[k] is False for k in ("native_compilation_executed","fixed_torch_reference_executed","numerical_qualification_transferred","numerically_qualified","full_pytorch_rewrite_complete")),
         "entire source-only scope and exact parent input")
    source_outer_raw=bind(source_root/"report.json",lock["source_outer"]);source_outer=json.loads(source_outer_raw)
    need(source_outer["schema"]=="heptatorch.class-index-weighted.saved-geometry.H-source.v2" and source_outer["status"]=="PASS_COMPLETE_WEIGHTED_H_SOURCE" and
         source_outer["functions"]==3483 and source_outer["source"]==WEIGHTED_SOURCE and source_outer["source_proof"]==pin(source_proof_raw) and
         source_outer["complete_input_count"]==19 and source_outer["all_inputs_unchanged"] is True and
         all(source_outer[k] is False for k in ("Torch_executed","native_compilation_executed","numerical_qualification_transferred")),"whole actual weighted source receipt")
    source_argv=[sys.executable,"-I","-S","-B",str(source_package/"compose.py"),"--parent",str(parent),"--output",str(source_work)]
    source_logs=source_root/"source-process"
    need(json.loads(bind(source_logs/"request.json"))==dict(argv=source_argv,cwd=str(source_repository),timeout_seconds=300),"whole original source300 request")
    source_terminal=json.loads(bind(source_logs/"terminal.json"))
    need(source_terminal==source_outer["process"]==json.loads(bind(source_logs/"runner.json")) and source_terminal["argv"]==source_argv and source_terminal["timeout_seconds"]==300,"whole actual source completion")
    _process(source_terminal,need,"weighted3483 actual source",pid=True)
    for channel in ("stdout","stderr"):bind(source_logs/("runner."+channel),dict(bytes=source_terminal[channel+"_bytes"],sha256=source_terminal[channel+"_sha256"]))
    # The cold producer really reran the complete original3471 producer. The original full admission above also repeats that exact proof.
    original_proof=json.loads(bind(package/"basis-v1/parent3471-source-admission.json",PARENT_PROOF))
    need(original_proof==predecessor["complete_source_proof"]==reproof["complete_original_parent_source_proof"],"whole original parent producer proof, never a transferred numeric result")
    parent_config_raw=bind(package/"basis-parent3471-config.json",lock["parent_config"])
    parent_config=json.loads(parent_config_raw)
    need(parent_config["source"]==PARENT_SOURCE and parent_config["source_proof"]==PARENT_PROOF,"complete original parent controller configuration")
    producer_inputs=dict(original_proof["input_files"])
    for path,wanted in producer_inputs.items():bind(Path(path),wanted)
    for name,raw in files.items():producer_inputs[str(package/name)]=pin(bind(package/name,pin(raw)))
    producer_inputs[str(parent)]=PARENT_SOURCE;producer_inputs[str(package/"basis-parent3471-config.json")]=pin(parent_config_raw)
    need(len(producer_inputs)==73,"complete55 original derivation files, sixteen current inputs, parent and original config")
    resource_config_raw=bind(outer/"request-config.json");resource_config=json.loads(resource_config_raw)
    need(resource_config==lock["resource_config"] and resource_config["source"]==WEIGHTED_SOURCE and resource_config["source_proof"]==pin(source_proof_raw) and
         resource_config["repository"]==str(repository) and resource_config["output"]==str(outer) and resource_config["source_work"]==str(source_work) and
         resource_config["parent"]==str(parent) and resource_config["supervisor"]==str(supervisor) and resource_config["resource_limits"]==JOINT_RESOURCE_LIMITS,
         "every exact actual weighted cold configuration field")
    builder_source=Path(resource_config["builder"])
    need(builder_source==Path("/tmp/HeptaTorch-joint-training3471-H-v1/repository"),"unchanged original eight-builder source root")
    fixed_raw=bind(package/"builder-lock.json",dict(bytes=2236,sha256="d1a84e6420dcc20395375d4b2be83de0c4c1f6c4a836b7a6dcda5459d00f09e7"));fixed=json.loads(fixed_raw)
    need(len(fixed["builder_pins"])==8 and set(fixed["tool_pins"])=={"compiler","linker"},"all original dense builders and tools")
    config=dict(compiler=resource_config["compiler"],linker=resource_config["linker"],tool_pins=fixed["tool_pins"],builder_pins=fixed["builder_pins"])
    for name in ("compiler","linker"):bind(Path(config[name]),config["tool_pins"][name])
    for relative,wanted in config["builder_pins"].items():
        original_raw=bind(builder_source/relative,wanted)
        need(bind(builder/relative,wanted)==original_raw and modes[str(builder/relative)]==0o644,"entire copied native builder and original mode")
    driver_raw=bind(package/"build.py",resource_config["builder_driver_pin"])
    wrapper_raw=bind(package/"resource_build.py",resource_config["wrapper_pin"])
    old_cold_inverse=json.loads(bind(package/"basis-cold-inverse-v1.json"))
    for name,basis,target in (("build.py","basis-build3471.py","basis-build3483.py"),("resource_build.py","basis-resource-build3471.py","basis-resource-build3483.py")):
        rule=old_cold_inverse["files"][name]
        need(len(rule["edits"])==(10 if name=="build.py" else 8),"all exact original cold controller inverse edits")
        whole_inverse(bind(package/basis),bind(package/target),rule,need,pin)
    cold_inverse=json.loads(bind(package/"cold-inverse.json"))
    need(cold_inverse["original_cold_inverse"]==pin(bind(package/"basis-cold-inverse-v1.json")),"whole original cold inverse document")
    for name,rule in cold_inverse["files"].items():
        need(len(rule["edits"])==(4 if name=="build.py" else 2),"only complete current source wiring edits")
        saved_geometry_inverse(bind(package/rule["basis"]),bind(package/name),rule,need,pin)
    pair_raw=bind(paired/"report.json",WEIGHTED_PAIR);pair=json.loads(pair_raw)
    need(pair["schema"]=="heptatorch.class-index-weighted.saved-geometry3483.paired-native.v2" and pair["status"]=="PASS_COMPLETE_PAIRED_NATIVE_BUILD" and
         pair["source"]==WEIGHTED_SOURCE and pair["native"]==WEIGHTED_NATIVE and pair["functions"]==3483 and pair["units"]==30 and pair["products_per_build"]==97 and
         all(pair[k] is True for k in ("complete_products_identical","native_limits_unchanged","inputs_unchanged")) and
         all(pair[k] is False for k in ("Torch_executed","native_application_executed","numerical_qualification_transferred","full_pytorch_rewrite_complete")),
         "new actual source and both new full native builds with separate numeric scope")
    expected_pair_inputs=dict(producer_inputs)
    for path in (package/"build.py",package/"builder-lock.json",source_work/"aggregate.hepta",source_work/"source-admission.json",supervisor):expected_pair_inputs[str(path)]=pin(bind(path))
    for name in ("compiler","linker"):expected_pair_inputs[config[name]]=config["tool_pins"][name]
    for relative,wanted in config["builder_pins"].items():
        expected_pair_inputs[str(builder_source/relative)]=wanted;expected_pair_inputs[str(builder/relative)]=wanted
    need(pair["inputs"]==expected_pair_inputs and len(expected_pair_inputs)==96,"all96 independently reconstructed complete paired inputs")
    for path,wanted in expected_pair_inputs.items():bind(Path(path),wanted)
    partition_dir = paired / "partition"
    partition_raw = bind(partition_dir / "partition.json")
    partition = json.loads(partition_raw)
    need(partition["schema"] == "heptatorch.complete-runtime-partition.v1" and
         partition["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN" and
         partition["source_sha256"] == WEIGHTED_SOURCE["sha256"] and partition["functions"] == 3483 and
         partition["complete_core_bodies_matched"] == 3483 and partition["units_planned"] == 30 and
         partition["compiler_executed"] is False and partition["runtime_executed"] is False,
         "complete actual source partition")
    part = builder / "tools/current_runtime/integrated_is_set_to1317_v1"
    part_expected = {str(source_work / "aggregate.hepta"): WEIGHTED_SOURCE["sha256"]}
    for name in ("build_portable.py", "partition_portable.py", "rng03.hepta", "owners.hepta"):
        path = part / name
        part_expected[str(path)] = pin(bind(path))["sha256"]
    need(partition["inputs"] == part_expected, "all and only original partition inputs")
    manifest_pin = pin(bind(partition_dir / "manifest.json"))
    need(manifest_pin["sha256"] == partition["manifest_sha256"], "whole actual partition manifest")
    partition_inventory = inventory(partition_dir)
    need(pin(bind(partition_dir / "runtime.hepta")) == WEIGHTED_SOURCE, "whole partition runtime")

    # The three actual process requests are reconstructed from the frozen driver.
    script = builder / "tools/current_runtime/linker_image16_v1/portable.py"
    phases = [
        ("partition", part / "partition_portable.py",
         ["--runtime", source_work / "aggregate.hepta", "--rng", part / "rng03.hepta",
          "--owners", part / "owners.hepta", "--name", "class-index-weighted-saved-geometry",
          "--prefix", "classweightedsaved3483", "--output", partition_dir]),
    ]
    for label in ("native-first", "native-second"):
        phases.append((label, script,
                       ["--manifest", partition_dir / "manifest.json", "--source-root", partition_dir,
                        "--compiler", config["compiler"], "--linker", config["linker"],
                        "--output", paired / label]))
    need([p["phase"] for p in pair["processes"]] == [p[0] for p in phases],
         "all three original cold stages in exact order")
    phase_records = {}
    for (label, script_path, arguments), recorded_phase in zip(phases, pair["processes"]):
        logs = paired / "processes" / label
        request_raw = bind(logs / "request.json")
        request = json.loads(request_raw)
        expected_argv = [sys.executable, "-I", "-S", "-B", str(script_path), *map(str, arguments)]
        need(request == dict(argv=expected_argv, cwd=str(paired), timeout_seconds=1200),
             "entire actual phase intent " + label)
        terminal_raw = bind(logs / "terminal.json")
        terminal = json.loads(terminal_raw)
        need(terminal == recorded_phase["terminal"] == json.loads(bind(logs / "runner.json")) and
             terminal["argv"] == expected_argv and terminal["timeout_seconds"] == 1200,
             "all actual request, runner, embedded and terminal fields " + label)
        _process(terminal, need, label, pid=True)
        streams = {}
        for channel in ("stdout", "stderr"):
            wanted = dict(bytes=terminal[channel + "_bytes"], sha256=terminal[channel + "_sha256"])
            streams[channel] = pin(bind(logs / ("runner." + channel), wanted))
        phase_records[label] = dict(request=pin(request_raw), terminal=pin(terminal_raw), streams=streams)

    builds = []
    need(set(pair["builds"]) == {"native-first", "native-second"}, "two complete actual build records")
    for label in ("native-first", "native-second"):
        directory = paired / label
        record = pair["builds"][label]
        build_raw = bind(directory / "build.json", record["report"])
        build = json.loads(build_raw)
        products_raw = bind(paired / (label + "-products.json"), lock["complete_products"])
        products = json.loads(products_raw)
        need(record == dict(native=expected_native,report=pin(build_raw),units=30,products=97),
             "complete recorded current build; full source/process/stack predicates retained below " + label)
        need(build["schema"] == "heptatorch.complete-runtime-build.v1" and
             build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["profile"] == "class-index-weighted-saved-geometry" and
             build["functions"] == build["complete_core_bodies_matched"] == 3483 and
             build["source_sha256"] == WEIGHTED_SOURCE["sha256"] and build["native_sha256"] == expected_native["sha256"] and
             build["native_bytes"] == expected_native["bytes"] and
             build["units_planned"] == len(build["units"]) == 30 and len(build["processes"]) == 31 and
             build["objects_reused"] is False and build["all_inputs_unchanged"] is True and build["link_exit"] == 0,
             "entire actual fresh native build " + label)
        need(all(build[k] is False for k in ("full_pytorch_rewrite_complete", "historical_runtime_executed",
                                             "result_executable_executed", "runtime_qualified", "torch_executed")),
             "original native-build-only qualification boundaries")
        need(build["limits"] == LIMITS, "every original native size, SSA, object, ABI, and stack limit")
        derivation = build["linker_image16_derivation"]
        need(derivation["complete_original_source_inverse"] is True and
             derivation["all_original_compiler_object_module_stack_abi_and_process_predicates_preserved"] is True and
             derivation["new_image_size_check_tightens_old_outer_input_size_check"] is True and
             derivation["original_sha256"] == "1ddca6a1447ac514babbc6c5e0b990db27ea10d246cbdd4a7df1a1d229c5e30e" and
             derivation["derived_sha256"] == "f0511f74fb857c0485cd30de6a97bc0218629177191c5ea4cce324f864f5281e" and
             derivation["selected_image_bytes"] == LIMITS["image_bytes"] and
             derivation["unchanged_input_bytes"] == LIMITS["link_bytes"] and
             derivation["unchanged_stack_bytes"] == LIMITS["stack_bytes"],
             "entire original input32-to-image16 source inverse")
        need(build["compiler_sha256"] == config["tool_pins"]["compiler"]["sha256"] and
             build["linker_sha256"] == config["tool_pins"]["linker"]["sha256"] ==
             derivation["selected_linker_sha256"] and build["manifest_sha256"] == manifest_pin["sha256"] and
             build["stack_inspector_sha256"] ==
             config["builder_pins"]["tools/stack_budget/inspect_stack.py"]["sha256"] and
             build["module_dependencies"] == partition["module_dependencies"],
             "entire actual compiler/linker/manifest/stack-inspector/dependency identities")
        stack = build["stack"]
        need(stack["reserved_helper_and_startup_bytes"] == LIMITS["stack_reserve_bytes"] and
             stack["required_stack_bytes"] == stack["maximum_path_bytes"] + LIMITS["stack_reserve_bytes"] and
             0 <= stack["maximum_path_bytes"] <= LIMITS["stack_path_bytes"] and
             stack["required_stack_bytes"] <= LIMITS["stack_bytes"],
             "complete original maximum-path stack plus reserve")
        names = [u["name"] for u in build["units"]]
        need(len(set(names)) == 30 and names == ["rng03"] + ["classweightedsaved3483_" + str(i).zfill(2) for i in range(28)] + ["owners"],
             "all actual compiler units in original dense order")
        need(build["units"][-1]["source_sha256"] ==
             config["builder_pins"]["tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta"]["sha256"],
             "whole diagnostic-preserving Owner source")
        required = {"heptatorch", "runtime.hepta", "manifest.json", "link.request.bin", "link.stderr",
                    "toolchain/stack-module-compiler", "toolchain/stack-linker-session"}
        for name in names:
            required.update(name + suffix for suffix in (".hepta", ".o", ".stderr"))
        actual = inventory(directory, exclude_report=True)
        need(len(actual) == len(products) == 97 and set(actual) == required and actual == products,
             "all and only ninety-seven complete actual products with original modes")
        bind(directory / "heptatorch", expected_native)
        bind(directory / "runtime.hepta", WEIGHTED_SOURCE)
        bind(directory / "manifest.json", manifest_pin)
        for tool in ("compiler", "linker"):
            basename = "stack-module-compiler" if tool == "compiler" else "stack-linker-session"
            bind(directory / "toolchain" / basename, config["tool_pins"][tool])
        native_inputs = {config[name]: config["tool_pins"][name] for name in ("compiler", "linker")}
        for relative in ("tools/current_runtime/linker_image16_v1/native-lock.json",
                         "tools/current_runtime/linker_image16_v1/portable.py",
                         "tools/current_runtime/linker_input32_v1/portable.py", "tools/stack_budget/inspect_stack.py"):
            native_inputs[str(builder / relative)] = config["builder_pins"][relative]
        native_inputs[str(partition_dir / "manifest.json")] = manifest_pin
        native_inputs[str(partition_dir / "runtime.hepta")] = WEIGHTED_SOURCE
        for unit, process in zip(build["units"], build["processes"][:-1]):
            name = unit["name"]
            need(unit["compiler_exit"] == 0 and unit["compiler_stderr_bytes"] == 0 and process["name"] == name,
                 "one successful original compiler process for each whole unit")
            _process(process, need, label + ":" + name)
            source_identity = pin(bind(directory / (name + ".hepta")))
            object_identity = pin(bind(directory / (name + ".o")))
            need(unit["source_sha256"] == source_identity["sha256"] and
                 dict(bytes=unit["object_bytes"], sha256=unit["object_sha256"]) == object_identity,
                 "every whole compile unit and object")
            for channel, wanted in (("input", source_identity), ("stdout", object_identity),
                                    ("stderr", pin(bind(directory / (name + ".stderr"))))):
                need(dict(bytes=process[channel + "_bytes"], sha256=process[channel + "_sha256"]) == wanted,
                     "complete compiler input/output/error stream " + label + ":" + name)
            original_unit = partition_dir / "units" / (name + ".hepta")
            native_inputs[str(original_unit)] = pin(bind(original_unit, source_identity))
        link = build["processes"][-1]
        need(link["name"] == "link", "final whole linker receipt")
        _process(link, need, label + ":link")
        for channel, path in (("input", directory / "link.request.bin"), ("stdout", directory / "heptatorch"),
                              ("stderr", directory / "link.stderr")):
            need(pin(bind(path)) == dict(bytes=link[channel + "_bytes"], sha256=link[channel + "_sha256"]),
                 "complete linker input/output/error stream")
        need(build["inputs"] == native_inputs, "exact complete native input population without missing or extra paths")
        for path, wanted in build["inputs"].items():
            bind(path, wanted)
        builds.append(dict(path=str(directory), report=pin(build_raw), products=pin(products_raw),
                           artifacts=actual, stack=stack, complete_native_inputs=native_inputs))
    need(builds[0]["artifacts"] == builds[1]["artifacts"], "every byte and mode equal across independent fresh cold builds")

    outer_raw=bind(outer/"report.json");outer_report=json.loads(outer_raw)
    need(outer_report["schema"]=="heptatorch.class-index-weighted.saved-geometry3483.sampled-paired-native.v2" and
         outer_report["status"]=="PASS_COMPLETE_RESOURCE_OBSERVED_PAIRED_NATIVE_BUILD" and
         outer_report["source"]==WEIGHTED_SOURCE and outer_report["native"]==WEIGHTED_NATIVE and
         outer_report["paired_report"]==WEIGHTED_PAIR and outer_report["functions"]==3483 and
         outer_report["units"]==30 and outer_report["products_per_build"]==97 and
         outer_report["complete_input_count"]==94 and
         all(outer_report[k] is True for k in ("all_inputs_unchanged","all_original_resource_limits_preserved",
          "whole_original_resource_implementation_unchanged","whole_original_supervisor_unchanged")) and
         all(outer_report[k] is False for k in ("native_application_executed","Torch_executed",
          "numerical_qualification_transferred","full_pytorch_rewrite_complete")),
         "whole actual resource-controlled joint native result")
    outer_argv=[sys.executable,"-I","-S","-B",str(package/"build.py"),"--source-work",str(source_work),
        "--parent",str(parent),"--builder",str(builder_source),"--compiler",config["compiler"],"--linker",config["linker"],
        "--supervisor",str(supervisor),"--output",str(paired)]
    need(json.loads(bind(outer/"native-request.json"))==
         dict(argv=outer_argv,cwd=str(outer/"sampler-repository"),timeout_seconds=3600),
         "entire unchanged3600-second actual outer native intent")
    process=outer_report["process"]
    need(process==json.loads(bind(outer/"control/terminal.json"))==json.loads(bind(outer/"control/runner.json")) and
         process["argv"]==outer_argv and process["timeout_seconds"]==3600,
         "whole actual sampled native child records")
    _process(process,need,"actual joint3471 resource controlled pair",pid=True)
    for channel in ("stdout","stderr"):
        bind(outer/"control"/("runner."+channel),dict(bytes=process[channel+"_bytes"],sha256=process[channel+"_sha256"]))
    sampler=outer/"sampler-repository"
    resource_path=sampler/"tools/ci/common2699_original_groups_v1/resource.py"
    resource_raw=bind(resource_path,RESOURCE)
    need(bind(package/"basis-resource.py",RESOURCE)==resource_raw and
         bind(sampler/"tests/current_runtime_process.py",SUPERVISOR)==bind(supervisor,SUPERVISOR),
         "whole original sampler and supervisor copies")
    resource=load("ce_joint3471_original_complete_resource",resource_path)
    need(resource.ROOT==sampler and resource.ORIGINAL==sampler/"tests/current_runtime_process.py",
         "original resource module relocated only through its complete source path")
    start=json.loads(bind(outer/"resource-start.json"))
    sampled_raw=bind(outer/"control/resource-report.json",outer_report["resource_report"])
    sampled=json.loads(sampled_raw)
    need(start["profile"]==sampled["profile"]==JOINT_RESOURCE_LIMITS and
         resource.violation(start["actual"],JOINT_RESOURCE_LIMITS,startup=True) is None and
         resource.violation(sampled["initial"],JOINT_RESOURCE_LIMITS) is None and
         resource.violation(sampled["final"],JOINT_RESOURCE_LIMITS) is None and
         resource.violation(outer_report["final_resource"],JOINT_RESOURCE_LIMITS) is None and
         sampled["final_resource_violation"] is None and sampled["actual_process_resource_violation"] is None and
         sampled["numerical_qualification_granted"] is False and sampled["sample_count"]==outer_report["sample_count"]==91,
         "all original actual startup,91 sample and final resource predicates")
    need(sampled["minima"]["disk_free_bytes"]>=JOINT_RESOURCE_LIMITS["disk_reserve_bytes"] and
         sampled["minima"]["memory_available_bytes"]>=JOINT_RESOURCE_LIMITS["memory_reserve_bytes"] and
         max(sampled["peaks"]["group_logical_bytes"],sampled["peaks"]["group_allocated_bytes"])<
         JOINT_RESOURCE_LIMITS["stop_before_group_bytes"],"complete original minima and maximum output limits")
    derived_process,process_inverse=resource.derived_process()
    need(pin(derived_process)==dict(bytes=9918,sha256="902188899df8ea30cf5a2448d5b0085c4e21f277b33fd7e85db07ed44a5172ce") and
         bind(outer/"control/complete-process-derived.py")==derived_process and
         json.loads(bind(outer/"control/complete-process-inverse.json"))==process_inverse==sampled["complete_original_process_inverse"] and
         process_inverse["complete_original_file_inverse"] is True and
         process_inverse["original_PID_incarnation_pidfd_cleanup_and_two_stream_EOF_logic_unchanged"] is True,
         "every original complete PID,cleanup,EOF and resource insertion inverse")
    wrapper_raw=bind(package/"resource_build.py",resource_config["wrapper_pin"])
    expected_outer_inputs=dict(producer_inputs)
    for path in (package/"resource_build.py",package/"build.py",package/"builder-lock.json",package/"basis-resource.py",
                 outer/"request-config.json",source_work/"aggregate.hepta",source_work/"source-admission.json",supervisor,
                 resource_path,sampler/"tests/current_runtime_process.py",outer/"native-request.json"):
        expected_outer_inputs[str(path)]=pin(bind(path))
    for relative,wanted in config["builder_pins"].items():expected_outer_inputs[str(builder_source/relative)]=wanted
    for name in ("compiler","linker"):expected_outer_inputs[config[name]]=config["tool_pins"][name]
    outer_inputs=json.loads(bind(outer/"complete-inputs.json"))
    need(outer_inputs==expected_outer_inputs and len(outer_inputs)==94,
         "all94 independently reconstructed actual resource-controller inputs")
    for path,wanted in outer_inputs.items():bind(Path(path),wanted)
    need(inventory(partition_dir)==partition_inventory,"entire current partition stable after complete reads")
    for build in builds:
        need(inventory(Path(build["path"]),exclude_report=True)==build["artifacts"],
             "all97 products,whole bytes and modes reread after both complete builds")
        bind(Path(build["path"])/"build.json",build["report"])
    for path,wanted in list(ledger.items()):bind(Path(path),wanted)
    return dict(schema="heptatorch.class-index-weighted.saved-geometry3483.complete-paired-admission.v2",
        status="PASS_COMPLETE_ACTUAL_WEIGHTED3483_PAIRED_ADMISSION",source=WEIGHTED_SOURCE,native=WEIGHTED_NATIVE,
        report=pin(pair_raw),outer_report=pin(outer_raw),functions=3483,units_per_build=30,products_per_build=97,
        inputs=ledger,input_modes=modes,complete_original3471_admission=predecessor,
        complete_actual_source_authority=source_authority,complete_actual_paired_authority=paired_authority,
        complete_source_proof=source_proof,complete_source_outer=pin(source_outer_raw),complete_source_request=pin(source_config_raw),
        all18_original_source_inputs=expected_source_inputs,all73_source_derivation_inputs=producer_inputs,
        all96_actual_cold_inputs=expected_pair_inputs,all94_actual_resource_inputs=expected_outer_inputs,
        whole_original_cold_inverses=cold_inverse,actual_source_process=source_terminal,actual_phases=phase_records,
        partition_inventory=partition_inventory,comparison=dict(status="PASS_TWO_FRESH_BUILDS_ALL_BYTES_AND_MODES_IDENTICAL",builds=builds),
        resource_report=pin(sampled_raw),actual_resource_samples=91,raw_per_sample_JSONL_available=False,
        all_original_resource_and_process_gates=True,cold_builds_repeated=False,native_application_executed=False,
        Torch_executed=False,numerical_qualification_transferred=False,numerical_qualification_granted=False,
        full_pytorch_rewrite_complete=False)
