"""Read-only admission of a distinct, completely restored reference environment."""
import fcntl,hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def admit(C,bind,pin,need,old_environment,old_raw,old_before,old_probe,package,T,custody):
    contract_raw=bind(HERE/"rebind-contract.json");K=json.loads(contract_raw)
    need(K["schema"]=="heptatorch.ND192.explicit-reference-environment-successor.v1"
         and C["reference_environment_successor"]==K["configuration"],"entire caller-declared independent successor configuration")
    need(pin(old_raw)==K["old_environment"] and str(old_environment)==K["old_environment_path"]
         and C["reference_root"]==K["historical_reference_root"],"the complete historical reference environment remains explicit")
    need(pin(bind(HERE/"basis-reference-admission.py"))==K["original_reference_reader"]
         and pin(bind(package/"custody.py"))==K["original_custody"]
         and pin(bind(package/"observe.py"))==K["original_observer"]
         and pin(bind(package/"common.py"))==K["original_common"]
         and pin(bind(package/"run.py"))==K["original_coordinator"],"all complete original custody and eleven-predicate sources unchanged")
    old_config=json.loads(old_raw)
    new_path=Path(K["configuration"]["environment"]);new_raw=bind(new_path,K["new_environment"],0o600)
    need(new_raw==bind(HERE/"new-environment.json"),"whole independently frozen actual new environment")
    new_config=json.loads(new_raw);prefix=Path(new_config["private_prefix"]);repository=Path(new_config["reference_repository"])
    need(new_config["source_manifest_sha256"]==old_config["source_manifest_sha256"]
         and new_config["original_pins"]==old_config["original_pins"],"same entire fixed producer and immutable official archive pins")
    fixed=T.source_manifest(package,new_config["source_manifest_sha256"])
    for path,row in fixed.items():bind(Path(path),T.simple(row),row["mode"])
    pins=T.load_pins(package)
    source=Path(K["configuration"]["provenance_source"]);actual=Path(K["configuration"]["provenance_root"])
    source_raw=bind(source/"source-index.json",K["provenance_source_index"])
    need(source_raw==bind(HERE/"provenance-source/source-index.json"),"complete frozen original new provenance-source index")
    index=json.loads(source_raw)
    need({p.name for p in source.iterdir()}==set(index["files"])|{"source-index.json"},"all and only complete new provenance source files")
    for name,want in index["files"].items():
        raw=bind(source/name,want)
        need(raw==bind(HERE/"provenance-source"/name,want),"all current provenance sources equal the independently frozen full originals")
    checker=module(source/"check_source.py","ND192_original_new_provenance_source_check")
    checked=checker.check()
    need(checked["status"]=="PASS_ADAM_DEFAULT_STEP_REFERENCE_SOURCE_ONLY"
         and checked["source_index"]==pin(source_raw) and checked["all_inputs_unchanged"] is True
         and checked["Torch_executed"] is False and checked["native_executed"] is False
         and all(checked["complete_original_controller_inverses"].values()),"entire actual provenance source gate and all four original full-source inverses")
    outer_raw=bind(actual/"report.json",K["provenance_outer"]);outer=json.loads(outer_raw)
    need(outer["status"]=="PASS_FIXED_TORCH_ADAM_DEFAULT_STEP_PUBLIC16_AND_FULL_CUSTODY"
         and outer["environment"]==pin(new_raw) and outer["source_manifest"]==pin(source_raw)
         and outer["fixed_sources"]==fixed and outer["private_files"]==17467 and outer["official_members"]==12567
         and outer["entire_before_after_custody_equal"] is True and outer["lock_released_before_native_join"] is True
         and outer["all_inputs_unchanged"] is True and outer["Torch_executed"] is True
         and outer["native_executed"] is False and outer["native_qualified"] is False,
         "whole actual independent original eleven-probe process and full custody scope")
    probe_raw=bind(actual/"actual-provenance/report.json",K["provenance_original_eleven"])
    probe=json.loads(probe_raw)
    need(pin(probe_raw)==outer["actual_eleven_report"],"same complete original eleven-predicate report")
    command=[str(prefix/pins["python"]["path"]),"-B",str(source/"collect.py"),"--environment",str(new_path),
             "--environment-sha256",pin(new_raw)["sha256"],"--output",str(actual/"actual-provenance")]
    receipt=json.loads(bind(actual/"process/runner.json"))
    intent=json.loads(bind(actual/"process/request-intent.json"))
    need(receipt==outer["process"] and intent==outer["request_intent"]==dict(argv=command,cwd=str(repository),timeout_seconds=1200)
         and T.complete_receipt(receipt,command) and receipt["timeout_seconds"]==1200
         and not outer.get("actual_process_error"),"entire original process receipt, both streams, timeout and cleanup gates")
    for channel in ("stdout","stderr"):
        bind(actual/"process"/("runner."+channel),dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]))
    need(probe["actual_process"]["pid"]==receipt["pid"] and probe["actual_process"]["argv"]==command
         and probe["actual_process"]["cwd"]==str(repository) and probe["environment"]==pin(new_raw),
         "new eleven report belongs to the actual complete original collector process")
    before_raw=bind(actual/"complete-private-before.json",K["new_complete_custody"],outer["before"]["mode"])
    after_raw=bind(actual/"complete-private-after.json",K["new_complete_custody"],outer["after"]["mode"])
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
        T.unchanged(probe["inputs"]);T.unchanged(outer["inputs"]);T.unchanged(fixed)
        need(T.identity(lock_path)==lock_before,"shared read lock did not alter any original lock bytes or identity")
    need(bind(new_path,K["new_environment"],0o600)==new_raw and bind(actual/"report.json",K["provenance_outer"])==outer_raw
         and bind(actual/"actual-provenance/report.json",K["provenance_original_eleven"])==probe_raw
         and bind(actual/"complete-private-before.json",K["new_complete_custody"],outer["before"]["mode"])==before_raw
         and bind(actual/"complete-private-after.json",K["new_complete_custody"],outer["after"]["mode"])==after_raw,
         "all independent current reference evidence unchanged after full binding")
    return dict(schema="heptatorch.ND192.explicit-reference-environment-admission.v1",
        status="PASS_HISTORICAL_REFERENCE_WITH_DISTINCT_COMPLETE_CURRENT_ENVIRONMENT",
        old_current_custody_restored=False,historical_reference_observations_recollected=False,
        new_environment=pin(new_raw),new_actual_eleven=pin(probe_raw),new_actual_process=receipt,
        new_complete_before_after=pin(before_raw),complete_current_custody=now,
        complete_member_bijection=proof,negative_controls=controls,full_provenance_source_gate=checked,
        new_Adam_mathematical_observations_used_for_ND192=False,
        Torch_executed=False,native_executed=False,process_memory_accessed=False)
