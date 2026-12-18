"""Exact replacement function bodies used by the reviewed cold consumer generator."""
SOURCES=r'''def sources(parent_consumer, source_package, prepared, successor_consumer, successor_prepared, successor_module, parent_report_sha256, successor_report_sha256, expected_lock_sha256):
    """Read all fixed source ancestry without executing a permanent audit hook."""
    K=custody()
    paths={n:canonical(K,p) for n,p in (("parent_consumer",parent_consumer),("source_package",source_package),("prepared",prepared),("successor_consumer",successor_consumer),("successor_prepared",successor_prepared),("successor_module",successor_module))}
    _,own=K.bootstrap(HERE,expected_lock_sha256)
    K.read(paths["successor_consumer"]/"common.py",SUCCESSOR_COMMON,0o644)
    C=K.load(paths["successor_consumer"]/"common.py","factory3485_fixed_source_common")
    parent_K,source_consumers=C.bootstrap(paths["parent_consumer"],K.SUCCESSOR_SOURCE_LOCK)
    D=K.load(HERE/"derivation.py","factory3485_complete_cold_derivations")
    original_custody=K.read(paths["parent_consumer"]/"custody.py",D.PREVIOUS_CUSTODY,0o644)[0]
    derived_custody,custody_inverse=D.derive_custody(original_custody)
    K.need(K.read(HERE/"custody.py")[0]==derived_custody and K.same(K.parse_json(K.read(HERE/"custody-inverse.json")[0]),custody_inverse),"whole a7/e891/factory custody inverse")
    outer_inverses=D.verify_outer(K,HERE)
    S=K.load(paths["successor_consumer"]/"source.py","factory3485_fixed_complete_source_interface")
    raw,report_record=K.read(paths["successor_prepared"]/"report.json",mode=0o644)
    K.need(type(successor_report_sha256) is str and len(successor_report_sha256)==64 and K.pin(raw)["sha256"]==successor_report_sha256,"caller-pinned actual complete3485 source report")
    report=K.parse_json(raw)
    K.need(report["schema"]=="heptatorch.portable3485-factory.complete-source-admission.v1" and report["status"]==C.STATUS and report["profile"]==C.PROFILE and report["successor_cold_profile"]==K.PROFILE,"complete actual3485 source profile")
    K.need(K.same(report["source"],K.SOURCE) and K.same(report["parent_source"],K.E891_SOURCE) and K.same(report["base_source"],K.PARENT_SOURCE),"all three independent whole-source roles")
    for name,want in (("functions",3485),("units",30),("complete_base_source_input_count",77),("original_direct_source_roles",33),("inherited_admission_callees",193),("complete_factory_source_gates",5),("fixed_factory_producer_files",9),("original_writer_files",4)):
        K.need(type(report[name]) is int and report[name]==want,"complete original source population "+name)
    for name in C.FALSE_FLAGS:K.need(report[name] is False,"no source-to-native qualification transfer")
    for name,p in (("parent_consumer",paths["parent_consumer"]),("parent_source_package",paths["source_package"]),("parent_prepared",paths["prepared"]),("successor_module",paths["successor_module"]),("consumer_package",paths["successor_consumer"])):
        K.need(report[name]==str(p),"exact caller source role "+name)
    K.need(report["expected_parent_report_sha256"]==parent_report_sha256 and report["consumer_lock_sha256"]==K.SUCCESSOR_SOURCE_LOCK,"actual original and successor source locks")
    for name in ("e891_consumer","e891_prepared","e891_module","writer_basis"):paths[name]=canonical(K,Path(report[name]))
    e891_report_sha256=report["expected_e891_report_sha256"]
    source_args=types.SimpleNamespace(parent_consumer=paths["parent_consumer"],parent_source_package=paths["source_package"],parent_prepared=paths["prepared"],e891_consumer=paths["e891_consumer"],e891_prepared=paths["e891_prepared"],e891_module=paths["e891_module"],successor_module=paths["successor_module"],writer_basis=paths["writer_basis"],expected_parent_report_sha256=parent_report_sha256,expected_e891_report_sha256=e891_report_sha256,expected_inputs_sha256=K.SUCCESSOR_SOURCE_LOCK,output=paths["successor_prepared"])
    complete_inputs,e891_report=S.snapshots(C,parent_K,source_args,source_consumers)
    K.need(K.same(complete_inputs,report["inputs_before"]) and K.same(complete_inputs,report["inputs_after"]),"all77 base inputs, eighteen e891 producer inputs, actual consumers and complete factory inputs")
    copied={"producer":C.files(parent_K,paths["successor_prepared"]/"producer","producer",True),"writers":C.files(parent_K,paths["successor_prepared"]/"writer-basis","writers",True)}
    K.need(K.same(copied,report["copied_inputs"]),"all nine and four physically copied source inputs")
    output_census=K.census(paths["successor_prepared"])
    K.need(set(output_census)==set(report["output_census_before_report"])|{"report.json"} and K.same({n:r for n,r in output_census.items() if n!="report.json"},report["output_census_before_report"]),"entire current3485 source output population and original physical identities")
    original_path=paths["prepared"]/"source/repository/tools/current_runtime/typed_overlap_training3476_v1/build.py"
    original_raw=K.read(original_path,D.ORIGINAL_BUILDER,0o644)[0]
    adapter_raw=K.read(paths["parent_consumer"]/"builder_adapter.py",D.PREVIOUS_ADAPTER,0o644)[0]
    derived,inverse=D.derive_backend(original_raw,adapter_raw)
    _,artifact_inverse=D.derive_artifact_reader(K.read(paths["parent_consumer"]/"binding.py",D.PREVIOUS_BINDING,0o644)[0])
    return {"paths":{n:str(p) for n,p in paths.items()},"parent_report_sha256":parent_report_sha256,"e891_report_sha256":e891_report_sha256,"successor_report_sha256":successor_report_sha256,"consumer_lock_sha256":expected_lock_sha256,"consumer_inputs":own,"source_consumers":source_consumers,"complete_source_inputs":complete_inputs,"complete_e891_report":e891_report,"copied_source_inputs":copied,"successor_report_record":report_record,"successor_report":report,"successor_output_census":output_census,"whole_builder_inverse":inverse,"whole_custody_inverse":custody_inverse,"whole_artifact_reader_inverse":artifact_inverse,"whole_outer_producer_inverses":outer_inverses},derived,original_raw'''

