"""Bind the original ND192 observations to generation3 and the unmodified original eleven-predicate run."""
import fcntl,hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def admit(C,bind,pin,need,old_environment,old_raw,old_before,old_probe,package,T,custody):
    contract_raw=bind(HERE/"rebind-contract.json");K=json.loads(contract_raw)
    need(K["schema"]=="heptatorch.ND192.explicit-original-eleven-generation3-successor.v1"
         and C["reference_environment_successor"]==K["configuration"],"entire caller-declared independent successor configuration")
    need(pin(old_raw)==K["old_environment"] and str(old_environment)==K["old_environment_path"]
         and C["reference_root"]==K["historical_reference_root"],"the complete historical reference environment remains explicit")
    need(pin(bind(HERE/"basis-reference-admission.py"))==K["original_reference_reader"]
         and pin(bind(package/"custody.py"))==K["original_custody"]
         and pin(bind(package/"observe.py"))==K["original_observer"]
         and pin(bind(package/"common.py"))==K["original_common"]
         and pin(bind(package/"run.py"))==K["original_coordinator"],"all complete original custody and eleven-predicate sources unchanged")
    catalog_raw=bind(HERE/"actual-original-records.json",K["actual_original_records"])
    catalog=json.loads(catalog_raw);generation=Path(K["configuration"]["environment"]).parent.parent
    need(catalog["status"]=="PASS_COMPLETE_ORIGINAL_RECORDS_ARCHIVED" and catalog["source_root"]==str(generation)
         and catalog["all499_original_source_identities_reverified"] is True
         and catalog["original_reports_modified"] is False and catalog["Torch_executed"] is False
         and catalog["native_executed"] is False and catalog["numerical_qualification_granted"] is False,
         "full independently read actual fourteen-record catalog and all499 unchanged source records")
    records={row["name"]:row for row in catalog["files"]}
    need(len(records)==len(catalog["files"])==14 and all(row["mode"]==0o600 and row["nlink"]==1
         and row["path"]==str(generation/name) for name,row in records.items()),"every actual original report mode and genuine path")
    def physical(path,want=None):
        name=Path(path).relative_to(generation).as_posix();row=records[name]
        expected={k:row[k] for k in ("bytes","sha256")}
        need(want is None or want==expected,"whole caller and original-record pins coincide")
        raw=bind(Path(path),expected,row["mode"])
        need(T.identity(Path(path))=={k:row[k] for k in ("path","bytes","sha256","mode","nlink","identity")},
             "actual entire original record retains its own full physical identity")
        return raw
    old_config=json.loads(old_raw)
    new_path=Path(K["configuration"]["environment"]);new_raw=physical(new_path,K["new_environment"])
    need(new_raw==bind(HERE/"new-environment.json"),"whole independently frozen actual new environment")
    new_config=json.loads(new_raw);prefix=Path(new_config["private_prefix"]);repository=Path(new_config["reference_repository"])
    need(new_config["source_manifest_sha256"]==old_config["source_manifest_sha256"]
         and new_config["original_pins"]==old_config["original_pins"],"same entire fixed producer and immutable official archive pins")
    fixed=T.source_manifest(package,new_config["source_manifest_sha256"])
    for path,row in fixed.items():bind(Path(path),T.simple(row),row["mode"])
    pins=T.load_pins(package)
    source=Path(K["configuration"]["historical_provenance_source"]);actual=Path(K["configuration"]["provenance_root"])
    need(Path(K["configuration"]["provenance_source"])==package
         and pin(bind(package/"source-manifest.json"))==K["actual_provenance_source_index"],
         "the current probe uses the complete unmodified original eleven source package")
    source_raw=bind(source/"source-index.json",K["provenance_source_index"])
    need(source_raw==bind(HERE/"provenance-source/source-index.json"),"complete frozen historical additional provenance-source index")
    index=json.loads(source_raw)
    need({p.name for p in source.iterdir()}==set(index["files"])|{"source-index.json"},"all and only complete historical additional provenance source files")
    for name,want in index["files"].items():
        raw=bind(source/name,want)
        need(raw==bind(HERE/"provenance-source"/name,want),"all historical additional provenance sources equal their independently frozen full originals")
    checker=module(source/"check_source.py","ND192_original_new_provenance_source_check")
    checked=checker.check()
    need(checked["status"]=="PASS_ADAM_DEFAULT_STEP_REFERENCE_SOURCE_ONLY"
         and checked["source_index"]==pin(source_raw) and checked["all_inputs_unchanged"] is True
         and checked["Torch_executed"] is False and checked["native_executed"] is False
         and all(checked["complete_original_controller_inverses"].values()),"entire retained historical additional source gate and all four original full-source inverses")
    outer_raw=physical(actual/"report.json",K["provenance_outer"]);outer=json.loads(outer_raw)
    actual_inputs=dict(fixed);actual_inputs[str(new_path)]=T.identity(new_path)
    need(outer["schema"]=="heptatorch.fixed215.full-custody-and-actual-original-oracle.v2"
         and outer["status"]=="PASS_COMPLETE_CUSTODY_AND_ACTUAL_ORIGINAL_ELEVEN_PREDICATES"
         and outer["environment"]==pin(new_raw) and outer["environment_path"]==str(new_path)
         and outer["full_source_inputs"]==actual_inputs and outer["private_files"]==17467 and outer["official_members"]==12567
         and outer["entire_before_after_custody_equal"] is True and outer["lock_held_during_later_native_gates"] is False
         and outer["all_inputs_unchanged"] is True and outer["new_physical_environment"] is True
         and outer["new_pip_installation_executed"] is False and outer["mathematical_cases"]==0
         and outer["HeptaTorch_native_executed"] is False and outer["old_native_or_reference_PASS_transferred"] is False
         and outer["original47_or239_qualified"] is False and outer["full_PyTorch_rewrite_claimed"] is False,
         "whole actual unchanged original eleven coordinator and complete custody scope without mathematical recollection")
    probe_raw=physical(actual/"actual-provenance/report.json",K["provenance_original_eleven"])
    probe=json.loads(probe_raw)
    need(pin(probe_raw)==outer["actual_reference_report"],"same complete original eleven-predicate report")
    command=[str(prefix/pins["python"]["path"]),"-B",str(package/"observe.py"),"--environment",str(new_path),
             "--environment-sha256",pin(new_raw)["sha256"],"--output",str(actual/"actual-provenance")]
    receipt=json.loads(physical(actual/"process/runner.json"))
    intent=json.loads(physical(actual/"process/request-intent.json"))
    need(receipt==outer["process"] and intent==outer["request_intent"]==dict(argv=command,cwd=str(repository))
         and T.complete_receipt(receipt,command) and receipt["timeout_seconds"]==1200
         and not outer.get("actual_process_error"),"entire original process receipt, both streams, timeout and cleanup gates")
    for channel in ("stdout","stderr"):
        physical(actual/"process"/("runner."+channel),dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]))
    need(probe["actual_process"]["pid"]==receipt["pid"] and probe["actual_process"]["argv"]==command
         and probe["actual_process"]["cwd"]==str(repository) and probe["environment"]==pin(new_raw),
         "new eleven report belongs to the actual complete original collector process")
    before_raw=physical(actual/"complete-private-before.json",K["new_complete_custody"])
    after_raw=physical(actual/"complete-private-after.json",K["new_complete_custody"])
    need(before_raw==after_raw and T.identity(actual/"complete-private-before.json")==outer["before"]
         and T.identity(actual/"complete-private-after.json")==outer["after"],"both complete actual new custody reports and genuine identities")
    before=json.loads(before_raw)
    original_raw=bind(Path(old_config["root"])/"original-private-members.json",old_config["manifests"]["original-private-members.json"])
    need(original_raw==bind(Path(new_config["root"])/"original-private-members.json",new_config["manifests"]["original-private-members.json"]),
         "all complete original preserved private member records byte-for-byte")
    members=json.loads(original_raw)
    B=module(HERE/"custody_bijection.py","ND192_complete_reference_environment_bijection")
    lock_path=prefix/"strict-oracle.lock";lock_before=T.identity(lock_path);bind(lock_path,T.simple(lock_before),lock_before["mode"])
    need(lock_before["nlink"]==1,"one actual new private reference lock")
    with lock_path.open("rb") as lock:
        fcntl.flock(lock,fcntl.LOCK_SH)
        now=custody.verify(new_path,pin(new_raw)["sha256"])
        need(now==before,"entire new17467 physical files and12567 official wheel members independently reverified")
        proof=B.prove(old_before,now,old_config,new_config,members,pins,old_probe,probe)
        controls=B.negative_controls(old_before,now,old_config,new_config,members,pins,old_probe,probe)
        need(len(controls)==14 and all(c["status"]=="REJECTED" for c in controls),"all real complete-source custody/provenance corruptions rejected")
        T.unchanged(probe["inputs"]);T.unchanged(outer["full_source_inputs"]);T.unchanged(fixed)
        need(T.identity(lock_path)==lock_before,"shared read lock did not alter any original lock bytes or identity")
    need(physical(new_path,K["new_environment"])==new_raw and physical(actual/"report.json",K["provenance_outer"])==outer_raw
         and physical(actual/"actual-provenance/report.json",K["provenance_original_eleven"])==probe_raw
         and physical(actual/"complete-private-before.json",K["new_complete_custody"])==before_raw
         and physical(actual/"complete-private-after.json",K["new_complete_custody"])==after_raw,
         "all independent current reference evidence unchanged after full binding")
    return dict(schema="heptatorch.ND192.explicit-reference-environment-admission.v1",
        status="PASS_HISTORICAL_REFERENCE_WITH_DISTINCT_COMPLETE_CURRENT_ENVIRONMENT",
        old_current_custody_restored=False,historical_reference_observations_recollected=False,
        new_environment=pin(new_raw),new_actual_eleven=pin(probe_raw),new_actual_process=receipt,
        new_complete_before_after=pin(before_raw),complete_current_custody=now,
        complete_member_bijection=proof,negative_controls=controls,
        full_provenance_source_gate=dict(actual_original_eleven_fixed_sources=fixed,historical_additional_source_gate=checked),
        actual_original_eleven_math_cases=0,actual_record_catalog=pin(catalog_raw),
        new_Adam_mathematical_observations_used_for_ND192=False,
        Torch_executed=False,native_executed=False,process_memory_accessed=False)
