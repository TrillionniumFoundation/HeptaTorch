"""Keep the complete historical reference and explicitly bind a distinct fully checked current environment."""
import ast,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def original_environment_predicates(provenance,original_raw,need,pin):
    need(pin(original_raw)==dict(bytes=7112,sha256="c16cdfffe3ac83bfc3bdc481b87d6af306f52044258b8ce99002e41efb648ddd"),"entire original fixed environment observer")
    values=[]
    for node in ast.walk(ast.parse(original_raw)):
        if isinstance(node,ast.keyword) and node.arg=="mathematical_cases":values.append(ast.literal_eval(node.value))
        if isinstance(node,ast.Dict):
            for key,value in zip(node.keys,node.values):
                if isinstance(key,ast.Constant) and key.value=="mathematical_cases":values.append(ast.literal_eval(value))
    need(len(values)==1 and type(values[0]) is int and values[0]==0,"original environment observer explicitly declares zero mathematical cases")
    need(type(provenance["mathematical_cases"]) is int and provenance["mathematical_cases"]==values[0],"original eleven environment predicates remain separate from the complete203 numerical reference")
    oracle=provenance["oracle_provenance"]
    names={"direct_url_archive_sha256_matches","direct_url_matches","distribution_version_matches","git_matches_oracle_build_pin","pip_report_archive_sha256_matches","pip_report_requested","pip_report_url_matches","pip_report_version_matches","platform_matches","python_matches","version_backend_matches"}
    need(oracle["status"]=="PASS" and oracle["metadata_error"] is None and set(oracle["checks"])==names and len(names)==11 and all(value is True for value in oracle["checks"].values()),"all eleven complete unchanged original fixed provenance predicates")
    need(provenance["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES" and provenance["Torch_executed"] is True and provenance["HeptaTorch_native_executed"] is False and provenance["all_complete_source_inputs_unchanged"] is True,"complete original environment proof execution and input scope")
    return dict(original_environment_mathematical_cases=0,complete_original_eleven_predicate_names=sorted(names),all_original_predicates=True)
def admit(C,bind,pin,need):
    root=Path(C["reference_root"]);actual=root/"actual";source=root/"source"
    lock=json.loads(bind(Path(C["native_root"])/"source/reference-lock.json"))
    need(lock["status"]=="PASS_COMPLETE_ORIGINAL_REFERENCE_EVIDENCE_ARCHIVE" and lock["source_root"]==str(root) and len(lock["files"])==48,"complete immutable original reference evidence population")
    for row in lock["files"]:
        rel=Path(row["path"]);need(not rel.is_absolute() and ".." not in rel.parts,"safe complete reference evidence path")
        bind(root/rel,{k:row[k] for k in ("bytes","sha256")},row["mode"])
    outer_raw=bind(actual/"report.json",lock["outer"]);outer=json.loads(outer_raw)
    need(outer["schema"]=="heptatorch.class-index-spatial.fixed-custody.v1" and outer["status"]=="PASS_FIXED_TORCH_SPATIAL_CLASS_INDEX_CE_NLL_AND_FULL_CUSTODY" and outer["Torch_executed"] is True and outer["native_executed"] is False and outer["native_qualified"] is False and outer["full_pytorch_rewrite_complete"] is False,"whole original successful reference scope")
    need(outer["cases"]==192 and outer["cycles"]==384 and outer["snapshots"]==2850 and outer["private_files"]==17467 and outer["official_members"]==12567 and all(outer[k] is True for k in ("all_inputs_unchanged","entire_before_after_custody_equal","lock_released_before_native_join")),"every original full reference population and custody gate")
    environment=Path(C["environment"]);env_raw=bind(environment,dict(bytes=1744,sha256="0bcabca9503c2122877412a2fc07b60d0c0c575e700dd0a715a8b702e4318cc0"),0o600);env=json.loads(env_raw)
    package=Path(env["root"]).parent/"fixed_torch_ci_v2"
    bind(package/"run.py",dict(bytes=7674,sha256="3e9906ce56ac98d9c498fbefb3576663bf9745f8d387291e3905666189c3512c"),0o644)
    original=module(package/"run.py","ce_pure_complete_original_reference_coordinator");T=original.common
    fixed=T.source_manifest(package,env["source_manifest_sha256"]);need(fixed==outer["fixed_sources"],"all original eleven source files and exact physical identities")
    for path,row in fixed.items():bind(Path(path),T.simple(row),row["mode"])
    index_raw=bind(source/"source-index.json",outer["source_manifest"],0o600);index=json.loads(index_raw)
    need({p.name for p in source.iterdir()}==set(index["files"])|{"source-index.json"} and len(index["files"])==31,"complete original and spatial32-file source package")
    files={name:bind(source/name,want,0o600) for name,want in index["files"].items()}
    checker=module(source/"source_check.py","ce_pure_original_reference_source_check")
    plan=checker.validate(files)
    def declared_tests(raw):
        tree=ast.parse(raw);main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="main")
        tests=[ast.literal_eval(n.value) for n in main.body if isinstance(n,ast.Assign) and isinstance(n.value,(ast.List,ast.Tuple)) and any(isinstance(t,ast.Name) and t.id=="tests" for t in n.targets)]
        need(len(tests)==1,"entire explicit original source-corruption population");return tests[0]
    controls=checker.original_controls(files)
    need(len(controls)==15 and all(row['status']=='REJECTED' for row in controls),'all original seven and weighted eight controls')
    tests=declared_tests(files['source_check.py']);need(len(tests)==11,'all new spatial source controls')
    for name,before,after in tests:
        damaged=dict(files);need(before in damaged[name],'actual spatial source corruption')
        damaged[name]=damaged[name].replace(before,after,1)
        try:checker.validate(damaged)
        except (ValueError,AssertionError):controls.append(dict(scope='spatial',file=name,status='REJECTED'))
        else:raise ValueError('spatial reference source corruption admitted')
    source_proof=json.loads(bind(root/"source-report.json"))
    need(source_proof["status"]=="PASS_COMPLETE_SPATIAL_REFERENCE_SOURCE_ONLY" and source_proof["inputs"]=={n:pin(v) for n,v in files.items()} and source_proof["source_index"]==pin(index_raw) and source_proof["cases"]==192 and source_proof["cycles"]==384 and source_proof["snapshots"]==2850 and source_proof["whole_reference_inverses"]==3 and source_proof["original_source_controls_reexecuted"]==15 and source_proof["negative_controls"]==controls and len(controls)==26 and source_proof["complete_original_observer_fields"]==plan["original_tensor_fields"] and not source_proof["original96_recollected"] and not source_proof["original203_recollected"],"entire original15 and spatial11 source controls and all full source inverses")
    sr=json.loads(bind(root/"source-process/terminal.json"));need(sr==json.loads(bind(root/"source-process/runner.json")),"whole source process runner and terminal agree")
    source_argv=["/usr/bin/python3","-I","-S","-B","-u",str(source/"source_check.py"),"--report",str(root/"source-report.json")]
    need(T.complete_receipt(sr,source_argv) and sr["timeout_seconds"]==300,"all original complete source process gates")
    for channel in ("stdout","stderr"):bind(root/"source-process"/("runner."+channel),dict(bytes=sr[channel+"_bytes"],sha256=sr[channel+"_sha256"]))
    exact=json.loads(bind(root/"reference-exact-argv.json"))
    need(exact==dict(argv=["/usr/bin/python3","-I","-S","-B","-u",str(source/"run.py"),"--environment",str(environment),"--environment-sha256",pin(env_raw)["sha256"],"--source-manifest-sha256",pin(index_raw)["sha256"],"--output",str(actual)],source_index=pin(index_raw)),"entire original coordinator argv")
    pins=T.load_pins(package);prefix=Path(env["private_prefix"]).resolve(strict=True);repository=Path(env["reference_repository"]).resolve(strict=True)
    command=[str(prefix/pins["python"]["path"]),"-B",str(source/"collect.py"),"--environment",str(environment.resolve()),"--environment-sha256",pin(env_raw)["sha256"],"--output",str(actual/"actual-provenance")]
    receipt=outer["process"];intent=dict(argv=command,cwd=str(repository),timeout_seconds=1200)
    need(outer["request_intent"]==intent==json.loads(bind(actual/"process/request-intent.json")) and receipt==json.loads(bind(actual/"process/runner.json")) and T.complete_receipt(receipt,command) and receipt["timeout_seconds"]==1200,"all actual original private collector process gates")
    for channel in ("stdout","stderr"):bind(actual/"process"/("runner."+channel),dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]))
    provenance_raw=bind(actual/"actual-provenance/report.json",outer["actual_eleven_report"]);provenance=json.loads(provenance_raw)
    data_raw=bind(actual/"actual-provenance/spatial-class-index-report.json",outer["actual_class_index_report"]);data=json.loads(data_raw);process=provenance["actual_process"]
    need(provenance["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES" and process["pid"]==receipt["pid"] and process["argv"]==command and process["cwd"]==str(repository) and process["flags"]==dict(isolated=0,no_site=0,dont_write_bytecode=1,optimize=0) and process["python"]==T.identity(prefix/pins["python"]["path"]) and provenance["environment"]==pin(env_raw) and provenance["audit"]=={"process_attempts":0},"same complete actual private Python and all eleven original predicates")
    need(data["status"]=="OBSERVED_FIXED_TORCH_SPATIAL_CLASS_INDEX_CE_NLL" and data["cases"]==len(plan["cases"])==len(data["rows"])==192 and data["cycles"]==plan["expected_cycle_count"]==384 and data["snapshots"]==sum(r["snapshot_count"] for r in data["rows"])==2850 and data["actual_process"]==process and data["original_eleven_report"]==pin(provenance_raw) and data["case_source"]==pin(files["cases.json"]) and data["source_manifest"]==pin(index_raw) and data["rng_unchanged"] and data["inputs_unchanged"] and data["audit"]==data["original_audit"]=={"process_attempts":0},"complete original class-index observations in original fixed process")
    for wanted,observed in zip(plan["cases"],data["rows"],strict=True):
        need(observed["spec"]==wanted and observed["name"]==wanted["name"] and observed["status"]=="PASS_COMPLETE_REFERENCE_OBSERVATION" and len(observed["cycles"])==(0 if wanted["expect_forward_error"] else 1 if wanted["expect_backward_error"] else wanted["cycles"]),"every complete declared original reference trace")
    need(data["original_tensor_fields"]==plan["original_tensor_fields"] and len(data["original_tensor_fields"])==14 and data["observer"]==index["files"]["observer.py"] and data["runtime_profile"]==outer["runtime_profile"] and data["runtime_profile"]["cpu_capability"]=="AVX2" and data["runtime_profile"]["threads"]==1 and data["runtime_profile"]["torch_version"]=="2.15.0+cpu" and data["runtime_profile"]["torch_git_version"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","all original fields and exact actual reference version/CPU profile")
    for rows in (provenance["inputs"],data["inputs"],outer["inputs"],fixed):
        T.unchanged(rows)
        for path,row in rows.items():bind(Path(path),T.simple(row),row["mode"])
    before_raw=bind(actual/"complete-private-before.json",T.simple(outer["before"]),outer["before"]["mode"])
    after_raw=bind(actual/"complete-private-after.json",T.simple(outer["after"]),outer["after"]["mode"])
    need(before_raw==after_raw,"every original complete before and after custody byte")
    before=json.loads(before_raw);need(before["files"]==17467 and before["official_members"]==12567 and before["processes_started"]==0,"whole original custody population")
    custody_path=package/"custody.py";bind(custody_path,dict(bytes=8581,sha256="80e9de0b88855db7318d02499c12fe31b58b4d2d42542ff3602103f3a3666189"),0o644)
    custody=module(custody_path,"ce_pure_complete_original_custody")
    successor=module(HERE/"reference_rebind.py","ND192_explicit_reference_environment_successor")
    rebound=successor.admit(C,bind,pin,need,environment,env_raw,before,provenance,package,T,custody)
    now=rebound.pop("complete_current_custody")
    need(rebound["status"]=="PASS_HISTORICAL_REFERENCE_WITH_DISTINCT_COMPLETE_CURRENT_ENVIRONMENT" and rebound["old_current_custody_restored"] is False,"explicit independent custody successor without restoring or impersonating the old physical prefix")
    original_environment_predicates(provenance,bind(package/"observe.py",dict(bytes=7112,sha256="c16cdfffe3ac83bfc3bdc481b87d6af306f52044258b8ce99002e41efb648ddd"),0o644),need,pin)
    return data,dict(schema="heptatorch.class-index-spatial.public192-complete-reference-rebound.v1",status="PASS_COMPLETE_HISTORICAL_REFERENCE_WITH_EXPLICIT_NEW_CUSTODY",
        outer=pin(outer_raw),reference=pin(data_raw),original_eleven=pin(provenance_raw),whole_source_index=pin(index_raw),source_corruptions_reexecuted=controls,
        original_before_after=pin(before_raw),complete_current_custody=now,actual_original_process=process,
        cases=192,cycles=384,snapshots=2850,original_tensor_fields=14,private_files=17467,official_members=12567,
        Torch_executed=False,native_executed=False,reference_recollected=False,
        explicit_reference_environment_successor=rebound,old_current_custody_restored=False)