NAMESPACE=r'''def source_namespace(context):
    p=context["paths"]
    return types.SimpleNamespace(parent_consumer=Path(p["parent_consumer"]),parent_source_package=Path(p["source_package"]),parent_prepared=Path(p["prepared"]),e891_consumer=Path(p["e891_consumer"]),e891_prepared=Path(p["e891_prepared"]),e891_module=Path(p["e891_module"]),successor_module=Path(p["successor_module"]),writer_basis=Path(p["writer_basis"]),expected_parent_report_sha256=context["parent_report_sha256"],expected_e891_report_sha256=context["e891_report_sha256"],expected_inputs_sha256=custody().SUCCESSOR_SOURCE_LOCK,output=Path(p["successor_prepared"]))'''

COMMAND=r'''def source_command(context, python, result_path):
    a=source_namespace(context)
    argv=[python,"-I","-S","-B",str(Path(context["paths"]["successor_consumer"])/"source.py")]
    for name in ("parent_consumer","parent_source_package","parent_prepared","e891_consumer","e891_prepared","e891_module","successor_module","writer_basis","expected_parent_report_sha256","expected_e891_report_sha256","expected_inputs_sha256","output"):
        argv.extend(["--"+name.replace("_","-"),str(getattr(a,name))])
    return argv+["--verify","--result-output",str(result_path)]'''

PLAN=r'''def command_plan(context, output, python):
    K=custody();p=context["paths"]
    old=K.load(Path(p["parent_consumer"])/"build.py","factory3485_unchanged_a7_command_plan")
    result=old.command_plan(Path(p["prepared"]),Path(p["source_package"]),Path(output),context["parent_report_sha256"],K.PARENT_CONSUMER_LOCK,python)
    partition=result["commands"]["partition"]["argv"]
    K.need(partition.count("typed-leaf-overlap3478-v1")==1 and partition.count("hiaoverlap3478")==1,"exact original partition profile arguments")
    partition[partition.index("typed-leaf-overlap3478-v1")]="f64-autograd-factory3485-v1"
    partition[partition.index("hiaoverlap3478")]="hiafactory3485"
    for phase in ("before","after"):
        result["commands"]["source-"+phase]={"argv":source_command(context,python,Path(output)/"source-replays"/phase/"result.json"),"timeout_seconds":1200}
    return result'''

CHECK=r'''def source_check(K, context, value):
    K.need(value["schema"]=="heptatorch.portable3485-factory.complete-source-replay.v1" and value["status"]=="PASS_COMPLETE_FACTORY3485_SOURCE_REPLAY_ONLY","actual complete independent factory source replay")
    K.need(K.same(value["source"],K.SOURCE) and K.same(value["parent_source"],K.E891_SOURCE) and K.same(value["base_source"],K.PARENT_SOURCE) and value["all_original_fields_and_physical_identities_equal"] is True,"all complete a7/e891/factory boundaries")
    K.need(K.same(value["complete_original_result"],context["successor_report"]),"every actual source-admission field independently recomputed")
    for name in ("compiler_executed","native_application_executed","Torch_executed","historical_parent_binding_executed","historical_qualification_transferred","runtime_qualified","full_argument_domain_qualification","full_pytorch_rewrite_complete"):
        K.need(value[name] is False,"source replay scope "+name)
    K.need(set(value["all_five_original_cli_readbacks"])=={"source","writer-routes","source-relations","writer-controls","dispatch-domain"},"all five original factory CLI readbacks")
    return value'''

